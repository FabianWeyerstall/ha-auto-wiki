"""Änderungsverlauf: was hat sich im Wiki seit dem letzten Mal geändert?

Gespeichert werden nur Pfad, Titel, Art und ein Hash des (bereits geschwärzten)
Seitentexts, nie der Text selbst. Flüchtige Zeilen (Erzeugungszeit, letzte
Auslösung) zählen nicht als Änderung.
"""

from __future__ import annotations

import hashlib
from typing import Any

HISTORY_KEY = "ha_auto_wiki_history"
HISTORY_VERSION = 1
MAX_LOG = 400
SKIP_KINDS = {"index", "overview", "custom", "glossary"}


def fingerprint(pages: list[Any], volatile: set[str]) -> dict[str, list[str]]:
    """Pfad -> [Titel, Art, Hash] für alle inhaltlichen Seiten."""
    volatile = {v for v in volatile if v}
    out: dict[str, list[str]] = {}
    for page in pages:
        if page.kind in SKIP_KINDS:
            continue
        lines = [ln for ln in page.text.splitlines() if not any(v in ln for v in volatile)]
        digest = hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()[:16]
        out[page.path] = [page.title, page.kind, digest]
    return out


def diff(prev: dict[str, list[str]], cur: dict[str, list[str]], ts: str) -> list[dict[str, str]]:
    """Neue Verlaufseinträge (neu, geändert, entfernt)."""
    entries: list[dict[str, str]] = []
    for path, (title, kind, digest) in cur.items():
        old = prev.get(path)
        if old is None:
            entries.append({"ts": ts, "type": "added", "path": path, "title": title, "kind": kind})
        elif old[2] != digest:
            entries.append({"ts": ts, "type": "changed", "path": path, "title": title, "kind": kind})
    for path, (title, kind, _digest) in prev.items():
        if path not in cur:
            entries.append({"ts": ts, "type": "removed", "path": path, "title": title, "kind": kind})
    return entries


def merge_log(log: list[dict[str, str]], new: list[dict[str, str]]) -> list[dict[str, str]]:
    return (list(new) + list(log))[:MAX_LOG]
