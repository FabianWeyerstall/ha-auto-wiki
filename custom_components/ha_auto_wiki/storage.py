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
from .redaction import REDACTED, Redactor

_LOGGER = logging.getLogger(__name__)

NOTES_HEADINGS = ("Notizen", "Notes")
VISION_HEADINGS = ("Idee und Vision", "Idea and vision")  # vom Besitzer gepflegter Abschnitt am Seitenanfang
ORPHAN_DIR = "_verwaist"
MIN_SECRET_LENGTH = 4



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


def set_section(text: str, section: str, body: str, placeholder: str) -> str | None:
    """Ersetzt den Inhalt von „Notizen“ (bis Dateiende) oder „Idee und Vision“; leerer Text stellt den Platzhalter wieder her."""
    body = body.strip() or placeholder
    if section == "notes":
        start = _notes_start(text)
        if start is None:
            return text.rstrip("\n") + f"\n\n## {NOTES_HEADINGS[0]}\n\n{body}\n"
        heading_line = text[start:].split("\n", 1)[0]
        return text[:start] + heading_line + "\n\n" + body + "\n"
    span = _vision_span(text)
    if span is None:
        return None
    return text[:span[1]].rstrip("\n") + "\n\n" + body + "\n\n" + text[span[2]:].lstrip("\n")


def current_section(text: str, section: str) -> str:
    if section == "notes":
        return (extract_notes_body(text) or "").strip()
    span = _vision_span(text)
    return text[span[1]:span[2]].strip() if span else ""


class NoteError(Exception):
    """Notiz konnte nicht gespeichert werden (unbekannte Seite, ungültiger Abschnitt, …)."""


def save_note_file(base_dir: str, rel: str, section: str, text: str, mode: str, label: str,
                   placeholder: str, secrets: set[str], max_chars: int = 20000) -> str:
    """Schreibt eine Notiz in eine vom Wiki erzeugte Seite. Gibt den neuen Seitentext (ohne Marker) zurück.

    ``mode``: ``replace`` (Bearbeiten im Panel) oder ``append`` (z. B. Claude, mit Kennzeichnung ``label``).
    Der Text läuft durch denselben Schwärzer wie alle Seiten.
    """
    if section not in ("notes", "vision"):
        raise NoteError("unknown section")
    if len(text) > max_chars:
        raise NoteError("text too long")
    base = Path(base_dir).resolve()
    target = (base / rel).resolve()
    try:
        target.relative_to(base)
    except ValueError as err:
        raise NoteError("path outside the wiki") from err
    if target.suffix != ".md" or not target.is_file() or not _is_generated(target):
        raise NoteError("unknown wiki page")
    marker_and_text = target.read_text(encoding="utf-8")
    page_text = marker_and_text.split("\n", 1)[1] if "\n" in marker_and_text else ""
    clean = Redactor(secrets).redact(text).replace(GENERATED_MARKER, "")
    if section == "vision":
        # Eine eigene „## “-Überschrift würde den Abschnitt abschneiden: auf „### “ senken.
        clean = re.sub(r"(?m)^##(?!#)[ \t]", "### ", clean)
    if mode == "append":
        existing = current_section(page_text, section)
        if existing == placeholder:
            existing = ""
        block = f"_{label}_\n\n{clean.strip()}"
        clean = (existing + "\n\n" + block) if existing else block
    new_text = set_section(page_text, section, clean, placeholder)
    if new_text is None:
        raise NoteError("page has no such section")
    final = f"{GENERATED_MARKER}\n{new_text}"
    tmp = target.with_suffix(".md.tmp")
    tmp.write_text(final, encoding="utf-8")
    os.replace(tmp, target)
    return new_text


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
SECRETS_SKIP_DIRS = {"custom_components", "deps", "tts", "backups", "node_modules", "www", "__pycache__", "venv", ".venv"}
SECRETS_MAX_DEPTH = 4
SECRETS_MAX_FILES = 20


def find_secret_files(config_dir: str) -> list[Path]:
    """secrets.yaml im Konfigurationsordner und in Unterordnern (Home Assistant erlaubt eine je Ordner)."""
    root = Path(config_dir)
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        depth = len(Path(dirpath).relative_to(root).parts)
        dirnames[:] = [d for d in dirnames if not d.startswith(".") and d not in SECRETS_SKIP_DIRS] if depth < SECRETS_MAX_DEPTH else []
        if "secrets.yaml" in filenames:
            path = Path(dirpath) / "secrets.yaml"
            if path.is_file() and not path.is_symlink():
                found.append(path)
        if len(found) >= SECRETS_MAX_FILES:
            break
    return found


def _read_secret_file(path: Path) -> set[str]:
    values: set[str] = set()
    try:
        import yaml  # noqa: PLC0415  (in HA immer vorhanden)

        class _Loader(yaml.SafeLoader):
            pass

        # Unbekannte Tags (!include, !env_var …) einfach als Text lesen.
        _Loader.add_multi_constructor("", lambda loader, suffix, node: None)
        data = yaml.load(path.read_text(encoding="utf-8"), Loader=_Loader)  # noqa: S506
    except Exception as err:  # noqa: BLE001
        _LOGGER.warning("%s konnte nicht gelesen werden: %s", path.name, err)
        return set()

    def _walk(node: Any) -> None:
        if isinstance(node, dict):
            for value in node.values():
                _walk(value)
        elif isinstance(node, (list, tuple)):
            for value in node:
                _walk(value)
        elif isinstance(node, (str, int, float)) and not isinstance(node, bool):
            text = str(node).strip()
            if len(text) >= MIN_SECRET_LENGTH:
                values.add(text)
                # Mehrzeilige Werte (Zertifikate, Schlüssel): auch jede Zeile einzeln.
                for line in text.splitlines():
                    line = line.strip()
                    if len(line) >= 12:
                        values.add(line)

    _walk(data)
    return values


def load_secret_values(config_dir: str) -> set[str]:
    """Liest die *Werte* aus allen secrets.yaml, damit sie nie im Wiki landen."""
    values: set[str] = set()
    for path in find_secret_files(config_dir):
        values |= _read_secret_file(path)
    return values


# ------------------------------------------------------------------ Schreiben
@dataclass
class WriteResult:
    written: int = 0
    unchanged: int = 0
    skipped_foreign: list[str] = field(default_factory=list)
    removed: int = 0
    scrubbed: int = 0
    orphaned: list[str] = field(default_factory=list)
    skipped_cleanup: int = 0
    pages: dict[str, str] = field(default_factory=dict)


def _is_generated(path: Path) -> bool:
    try:
        with path.open(encoding="utf-8") as fh:
            return fh.readline().strip() == GENERATED_MARKER
    except OSError:
        return False


def _orphan_copies(base: Path, rel: str) -> list[Path]:
    """Kopien einer früher verwaisten Seite in ``_verwaist`` (neueste zuerst)."""
    first = base / ORPHAN_DIR / rel
    stem = first.with_suffix("")
    found = [p for p in [first, *sorted(stem.parent.glob(stem.name + ".*.md"))] if p.is_file() and _is_generated(p)]
    return sorted(found, key=lambda p: p.stat().st_mtime, reverse=True)


def write_pages(
    base_dir: str,
    pages: dict[str, str],
    placeholders: tuple[str, ...],
    vision_placeholders: tuple[str, ...] = (),
    redactor: Redactor | None = None,
) -> WriteResult:
    """Schreibt alle Seiten, erhält Notizen, räumt verwaiste Seiten auf.

    ``pages``: relativer Pfad → Markdown (ohne Marker-Zeile).
    Fremde Dateien (ohne Marker) werden nie überschrieben oder gelöscht.
    """
    base = Path(base_dir)
    base.mkdir(parents=True, exist_ok=True)
    result = WriteResult()
    # Letzte Instanz vor dem Schreiben: nichts erreicht die Platte ungeschwärzt,
    # auch nicht erhaltene Notizen oder Altlasten aus früheren Versionen.
    redactor = redactor or Redactor(set())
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
        # Seite war verwaist und ist zurück: Notiz/Vision aus der Kopie in _verwaist zurückholen.
        restored: list[Path] = []
        for orphan in _orphan_copies(base, rel):
            text = orphan.read_text(encoding="utf-8")
            got = False
            if not has_real_notes(merged, placeholders) and has_real_notes(text, placeholders):
                merged = merge_notes(merged, text, placeholders[0] if placeholders else "")
                got = True
            if vision_placeholders and not has_real_vision(merged, vision_placeholders) and has_real_vision(text, vision_placeholders):
                merged = merge_vision(merged, text, vision_placeholders)
                got = True
            if got:
                restored.append(orphan)
        merged = redactor.redact(merged)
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
        for orphan in restored:  # erst löschen, wenn die Notiz sicher in der Seite steht
            orphan.unlink(missing_ok=True)

    # Verwaiste, früher erzeugte Seiten aufräumen.
    wanted = {str(Path(rel)) for rel in pages}
    existing = [p for p in base.rglob("*.md") if _is_generated(p) and not str(p.relative_to(base)).startswith(ORPHAN_DIR + os.sep)]
    stale = [p for p in existing if str(p.relative_to(base)) not in wanted]
    if len(stale) > 5 and len(stale) * 3 > len(existing):
        # Auffällig viele Seiten würden verschwinden (z. B. unvollständiger Start): nichts verwaisen oder löschen.
        _LOGGER.warning("%s von %s Seiten wären entfallen, das sieht nach einem unvollständigen Lauf aus: nichts wird entfernt", len(stale), len(existing))
        result.skipped_cleanup = len(stale)
        stale = []
    for path in base.rglob("*.md") if stale else []:
        rel = str(path.relative_to(base))
        if rel in wanted or rel.startswith(ORPHAN_DIR + os.sep) or not _is_generated(path):
            continue
        text = path.read_text(encoding="utf-8")
        if has_real_notes(text, placeholders) or has_real_vision(text, vision_placeholders):
            dest = base / ORPHAN_DIR / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            n = 2
            while dest.exists():  # nie eine ältere Kopie überschreiben
                if dest.read_text(encoding="utf-8") == text:
                    break
                dest = base / ORPHAN_DIR / f"{Path(rel).with_suffix('')}.{n}.md"
                n += 1
            if dest.exists():
                path.unlink()
            else:
                shutil.move(str(path), dest)
            result.orphaned.append(rel)
        else:
            path.unlink()
            result.removed += 1
    # Bereits liegende, früher ungeschwärzt geschriebene Dateien (z. B. verwaiste
    # Seiten mit Notizen) nachträglich säubern.
    for path in base.rglob("*.md"):
        if not _is_generated(path):
            continue
        text = path.read_text(encoding="utf-8")
        clean = redactor.redact(text)
        if clean != text:
            tmp = path.with_suffix(".md.tmp")
            tmp.write_text(clean, encoding="utf-8")
            os.replace(tmp, path)
            result.scrubbed += 1
    return result


def list_orphans(base_dir: str) -> list[dict[str, str]]:
    """Verwaiste Seiten (Ordner ``_verwaist``): Pfad relativ zum Wiki und Titel."""
    base = Path(base_dir)
    root = base / ORPHAN_DIR
    out = []
    for path in sorted(root.rglob("*.md")) if root.is_dir() else []:
        if not _is_generated(path):
            continue
        title = path.stem
        try:
            for line in path.read_text(encoding="utf-8").splitlines()[1:12]:
                if line.startswith("# "):
                    title = line[2:].strip()
                    break
        except OSError:
            pass
        out.append({"path": str(path.relative_to(base)), "title": title})
    return out


def delete_orphans(base_dir: str, rels: list[str]) -> list[str]:
    """Löscht verwaiste Seiten. Nur erzeugte Dateien direkt unter ``_verwaist``; alles andere wird ignoriert."""
    base = Path(base_dir).resolve()
    root = (base / ORPHAN_DIR).resolve()
    deleted = []
    for rel in rels:
        path = (base / rel).resolve()
        if root not in path.parents or path.suffix != ".md" or not path.is_file() or not _is_generated(path):
            continue
        path.unlink()
        deleted.append(rel)
        parent = path.parent
        while parent != root and not any(parent.iterdir()):
            parent.rmdir()
            parent = parent.parent
    return deleted
