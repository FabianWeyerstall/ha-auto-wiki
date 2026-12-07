"""Erkennung typischer Smart-Home-Muster aus der Konfiguration (deterministisch)."""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any

from .explain import as_list, get_actions, get_conditions, get_triggers
from .quirks import HELPER_DOMAINS, collect_entities

MOTION = re.compile(r"bewegung|motion|presence|präsenz|praesenz|occupancy", re.I)
OPENING = re.compile(r"fenster|window|tür|tuer|door|contact|kontakt", re.I)
BATTERY = re.compile(r"batter|akku", re.I)
VACATION = re.compile(r"urlaub|anwesenheit|simulation|vacation|presence.?sim", re.I)
TEMPERATURE = re.compile(r"temperatur|temperature|helligkeit|lux|illuminance|wetter|weather", re.I)
SWITCHING = ("turn_on", "turn_off", "toggle")
LIGHTS = ("light", "switch")


def _walk(node: Any):
    if isinstance(node, dict):
        yield node
        for v in node.values():
            yield from _walk(v)
    elif isinstance(node, list):
        for v in node:
            yield from _walk(v)


def _services(actions: Any) -> set[str]:
    out = set()
    for d in _walk(actions):
        for key in ("action", "service"):
            if isinstance(d.get(key), str) and "." in d[key]:
                out.add(d[key])
    return out


def _platform(trig: Any) -> str:
    return str(trig.get("trigger", trig.get("platform", ""))) if isinstance(trig, dict) else ""


def detect(config: dict[str, Any], kind: str, alias: str, labels: list[str], name_fn: Callable[[str], str],
           affected_domains: set[str]) -> list[str]:
    """Liefert Muster-Schlüssel (wichtigste zuerst, höchstens zwei)."""
    found: list[str] = []
    triggers = [t for t in get_triggers(config) if isinstance(t, dict)] if kind == "automation" else []
    conditions = get_conditions(config)
    actions = get_actions(config)
    services = _services(actions)
    service_domains = {s.split(".", 1)[0] for s in services}
    trig_entities = sorted(collect_entities(triggers))
    cond_entities = sorted(collect_entities(conditions))
    trig_text = " ".join(f"{e} {name_fn(e)}" for e in trig_entities)
    all_text = f"{alias} {' '.join(labels)} {trig_text}"
    platforms = {_platform(t) for t in triggers}
    notify = bool({"notify", "persistent_notification", "tts"} & service_domains)
    has_wait = any("delay" in d or "wait_template" in d or "wait_for_trigger" in d for d in _walk(actions)) or \
        any(t.get("for") for t in triggers)
    switch_on = any(s.split(".", 1)[0] in LIGHTS and s.endswith(SWITCHING[0]) for s in services)
    template_random = any("random" in str(v) for d in _walk(config) for v in d.values() if isinstance(v, str))

    def add(key: str) -> None:
        if key not in found:
            found.append(key)

    if VACATION.search(f"{alias} {' '.join(labels)}") or (template_random and (switch_on or "cover" in affected_domains)):
        add("presence_sim")
    if notify and any(BATTERY.search(f"{e} {name_fn(e)}") for e in trig_entities):
        add("battery")
    if switch_on and (MOTION.search(trig_text) or any(t.get("type") == "motion" for t in triggers)):
        add("motion_light_delay" if has_wait or config.get("mode") == "restart" else "motion_light")
    if "climate" in affected_domains and OPENING.search(trig_text):
        add("window_heating")
    if "cover" in affected_domains and ("sun" in platforms or any(c.get("condition") == "sun" for c in conditions if isinstance(c, dict))
                                        or TEMPERATURE.search(trig_text + " ".join(cond_entities))):
        add("cover_sun")
    if notify and "numeric_state" in platforms:
        add("threshold_alert")
    if notify and OPENING.search(trig_text) and any(t.get("for") for t in triggers):
        add("open_alert")
    ids = [t.get("id") for t in triggers if t.get("id")]
    chooses_by_id = any(d.get("condition") == "trigger" for d in _walk(actions))
    if (len(ids) >= 2 and chooses_by_id) or (platforms & {"event", "device"} and re.search(r"button|taste|remote|fernbedienung|schalter", all_text, re.I) and len(ids) >= 2):
        add("remote")
    if triggers and platforms <= {"time", "time_pattern", "sun", "calendar"}:
        add("schedule")
    if platforms & {"zone"} or any(e.startswith(("person.", "device_tracker.")) for e in trig_entities):
        add("presence")
    if any(t.get("event_type") == "timer.finished" for t in triggers) or any(e.startswith("timer.") for e in trig_entities):
        add("timer_end")
    if platforms == {"homeassistant"}:
        add("startup")
    if platforms & {"webhook", "tag", "conversation"} and len(platforms) == len(platforms & {"webhook", "tag", "conversation"}):
        add("external")
    if kind == "script" and not found:
        helpers = any(e.split(".", 1)[0] in HELPER_DOMAINS for e in collect_entities(actions))
        add("script_scene" if "scene" in service_domains or len(actions) > 3 else ("script_helpers" if helpers else "script_simple"))
    return found[:2]
