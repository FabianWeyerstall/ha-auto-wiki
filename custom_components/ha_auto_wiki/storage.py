"""Schreiben der Wiki-Dateien: Notizen erhalten, Geheimnisse schwärzen.

Alle Funktionen hier sind synchron und werden vom Integrations-Code über
``hass.async_add_executor_job`` aufgerufen, nie direkt im Event-Loop.
"""

from __future__ import annotations

import logging
import os
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .const import GENERATED_MARKER

_LOGGER = logging.getLogger(__name__)

NOTES_HEADINGS = ("Notizen", "Notes")
VISION_HEADINGS = ("Idee und Vision", "Idea and vision")  # vom Besitzer gepflegter Abschnitt am Seitenanfang
ORPHAN_DIR = "_verwaist"
MIN_SECRET_LENGTH = 4
SENSITIVE_KEY_RE = re.compile(
    r"(?im)^(\s*[-*]?\s*`?(?:password|passwort|token|api_key|apikey|secret|webhook_id|access_token|client_secret)`?\s*[:=]\s*).+$"
)
REDACTED = "***"


# ------------------------------------------------------------------ Notizen
def _notes_start(text: str) -> int | None:
    for heading in NOTES_HEADINGS:
        match = re.search(rf"(?m)^## {heading}\s*$", text)
        if match:
            return match.start()
    return None


def extract_notes_body(text: str) -> str | None:
    """Inhalt unter ``## Notizen`` bis zum Dateiende (ohne Überschrift)."""
    start = _notes_start(text)
    if start is None:
        return None
    body = text[start:].split("\n", 1)
    return body[1] if len(body) > 1 else ""


def merge_notes(new_text: str, old_text: str | None, placeholder: str) -> str:
    """Übernimmt den Notizen-Abschnitt der alten Datei in die neue."""
    if not old_text:
        return new_text
    old_body = extract_notes_body(old_text)
    if old_body is None or not old_body.strip():
        return new_text
    start = _notes_start(new_text)
    if start is None:
        return new_text.rstrip("\n") + "\n\n## " + NOTES_HEADINGS[0] + "\n" + old_body
    heading_line = new_text[start:].split("\n", 1)[0]
    return new_text[:start] + heading_line + "\n" + old_body


def _vision_span(text: str) -> tuple[int, int, int] | None:
    """(Start der Überschrift, Beginn des Inhalts, Ende) des Vision-Abschnitts bis zur nächsten ``## ``-Überschrift."""
    for heading in VISION_HEADINGS:
        match = re.search(rf"(?m)^## {heading}\s*$\n?", text)
        if match:
            nxt = re.search(r"(?m)^## ", text[match.end():])
            return match.start(), match.end(), match.end() + (nxt.start() if nxt else len(text) - match.end())
    return None


def merge_vision(new_text: str, old_text: str | None, placeholders: tuple[str, ...]) -> str:
    """Übernimmt den Abschnitt „Idee und Vision“ aus der alten Datei, wenn der Besitzer ihn befüllt hat."""
    if not old_text:
        return new_text
    old, new = _vision_span(old_text), _vision_span(new_text)
    if old is None or new is None:
        return new_text
    body = old_text[old[1]:old[2]]
    if not body.strip() or body.strip() in placeholders:
        return new_text
    return new_text[:new[1]] + body.rstrip("\n") + "\n\n" + new_text[new[2]:]


def has_real_vision(text: str, placeholders: tuple[str, ...]) -> bool:
    span = _vision_span(text)
    if span is None:
        return False
    body = text[span[1]:span[2]].strip()
    return bool(body) and body not in placeholders


def has_real_notes(text: str, placeholders: tuple[str, ...]) -> bool:
    body = extract_notes_body(text)
    if body is None:
        return False
    stripped = body.strip()
    return bool(stripped) and stripped not in placeholders


# --------------------------------------------------------------- Geheimnisse
def load_secret_values(config_dir: str) -> set[str]:
    """Liest die *Werte* aus secrets.yaml, damit sie nie im Wiki landen."""
    path = Path(config_dir) / "secrets.yaml"
    if not path.is_file():
        return set()
    values: set[str] = set()
    try:
        import yaml  # noqa: PLC0415  (in HA immer vorhanden)

        class _Loader(yaml.SafeLoader):
            pass

        # Unbekannte Tags (!include, !env_var …) einfach als Text lesen.
        _Loader.add_multi_constructor("", lambda loader, suffix, node: None)
        data = yaml.load(path.read_text(encoding="utf-8"), Loader=_Loader)  # noqa: S506
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("secrets.yaml konnte nicht gelesen werden: %s", err)
        return set()
    if isinstance(data, dict):
        for value in data.values():
            if isinstance(value, (str, int, float)) and not isinstance(value, bool):
                text = str(value).strip()
                if len(text) >= MIN_SECRET_LENGTH:
                    values.add(text)
    return values


@dataclass
class Redactor:
    secret_values: set[str] = field(default_factory=set)

    def redact(self, text: str) -> str:
        # Längste zuerst, damit Teilstrings nicht stehen bleiben.
        for secret in sorted(self.secret_values, key=len, reverse=True):
            if secret in text:
                text = text.replace(secret, REDACTED)
        return SENSITIVE_KEY_RE.sub(lambda m: m.group(1) + REDACTED, text)

    def redact_obj(self, obj: Any) -> Any:
        if isinstance(obj, str):
            return self.redact(obj)
        if isinstance(obj, list):
            return [self.redact_obj(v) for v in obj]
        if isinstance(obj, dict):
            return {k: self.redact_obj(v) for k, v in obj.items()}
        return obj


# ------------------------------------------------------------------ Schreiben
@dataclass
class WriteResult:
    written: int = 0
    unchanged: int = 0
    skipped_foreign: list[str] = field(default_factory=list)
    removed: int = 0
    orphaned: list[str] = field(default_factory=list)
    pages: dict[str, str] = field(default_factory=dict)


def _is_generated(path: Path) -> bool:
    try:
        with path.open(encoding="utf-8") as fh:
            return fh.readline().strip() == GENERATED_MARKER
    except OSError:
        return False


def write_pages(
    base_dir: str,
    pages: dict[str, str],
    placeholders: tuple[str, ...],
    vision_placeholders: tuple[str, ...] = (),
) -> WriteResult:
    """Schreibt alle Seiten, erhält Notizen, räumt verwaiste Seiten auf.

    ``pages``: relativer Pfad → Markdown (ohne Marker-Zeile).
    Fremde Dateien (ohne Marker) werden nie überschrieben oder gelöscht.
    """
    base = Path(base_dir)
    base.mkdir(parents=True, exist_ok=True)
    result = WriteResult()
    for rel, content in pages.items():
        target = base / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        old_text: str | None = None
        if target.exists():
            if not _is_generated(target):
                result.skipped_foreign.append(rel)
                _LOGGER.warning("%s wurde nicht von ha_auto_wiki erzeugt und bleibt unverändert", target)
                continue
            old_text = target.read_text(encoding="utf-8")
        merged = merge_notes(content, old_text, placeholders[0] if placeholders else "")
        merged = merge_vision(merged, old_text, vision_placeholders)
        final = f"{GENERATED_MARKER}\n{merged}"
        if not final.endswith("\n"):
            final += "\n"
        result.pages[rel] = merged
        if old_text == final:
            result.unchanged += 1
            continue
        tmp = target.with_suffix(target.suffix + ".tmp")
        tmp.write_text(final, encoding="utf-8")
        os.replace(tmp, target)
        result.written += 1

    # Verwaiste, früher erzeugte Seiten aufräumen.
    wanted = {str(Path(rel)) for rel in pages}
    for path in base.rglob("*.md"):
        rel = str(path.relative_to(base))
        if rel in wanted or rel.startswith(ORPHAN_DIR + os.sep) or not _is_generated(path):
            continue
        text = path.read_text(encoding="utf-8")
        if has_real_notes(text, placeholders) or has_real_vision(text, vision_placeholders):
            dest = base / ORPHAN_DIR / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(path), dest)
            result.orphaned.append(rel)
        else:
            path.unlink()
            result.removed += 1
    return result
