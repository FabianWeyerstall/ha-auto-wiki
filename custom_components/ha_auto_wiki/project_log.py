"""Projektseiten mit Verlauf: eigene Seiten (Kategorie „Projekte“), an die Einträge oben angehängt werden.

Aufbau des Seitentexts (Überschriften je nach Sprache)::

    ## Worum geht es?      (Kurzbeschreibung, nur beim Anlegen oder wenn ``summary`` übergeben wird)
    ## Aktueller Stand     (erste Zeile automatisch: Version + Datum; darunter optional ``status``)
    ## Beteiligte Teile    (Liste, nur wenn ``parts`` übergeben wird)
    ## Verlauf             (neueste Einträge oben, alte Einträge bleiben unverändert)
"""

from __future__ import annotations

import re

PROJECT_CATEGORY = {"de": "Projekte", "en": "Projects"}
CATEGORY_ALIASES = {"projekte", "projects"}

HEADINGS = {
    "de": {"about": "Worum geht es?", "state": "Aktueller Stand", "parts": "Beteiligte Teile", "log": "Verlauf",
           "version": "Version", "why": "Warum", "none": "Noch keine Beschreibung."},
    "en": {"about": "What is it about?", "state": "Current state", "parts": "Parts involved", "log": "History",
           "version": "Version", "why": "Why", "none": "No description yet."},
}
ALL_HEADINGS = {v for lang in HEADINGS.values() for v in (lang["about"], lang["state"], lang["parts"], lang["log"])}
VERSION_LINE = re.compile(r"^\*\*Version:\*\*")


def _split(body: str) -> tuple[list[str], dict[str, list[str]]]:
    """Text in Abschnitte nach ``## Überschrift`` zerlegen. Reihenfolge der Überschriften bleibt erhalten."""
    order: list[str] = []
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line in body.split("\n"):
        m = re.match(r"^## (.+?)\s*$", line)
        if m and m.group(1) in ALL_HEADINGS:
            current = m.group(1)
            order.append(current)
            sections[current] = []
        elif current is not None:
            sections[current].append(line)
    return order, sections


def _strip(lines: list[str]) -> list[str]:
    while lines and not lines[0].strip():
        lines = lines[1:]
    while lines and not lines[-1].strip():
        lines = lines[:-1]
    return lines


def _find(order: list[str], key: str) -> str | None:
    names = {HEADINGS[lang][key] for lang in HEADINGS}
    return next((h for h in order if h in names), None)


def is_project_page(category: str) -> bool:
    return category.strip().lower() in CATEGORY_ALIASES


def _one_line(text: str) -> str:
    return " ".join(str(text).split())


def apply_entry(body: str | None, *, lang: str, date: str, text: str, version: str = "", why: str = "", author: str = "",
                summary: str = "", status: str = "", parts: list[str] | None = None) -> str:
    """Neuen Seitentext berechnen. ``body=None`` legt die Seite neu an. Alte Verlaufseinträge werden nie verändert."""
    h = HEADINGS[lang]
    order, sec = _split(body or "")
    about_h = _find(order, "about") or h["about"]
    state_h = _find(order, "state") or h["state"]
    parts_h = _find(order, "parts") or h["parts"]
    log_h = _find(order, "log") or h["log"]

    about = _strip(sec.get(about_h, []))
    if summary.strip():
        about = _strip(summary.strip().split("\n"))
    elif not about:
        about = [h["none"]]

    old_state = _strip(sec.get(state_h, []))
    old_status = [x for x in old_state if not VERSION_LINE.match(x)]
    new_status = _strip(status.strip().split("\n")) if status.strip() else _strip(old_status)
    old_version = next((x for x in old_state if VERSION_LINE.match(x)), "")
    version = _one_line(version)
    if version:
        vline = f"**{h['version']}:** {version} · {date}"
    else:
        vline = old_version or f"**{h['version']}:** {date}"
    state = [vline] + ([""] + new_status if new_status else [])

    parts_lines = [x for x in _strip(sec.get(parts_h, [])) if x.strip()]
    for part in parts or []:
        item = "- " + _one_line(part)
        if _one_line(part) and item not in parts_lines:
            parts_lines.append(item)

    head = f"**{date}**" + (f" · v{version.lstrip('vV')}" if version else "") + (f" · {_one_line(author)}" if author.strip() else "")
    entry = f"- {head}: {_one_line(text)}"
    if why.strip():
        entry += f" *{h['why']}:* {_one_line(why)}"
    log_lines = [x for x in _strip(sec.get(log_h, [])) if x.strip()]

    out = [f"## {about_h}", "", *about, "", f"## {state_h}", "", *state, ""]
    if parts_lines:
        out += [f"## {parts_h}", "", *parts_lines, ""]
    out += [f"## {log_h}", "", entry, *log_lines]
    return "\n".join(out).rstrip() + "\n"


def find_project(pages: dict[str, object], title: str) -> str | None:
    """Pfad der Projektseite mit diesem Titel (ohne Groß-/Kleinschreibung) oder ``None``."""
    want = _one_line(title).casefold()
    for path, page in pages.items():
        if _one_line(page.title).casefold() == want:  # type: ignore[attr-defined]
            return path
    return None
