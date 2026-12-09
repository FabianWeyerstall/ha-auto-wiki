"""Verständlicher Ablauf einer Automation/eines Skripts (von Claude/Gemini über MCP geschrieben).

Aufbau wie in professionellen Werkzeugen: ein Satz zur Absicht, darunter Gruppen gleichartiger Schritte
(„Erdgeschoss: 8 Rollläden öffnen“) statt einer Zeile pro Schritt. Eine Gruppe hängt an den Schritten selbst
(Fingerabdruck des Inhalts, sonst Name), nicht an ihrer Position. Ändert sich ein Schritt, bleibt die Gruppe
sichtbar und wird einmal als „bitte prüfen“ markiert; Umsortieren oder Einfügen anderer Schritte stört nicht.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Any

from homeassistant.helpers.storage import Store

STORE_KEY = "ha_auto_wiki_steps"
STORE_VERSION = 1
MAX_TEXT_CHARS = 500
MAX_TITLE_CHARS = 90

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


@dataclass
class GroupView:
    """Eine Gruppe, zugeordnet zu den aktuellen Schritten."""

    group: dict[str, Any]
    steps: list[int]  # Schrittnummern (1-basiert), in Reihenfolge
    status: str  # ok | stale


def resolve(infos: list[StepInfo], flow: dict[str, Any] | None) -> tuple[list[GroupView], list[int]]:
    """Ordnet gespeicherte Gruppen den Schritten zu: (Gruppen in Seitenreihenfolge, Nummern ohne Gruppe)."""
    groups = (flow or {}).get("groups", [])
    claimed: dict[int, int] = {}  # Schrittnummer -> Gruppenindex
    missing: list[list[dict[str, Any]]] = [[] for _ in groups]
    # 1. unveränderte Schritte (gleicher Inhalt)
    for gi, group in enumerate(groups):
        for member in group.get("items", []):
            hit = next((i.n for i in infos if i.n not in claimed and i.fp == member.get("fp")), None)
            if hit is None:
                missing[gi].append(member)
            else:
                claimed[hit] = gi
    # 2. geänderte Schritte: gleicher Name, sonst gleiche Art in Reihenfolge
    for gi, miss in enumerate(missing):
        for member in miss:
            key, sig = str(member.get("key", "")), member.get("sig")
            hit = next((i.n for i in infos if i.n not in claimed and key.startswith("alias:") and i.key == key), None)
            if hit is None:
                hit = next((i.n for i in infos if i.n not in claimed and not i.key.startswith("alias:") and i.sig == sig), None)
            if hit is not None:
                claimed[hit] = gi
    views = []
    for gi, group in enumerate(groups):
        steps = sorted(n for n, g in claimed.items() if g == gi)
        if steps:
            exact = len(steps) == len(group.get("items", [])) and all(
                infos[n - 1].fp in {m.get("fp") for m in group["items"]} for n in steps)
            views.append(GroupView(group, steps, OK if exact else STALE))
    views.sort(key=lambda v: v.steps[0])
    return views, [i.n for i in infos if i.n not in claimed]


def clean_text(text: str, limit: int = MAX_TEXT_CHARS) -> str:
    """Eine Zeile, kein Markdown-Aufbau, begrenzte Länge."""
    one = " ".join(str(text).replace("```", "").split()).lstrip("#>-* ").strip()
    return one[:limit]


class StepNotes:
    """Gespeichert im Store; überlebt Neustarts, Neuerzeugung und Änderungen der Automation."""

    def __init__(self, hass: Any) -> None:
        self._store: Store[dict[str, Any]] = Store(hass, STORE_VERSION, STORE_KEY)
        self.flows: dict[str, dict[str, Any]] = {}
        self._loaded = False

    async def async_load(self) -> None:
        if not self._loaded:
            data = await self._store.async_load() or {}
            self.flows = data.get("flows", {})
            self._loaded = True

    async def async_save(self) -> None:
        await self._store.async_save({"flows": self.flows})

    def snapshot(self) -> dict[str, dict[str, Any]]:
        return dict(self.flows)

    def put(self, path: str, infos: list[StepInfo], intent: str, groups: list[tuple[str, str, list[int]]], model: str, stamp: str) -> None:
        """Ablauf der Seite ersetzen: Absicht und Gruppen (Titel, Text, Schrittnummern). Jeder Schritt höchstens in einer Gruppe."""
        seen: set[int] = set()
        stored = []
        for title, text, numbers in groups:
            nums = sorted(set(numbers))
            if not nums or nums[0] < 1 or nums[-1] > len(infos) or seen & set(nums):
                raise ValueError(f"Invalid steps in group: {title}")
            seen |= set(nums)
            stored.append({
                "title": clean_text(title, MAX_TITLE_CHARS), "text": clean_text(text),
                "items": [{"fp": infos[n - 1].fp, "key": infos[n - 1].key, "sig": infos[n - 1].sig} for n in nums],
            })
        self.flows[path] = {"intent": clean_text(intent), "groups": stored, "model": model, "ts": stamp}
