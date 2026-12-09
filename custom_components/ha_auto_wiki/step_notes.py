"""Erklärungen pro Schritt einer Automation/eines Skripts (von Claude/Gemini über MCP geschrieben).

Eine Erklärung hängt am Schritt selbst, nicht an seiner Position: Schlüssel ist der Name (``alias``),
sonst ein Fingerabdruck des Inhalts. Ändert sich ein Schritt, bleibt seine alte Erklärung sichtbar und
wird als „bitte prüfen“ markiert; alle anderen Schritte bleiben unberührt.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any

from homeassistant.helpers.storage import Store

STORE_KEY = "ha_auto_wiki_steps"
STORE_VERSION = 1
MAX_NOTES_PER_PAGE = 60
MAX_TEXT_CHARS = 700

OK, STALE, NONE = "ok", "stale", "none"


@dataclass
class StepInfo:
    """Ein Schritt der obersten Ebene, so wie er im Wiki steht."""

    n: int  # 1-basiert
    key: str  # alias oder Fingerabdruck
    fp: str  # Fingerabdruck des Inhalts
    sig: str  # Art des Schritts (action, delay, choose …), für das Zuordnen geänderter Schritte
    local: str  # automatisch erzeugter Text


def fingerprint(step: Any) -> str:
    raw = json.dumps(step, sort_keys=True, default=str, ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]


def step_signature(step: Any) -> str:
    if not isinstance(step, dict):
        return "other"
    for key in ("action", "service", "delay", "wait_template", "wait_for_trigger", "choose", "if", "repeat", "parallel",
                "sequence", "condition", "event", "variables", "scene", "stop"):
        if key in step:
            return key
    return "other"


def step_key(step: Any) -> str:
    alias = step.get("alias") if isinstance(step, dict) else None
    return f"alias:{alias}" if isinstance(alias, str) and alias.strip() else f"fp:{fingerprint(step)}"


def match(infos: list[StepInfo], notes: list[dict[str, Any]]) -> list[tuple[dict[str, Any] | None, str]]:
    """Ordnet gespeicherte Erklärungen den aktuellen Schritten zu: (Erklärung | None, Status)."""
    result: list[tuple[dict[str, Any] | None, str]] = [(None, NONE)] * len(infos)
    used: set[int] = set()

    def free(pred: Any) -> list[int]:
        return [i for i, note in enumerate(notes) if i not in used and pred(note)]

    # 1. unveränderte Schritte (gleicher Inhalt)
    for pos, info in enumerate(infos):
        hit = free(lambda note, f=info.fp: note.get("fp") == f)
        if hit:
            used.add(hit[0])
            result[pos] = (notes[hit[0]], OK)
    # 2. gleicher Name, aber geänderter Inhalt
    for pos, info in enumerate(infos):
        if result[pos][1] != NONE or not info.key.startswith("alias:"):
            continue
        hit = free(lambda note, k=info.key: note.get("key") == k)
        if hit:
            used.add(hit[0])
            result[pos] = (notes[hit[0]], STALE)
    # 3. Rest: geänderte Schritte ohne Namen der Reihe nach, nur bei gleicher Art
    for pos, info in enumerate(infos):
        if result[pos][1] != NONE:
            continue
        hit = free(lambda note, s=info.sig: note.get("sig") == s and str(note.get("key", "")).startswith("fp:"))
        if hit:
            used.add(hit[0])
            result[pos] = (notes[hit[0]], STALE)
    return result


def clean_text(text: str) -> str:
    """Eine Zeile, kein Markdown-Aufbau, begrenzte Länge."""
    one = " ".join(str(text).replace("```", "").split()).lstrip("#>-* ").strip()
    return one[:MAX_TEXT_CHARS]


class StepNotes:
    """Gespeichert im Store; überlebt Neustarts, Neuerzeugung und Änderungen der Automation."""

    def __init__(self, hass: Any) -> None:
        self._store: Store[dict[str, Any]] = Store(hass, STORE_VERSION, STORE_KEY)
        self.entries: dict[str, list[dict[str, Any]]] = {}
        self._loaded = False

    async def async_load(self) -> None:
        if not self._loaded:
            data = await self._store.async_load() or {}
            self.entries = data.get("entries", {})
            self._loaded = True

    async def async_save(self) -> None:
        await self._store.async_save({"entries": self.entries})

    def snapshot(self) -> dict[str, list[dict[str, Any]]]:
        return {p: list(v) for p, v in self.entries.items()}

    def put(self, path: str, infos: list[StepInfo], items: list[tuple[int, str]], model: str, stamp: str) -> int:
        """Erklärungen für Schritte (Nummer, Text) speichern; andere Erklärungen der Seite bleiben."""
        notes = list(self.entries.get(path, []))
        current = match(infos, notes)
        by_n = {info.n: (info, found) for info, found in zip(infos, current, strict=True)}
        saved = 0
        for n, text in items:
            if n not in by_n or not clean_text(text):
                continue
            info, (old, _status) = by_n[n]
            if old is not None:
                notes = [x for x in notes if x is not old]
            notes.append({"key": info.key, "fp": info.fp, "sig": info.sig, "idx": info.n, "text": clean_text(text), "model": model, "ts": stamp})
            saved += 1
        notes.sort(key=lambda x: int(x.get("idx", 0)))
        self.entries[path] = notes[-MAX_NOTES_PER_PAGE:]
        return saved
