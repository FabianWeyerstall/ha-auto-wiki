"""Eigene Wiki-Seiten: vom Nutzer (oder Claude) angelegt, nie vom Generator überschrieben.

Dateiformat (``<wiki>/custom/<slug>.md``)::

    <!-- ha_auto_wiki: custom page - edited by hand, never regenerated -->
    <!-- meta: {"title": "...", "category": "...", "labels": [...], "by": "user|claude", "created": "...", "updated": "..."} -->
    Markdown-Text der Seite (ohne Titelzeile)
"""

from __future__ import annotations

import json
import os
import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .const import CUSTOM_DIR, CUSTOM_MARKER

MAX_TITLE = 120
MAX_BODY = 50000
MAX_CATEGORY = 60
MAX_LABELS = 10
MAX_LABEL = 40
META_RE = re.compile(r"^<!-- meta: (\{.*\}) -->$")
WIKILINK_RE = re.compile(r"\[\[([^\]|]+?)(?:\|([^\]]+?))?\]\]")
RESERVED = {"index"}


class CustomPageError(Exception):
    """Eigene Seite konnte nicht gespeichert/gelöscht werden."""


@dataclass
class CustomPage:
    path: str  # relativ zum Wiki, z. B. custom/wechselrichter.md
    title: str
    body: str
    category: str = ""
    labels: list[str] = field(default_factory=list)
    by: str = "user"  # "user" | "claude"
    created: str = ""
    updated: str = ""


def slugify(text: str) -> str:
    text = str(text).translate(str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss", "Ä": "ae", "Ö": "oe", "Ü": "ue"}))
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower() or "seite"


def clean_fields(title: str, body: str, category: str, labels: list[str], redact: Any) -> tuple[str, str, str, list[str]]:
    """Prüft Längen und schwärzt Geheimnisse (``redact(text) -> text``)."""
    title = " ".join(str(title).split())
    if not title:
        raise CustomPageError("title is required")
    if len(title) > MAX_TITLE:
        raise CustomPageError("title too long")
    if len(body) > MAX_BODY:
        raise CustomPageError("text too long")
    category = " ".join(str(category or "").split())[:MAX_CATEGORY]
    clean_labels: list[str] = []
    for label in labels or []:
        label = " ".join(str(label).split())[:MAX_LABEL]
        if label and label not in clean_labels:
            clean_labels.append(label)
    if len(clean_labels) > MAX_LABELS:
        raise CustomPageError("too many labels")
    return redact(title), redact(body).replace(CUSTOM_MARKER, "").strip() + "\n", redact(category), [redact(x) for x in clean_labels]


def serialize(page: CustomPage) -> str:
    meta = {"title": page.title, "category": page.category, "labels": page.labels, "by": page.by,
            "created": page.created, "updated": page.updated}
    return f"{CUSTOM_MARKER}\n<!-- meta: {json.dumps(meta, ensure_ascii=False)} -->\n{page.body.rstrip()}\n"


def parse(text: str, path: str) -> CustomPage | None:
    lines = text.split("\n")
    if not lines or lines[0].strip() != CUSTOM_MARKER:
        return None
    meta: dict[str, Any] = {}
    body_start = 1
    if len(lines) > 1:
        m = META_RE.match(lines[1].strip())
        if m:
            try:
                meta = json.loads(m.group(1))
            except ValueError:
                meta = {}
            body_start = 2
    title = str(meta.get("title") or Path(path).stem.replace("-", " ").title())
    labels = [str(x) for x in meta.get("labels", []) if x] if isinstance(meta.get("labels"), list) else []
    return CustomPage(
        path=path, title=title, body="\n".join(lines[body_start:]).strip() + "\n", category=str(meta.get("category") or ""),
        labels=labels, by="claude" if meta.get("by") == "claude" else "user",
        created=str(meta.get("created") or ""), updated=str(meta.get("updated") or ""),
    )


def load_custom_pages(base_dir: str) -> list[CustomPage]:
    """Alle eigenen Seiten lesen (im Executor aufrufen)."""
    folder = Path(base_dir) / CUSTOM_DIR
    pages: list[CustomPage] = []
    if not folder.is_dir():
        return pages
    for file in sorted(folder.glob("*.md")):
        try:
            page = parse(file.read_text(encoding="utf-8"), f"{CUSTOM_DIR}/{file.name}")
        except OSError:
            continue
        if page is not None:
            pages.append(page)
    return pages


def _target(base_dir: str, path: str) -> Path:
    base = (Path(base_dir) / CUSTOM_DIR).resolve()
    target = (Path(base_dir) / path).resolve()
    try:
        target.relative_to(base)
    except ValueError as err:
        raise CustomPageError("path outside custom pages") from err
    if target.parent != base or target.suffix != ".md":
        raise CustomPageError("invalid path")
    return target


def unique_path(base_dir: str, title: str) -> str:
    folder = Path(base_dir) / CUSTOM_DIR
    slug = slugify(title)
    if slug in RESERVED:
        slug += "-seite"
    candidate, n = slug, 2
    while (folder / f"{candidate}.md").exists() or Path(base_dir, "custom", f"{candidate}.md").exists():
        candidate = f"{slug}-{n}"
        n += 1
    return f"{CUSTOM_DIR}/{candidate}.md"


def write_custom_page(base_dir: str, page: CustomPage, *, must_exist: bool) -> None:
    target = _target(base_dir, page.path)
    if must_exist:
        if not target.is_file() or parse(target.read_text(encoding="utf-8"), page.path) is None:
            raise CustomPageError("unknown custom page")
    elif target.exists():
        raise CustomPageError("page already exists")
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".md.tmp")
    tmp.write_text(serialize(page), encoding="utf-8")
    os.replace(tmp, target)


def delete_custom_page(base_dir: str, path: str) -> None:
    target = _target(base_dir, path)
    if not target.is_file() or parse(target.read_text(encoding="utf-8"), path) is None:
        raise CustomPageError("unknown custom page")
    target.unlink()


def resolve_links(text: str, resolver: dict[str, str], link: Any, from_path: str, titles: dict[str, str]) -> str:
    """``[[Ziel]]`` oder ``[[Ziel|Beschriftung]]`` in normale Links wandeln; Unbekanntes bleibt als Text."""

    def repl(match: re.Match[str]) -> str:
        target = match.group(1).strip()
        label = (match.group(2) or "").strip()
        key = target.lower()
        path = resolver.get(key) or resolver.get(slugify(target))
        if not path:
            return f"{label or target} _(?)_"
        return link(from_path, path, label or titles.get(path) or target)

    return WIKILINK_RE.sub(repl, text)
