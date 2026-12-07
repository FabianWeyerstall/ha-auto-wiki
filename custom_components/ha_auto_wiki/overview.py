"""Gesamtüberblick: Themen-Landkarte und Tagesablauf.

Alles hier arbeitet deterministisch auf dem Snapshot und den analysierten Automationen/Skripten.
Die Landkarte (``SystemMap``) ist bewusst als Graph angelegt (Knoten und Kanten, ``to_graph``),
damit daraus später eine grafische Karte entstehen kann, ohne neu zu gruppieren.
"""

from __future__ import annotations

import re
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import Any

from .explain import as_list, get_conditions, get_triggers

HELPER_PREFIXES = ("input_", "counter", "timer", "schedule")
# Entitäten, die fast jede Automation berührt und die deshalb keine Verbindung zwischen Themen belegen.
COMMON_DOMAINS = {"sun", "person", "zone", "weather", "device_tracker", "automation", "script", "persistent_notification"}

DOMAIN_TOPIC = {
    "light": "light", "climate": "heating", "fan": "heating", "humidifier": "heating", "water_heater": "heating",
    "cover": "covers", "media_player": "audio", "lock": "security", "alarm_control_panel": "security",
    "camera": "security", "siren": "security", "vacuum": "cleaning", "switch": "switches",
}
DOMAIN_ORDER = list(DOMAIN_TOPIC)

PHASES = ("morning", "day", "evening", "night", "presence", "recurring", "startup", "variable", "reactive")


@dataclass
class Topic:
    key: str
    name: str
    origin: str  # "label" | "domain" | "other"
    confidence: str  # "high" | "medium" | "low"
    why: str = ""
    items: list[Any] = field(default_factory=list)  # Analyzed (Automationen und Skripte)
    entities: set[str] = field(default_factory=set)
    dashboards: list[Any] = field(default_factory=list)  # DashboardInfo
    areas: list[str] = field(default_factory=list)
    devices: list[str] = field(default_factory=list)
    helpers: list[str] = field(default_factory=list)  # Namen
    touches: dict[str, list[str]] = field(default_factory=dict)  # Themen-Key -> gemeinsame Namen
    item_devices: dict[str, set[str]] = field(default_factory=dict)  # Seitenpfad -> Namen der genutzten Geräte
    custom: list[Any] = field(default_factory=list)  # CustomPage mit passendem Label
    guessed: set[str] = field(default_factory=set)
    guessed_devices: set[str] = field(default_factory=set)  # Geräte, die nur wegen ihres Namens hier stehen  # Seitenpfade, die nur vermutet hier einsortiert sind


@dataclass
class SystemMap:
    topics: list[Topic] = field(default_factory=list)
    loose_dashboards: list[Any] = field(default_factory=list)
    loose_devices: list[tuple[str, str | None]] = field(default_factory=list)  # (Gerät, Bereich) ohne Thema
    topic_of: dict[str, str] = field(default_factory=dict)  # Seitenpfad der Automation/des Skripts -> Themen-Key
    unlabeled: list[dict[str, Any]] = field(default_factory=list)  # Automationen/Skripte ohne Label, mit Vorschlag

    def to_graph(self) -> dict[str, list[dict[str, Any]]]:
        """Knoten und Kanten (Thema, Automation, Skript, Dashboard, Helfer, Bereich) für eine spätere grafische Karte."""
        nodes: dict[str, dict[str, Any]] = {}
        edges: list[dict[str, str]] = []

        def node(nid: str, kind: str, title: str, path: str | None = None, **extra: Any) -> str:
            nodes.setdefault(nid, {"id": nid, "kind": kind, "title": title, "path": path, **extra})
            return nid

        for topic in self.topics:
            tid = node(f"topic:{topic.key}", "topic", topic.name, "overview/topics.md", confidence=topic.confidence)
            for a in topic.items:
                nid = node(f"{a.item.kind}:{a.path}", a.item.kind, a.title, a.path)
                edges.append({"source": tid, "target": nid, "rel": "contains"})
            for d in topic.dashboards:
                edges.append({"source": tid, "target": node(f"dashboard:{d.url_path}", "dashboard", d.title), "rel": "shows"})
            for area in topic.areas:
                edges.append({"source": tid, "target": node(f"area:{area}", "area", area), "rel": "located_in"})
            for cp in topic.custom:
                edges.append({"source": tid, "target": node(f"page:{cp.path}", "page", cp.title, cp.path), "rel": "documents"})
            for helper in topic.helpers:
                edges.append({"source": tid, "target": node(f"helper:{helper}", "helper", helper), "rel": "uses"})
            for dev in topic.devices:
                did = node(f"device:{dev}", "device", dev)
                edges.append({"source": tid, "target": did, "rel": "has"})
                for a in topic.items:
                    if dev in topic.item_devices.get(a.path, ()):
                        edges.append({"source": f"{a.item.kind}:{a.path}", "target": did, "rel": "uses"})
            for other, via in topic.touches.items():
                if topic.key < other:
                    edges.append({"source": tid, "target": f"topic:{other}", "rel": "shares", "via": ", ".join(via[:3])})
        for name, area in self.loose_devices:
            did = node(f"device:{name}", "device", name, loose=True)
            if area:
                edges.append({"source": did, "target": node(f"area:{area}", "area", area), "rel": "located_in"})
        return {"nodes": list(nodes.values()), "edges": edges}


def _is_helper(entity_id: str) -> bool:
    return entity_id.split(".", 1)[0].startswith(HELPER_PREFIXES)


def _item_domain_topic(a: Any, services: set[str]) -> str:
    counts = Counter(domain for _, _, domain in a.affected if domain in DOMAIN_TOPIC)
    if counts:
        best = max(counts.items(), key=lambda kv: (kv[1], -DOMAIN_ORDER.index(kv[0])))[0]
        return DOMAIN_TOPIC[best]
    if {"notify", "persistent_notification", "tts"} & services:
        return "notifications"
    return "other"


def build_system_map(snapshot: Any, items: list[Any], dashboards: list[Any], dash_labels: dict[str, list[str]],
                     dash_matches: dict[str, list[Any]], services_of: Any, t: Any, custom_pages: list[Any] | None = None) -> SystemMap:
    s = snapshot
    topics: dict[str, Topic] = {}
    topic_of: dict[str, str] = {}

    # 1) Labels: sicherste Gruppierung, weil der Nutzer sie selbst vergeben hat
    for label in sorted(s.labels):
        label_entities = {eid for eid, info in s.entities.items() if label in info.labels}
        tagged = [a for a in items if label in a.item.labels]
        if not tagged and not label_entities:
            continue
        topics[f"label-{label}"] = Topic(
            key=f"label-{label}", name=label, origin="label", confidence="high",
            why=t("ov_why_label", label=label), items=list(tagged), entities=set(label_entities),
        )
        for a in tagged:
            topic_of.setdefault(a.path, f"label-{label}")

    # 2) Rest: erst über Entitäten mit Label (z. B. Sensor mit Label „BBQ“), dann über die gesteuerten Gerätearten
    labelled = {k: t_.entities for k, t_ in topics.items() if t_.origin == "label"}
    for a in items:
        if a.path in topic_of:
            continue
        mine = {e for e in a.entities if e.split(".", 1)[0] not in COMMON_DOMAINS}
        scores = {k: len(mine & ents) for k, ents in labelled.items()}
        best = max(scores, key=scores.get) if scores else None
        if best and scores[best] >= 2 and scores[best] * 2 >= len(mine):
            topics[best].items.append(a)
            topics[best].guessed.add(a.path)
            topic_of[a.path] = best
            continue
        key = _item_domain_topic(a, services_of(a))
        if key not in topics:
            origin, conf = ("other", "low") if key == "other" else ("domain", "medium")
            topics[key] = Topic(key=key, name=t(f"ov_topic_{key}"), origin=origin, confidence=conf,
                                why=t("ov_why_other") if key == "other" else t("ov_why_domain", kind=t(f"ov_topic_{key}")))
        topics[key].items.append(a)
        topic_of[a.path] = key

    # 2b) Eigene Seiten mit Label: beim gleichnamigen Thema einsortieren, sonst eigenes Thema
    for cp in custom_pages or []:
        for label in cp.labels:
            topic = next((tp for tp in topics.values() if tp.name.lower() == label.lower()), None)
            if topic is None:
                key = f"custom-{label}"
                topic = topics.setdefault(key, Topic(key=key, name=label, origin="custom", confidence="high", why=t("ov_why_custom")))
            if cp not in topic.custom:
                topic.custom.append(cp)

    # 3) Dashboards: über Labels, sonst über die meisten passenden Automationen
    loose = []
    for d in dashboards:
        keys = [f"label-{lbl}" for lbl in dash_labels.get(d.url_path, []) if f"label-{lbl}" in topics]
        if not keys:
            votes = Counter(topic_of.get(next((a.path for a in items if (a.item.kind, a.item.key) == (m.kind, m.key)), ""), "")
                            for m in dash_matches.get(d.url_path, []))
            votes.pop("", None)
            if votes:
                keys = [votes.most_common(1)[0][0]]
        for key in keys:
            topics[key].dashboards.append(d)
            topics[key].entities |= set(d.entities) & {e for e in d.entities if _is_helper(e)}
        if not keys:
            loose.append(d)

    # 4) Räume, Geräte, Helfer
    for topic in topics.values():
        for a in topic.items:
            topic.entities |= {e for e in a.entities if e.split(".", 1)[0] not in COMMON_DOMAINS}
        infos = [s.info(e) for e in topic.entities]
        topic.areas = sorted({i.area for i in infos if i.area} | {a.item.area for a in topic.items if a.item.area})
        topic.devices = sorted({i.device for i in infos if i.device and not _is_helper(i.entity_id)})
        for a in topic.items:
            used = {s.info(e).device for e in a.entities if s.info(e).device and not _is_helper(e)}
            topic.item_devices[a.path] = {d for d in used if d in topic.devices}
        topic.helpers = sorted({i.name for i in infos if _is_helper(i.entity_id)})
        topic.items.sort(key=lambda a: (a.item.kind, a.title.lower()))

    # 5) Verbindungen: gemeinsame Helfer oder Entitäten, die zu einem anderen Thema gehören
    owned: dict[str, set[str]] = {}
    for key, topic in topics.items():
        owned[key] = {e for e in topic.entities if _is_helper(e)} | {
            e for eid, info in s.entities.items() for e in [eid] if topic.origin == "label" and topic.name in info.labels
        }
    for key, topic in topics.items():
        mine = set().union(*[a.entities for a in topic.items]) if topic.items else set()
        for other, theirs in owned.items():
            if other == key:
                continue
            shared = {e for e in mine & theirs if e.split(".", 1)[0] not in COMMON_DOMAINS}
            if shared:
                topic.touches[other] = sorted(s.name(e) for e in shared)
    # 6) Geräte, die in keiner Automation vorkommen: über den Label-Namen im Gerätenamen (vermutet) oder „ohne Thema“
    known = {d for topic in topics.values() for d in topic.devices}
    loose_devices: list[tuple[str, str | None]] = []
    by_label = [(topic.name.lower(), topic) for topic in topics.values() if topic.origin == "label"]
    for dev in sorted(s.devices.values(), key=lambda d: d.name.lower()):
        if dev.name in known:
            continue
        match = next((tp for needle, tp in by_label if needle and needle in dev.name.lower()), None)
        if match:
            match.devices.append(dev.name)
            match.devices.sort()
            if dev.area and dev.area not in match.areas:
                match.areas.append(dev.area)
                match.areas.sort()
            match.guessed_devices.add(dev.name)
        else:
            loose_devices.append((dev.name, dev.area))
    ordered = sorted(topics.values(), key=lambda x: ({"label": 0, "custom": 0, "domain": 1, "other": 2}[x.origin], x.name.lower()))
    return SystemMap(topics=ordered, loose_dashboards=loose, loose_devices=loose_devices, topic_of=topic_of,
                     unlabeled=_unlabeled(s, items, topics, topic_of))


def _unlabeled(s: Any, items: list[Any], topics: dict[str, Topic], topic_of: dict[str, str]) -> list[dict[str, Any]]:
    """Automationen und Skripte ohne Label samt Vorschlag (nur Vermutung, der Nutzer entscheidet)."""
    existing = {name.lower(): name for name in s.labels}
    out: list[dict[str, Any]] = []
    for a in items:
        if a.item.labels or not a.item.entity_id:
            continue
        topic = topics.get(topic_of.get(a.path, ""))
        suggestion, existing_label, basis = "", False, ""
        if topic is not None and topic.origin == "label":
            suggestion, existing_label, basis = topic.name, True, "entities"
        elif topic is not None and topic.origin == "domain":
            suggestion = topic.name
            existing_label = suggestion.lower() in existing
            if existing_label:
                suggestion = existing[suggestion.lower()]
            basis = "device_kind"
        kind_url = "automation" if a.item.kind == "automation" else "script"
        out.append({
            "entity_id": a.item.entity_id, "path": a.path, "title": a.title, "kind": a.item.kind,
            "suggestion": suggestion, "label_exists": existing_label, "basis": basis,
            "ha_url": f"/config/{kind_url}/edit/{a.item.key}",
        })
    out.sort(key=lambda x: (x["kind"], x["title"].lower()))
    return out


# ------------------------------------------------------------------ Tagesablauf
@dataclass
class Slot:
    phase: str
    sort: int
    label: str


def _hour_phase(minutes: int) -> str:
    hour = minutes // 60
    if 5 <= hour < 11:
        return "morning"
    if 11 <= hour < 17:
        return "day"
    if 17 <= hour < 22:
        return "evening"
    return "night"


def _parse_clock(value: Any) -> int | None:
    m = re.match(r"^(\d{1,2}):(\d{2})(?::\d{2})?$", str(value).strip())
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def _offset_minutes(value: Any) -> int:
    m = re.match(r"^(-?)(\d{1,2}):(\d{2})", str(value or "").strip())
    if not m:
        return 0
    minutes = int(m.group(2)) * 60 + int(m.group(3))
    return -minutes if m.group(1) else minutes


def trigger_slots(trigger: Any, t: Any, name: Any) -> list[Slot]:
    if not isinstance(trigger, dict):
        return [Slot("reactive", 0, "")]
    kind = str(trigger.get("trigger", trigger.get("platform", "")))
    if kind == "time":
        out = []
        for at in as_list(trigger.get("at")):
            if isinstance(at, dict):
                at = at.get("entity_id", "")
            minutes = _parse_clock(at)
            if minutes is not None:
                out.append(Slot(_hour_phase(minutes), minutes, f"{minutes // 60:02d}:{minutes % 60:02d}"))
            else:
                out.append(Slot("variable", 0, t("ov_time_from_helper", name=name(str(at)) if at else "?")))
        return out or [Slot("variable", 0, "")]
    if kind == "sun":
        rising = str(trigger.get("event", "sunset")) == "sunrise"
        offset = _offset_minutes(trigger.get("offset"))
        base = t("ov_sunrise" if rising else "ov_sunset")
        label = base if not offset else t("ov_sun_before" if offset < 0 else "ov_sun_after", min=abs(offset), sun=base)
        center = (7 if rising else 19) * 60 + offset
        return [Slot("morning" if rising else "evening", center, label)]
    if kind == "time_pattern":
        return [Slot("recurring", 0, "")]
    if kind == "homeassistant":
        return [Slot("startup", 0, "")]
    if kind == "zone":
        return [Slot("presence", 0, "")]
    if kind in ("state", "numeric_state"):
        eids = as_list(trigger.get("entity_id"))
        if any(str(e).split(".", 1)[0] in ("person", "device_tracker") for e in eids):
            return [Slot("presence", 0, name(str(eids[0])))]
    return [Slot("reactive", 0, "")]


def condition_window(conditions: list[Any]) -> str | None:
    """Zeitfenster („nur abends“) aus Sonnen- und Zeit-Bedingungen, wenn eindeutig."""
    for cond in conditions:
        if not isinstance(cond, dict):
            continue
        kind = cond.get("condition")
        if kind == "sun":
            after, before = cond.get("after"), cond.get("before")
            if after == "sunset" and before == "sunrise":
                return "night"
            if after == "sunset":
                return "evening"
            if after == "sunrise" or before == "sunset":
                return "day"
            if before == "sunrise":
                return "night"
        if kind == "time":
            start, end = _parse_clock(cond.get("after")), _parse_clock(cond.get("before"))
            if start is not None:
                if end is not None and end < start and start >= 22 * 60:
                    return "night"
                return _hour_phase(start)
            if end is not None:
                return _hour_phase(max(end - 1, 0))
    return None


def build_day(items: list[Any], t: Any, name: Any) -> dict[str, list[tuple[int, str, Any]]]:
    """Phase -> [(Sortierwert, Zeitangabe, Automation)]; nur Automationen."""
    result: dict[str, list[tuple[int, str, Any]]] = {p: [] for p in PHASES}
    for a in items:
        if a.item.kind != "automation":
            continue
        cfg = a.item.config
        seen: set[tuple[str, str]] = set()
        for trig in get_triggers(cfg):
            for slot in trigger_slots(trig, t, name):
                phase, label = slot.phase, slot.label
                if phase == "reactive":
                    window = condition_window(get_conditions(cfg))
                    if window:
                        phase, label = window, ""
                        label, slot = t("ov_when_event"), Slot(phase, 24 * 60 + 1, "")
                if (phase, label) in seen:
                    continue
                seen.add((phase, label))
                result[phase].append((slot.sort, label, a))
    for rows in result.values():
        rows.sort(key=lambda r: (r[0], r[2].title.lower()))
    return result


# ------------------------------------------------------------------ Rendering
def _sentence(a: Any) -> str:
    text = a.summary or " ".join(a.purpose[:1])
    return text


def render_topics(smap: SystemMap, renderer: Any, t: Any, slugify: Any, md_escape: Any) -> list[str]:
    p = "overview/topics.md"
    link = renderer.link
    by_key = {topic.key: topic for topic in smap.topics}
    body = [t("ov_topics_intro"), "", f"> [!NOTE]", f"> {t('ov_topics_confidence_note')}", ""]
    body += [f"## {t('ov_toc')}", ""]
    for topic in smap.topics:
        marks = {"high": "●", "medium": "◐", "low": "○"}[topic.confidence]
        body.append(f"- {marks} {link(p, 'overview/topics.md#' + slugify(topic.name), topic.name)} – "
                    f"{t('ov_counts', a=sum(1 for i in topic.items if i.item.kind == 'automation'), s=sum(1 for i in topic.items if i.item.kind == 'script'), d=len(topic.dashboards))}")
    body += ["", f"_{t('ov_legend')}_", ""]
    for topic in smap.topics:
        body += [f"## {md_escape(topic.name)}", "", f"_{t('ov_assignment')}: {topic.why} ({t('ov_conf_' + topic.confidence)})_", ""]
        if topic.origin == "label":
            body += [link(p, f"projects/{slugify(topic.name)}.md", t("ov_project_page", name=topic.name)), ""]
        if topic.areas:
            body += [f"**{t('areas')}:** " + ", ".join(link(p, f"areas/{slugify(a)}.md", a) for a in topic.areas), ""]
        if topic.devices:
            more = f" (+{len(topic.devices) - 8})" if len(topic.devices) > 8 else ""
            shown = [md_escape(d) + (f" _({t('ov_by_name')})_" if d in topic.guessed_devices else "") for d in topic.devices[:8]]
            body += [f"**{t('devices')}:** " + ", ".join(shown) + more, ""]
        if topic.helpers:
            more = f" (+{len(topic.helpers) - 8})" if len(topic.helpers) > 8 else ""
            body += [f"**{t('ov_helpers')}:** " + ", ".join(md_escape(h) for h in topic.helpers[:8]) + more, ""]
        if topic.dashboards:
            body += [f"**{t('dashboards')}:** " + ", ".join(link(p, f"dashboards/{slugify(d.url_path)}.md", d.title) for d in topic.dashboards), ""]
        if topic.custom:
            body += [f"**{t('ov_custom_pages')}:** " + ", ".join(link(p, cp.path, cp.title) for cp in topic.custom), ""]
        if topic.items:
            body += [f"**{t('ov_what_happens')}**", ""]
            for a in topic.items[:12]:
                text = _sentence(a)
                guess = f" _({t('ov_guessed')})_" if a.path in topic.guessed else ""
                body.append(f"- {link(p, a.path, a.title)}{guess}" + (f" – {text}" if text else ""))
            if len(topic.items) > 12:
                body.append(f"- {t('ov_more', n=len(topic.items) - 12)}")
            body.append("")
        if topic.touches:
            parts = [f"{link(p, 'overview/topics.md#' + slugify(by_key[k].name), by_key[k].name)} ({', '.join(md_escape(v) for v in via[:3])})"
                     for k, via in topic.touches.items() if k in by_key]
            if parts:
                body += [f"**{t('ov_touches')}:** " + "; ".join(parts), ""]
    if smap.loose_dashboards:
        body += [f"## {t('ov_loose')}", "", t("ov_loose_text"), ""]
        body += [f"- {link(p, f'dashboards/{slugify(d.url_path)}.md', d.title)}" for d in smap.loose_dashboards] + [""]
    if smap.loose_devices:
        by_area: dict[str, list[str]] = defaultdict(list)
        for name, area in smap.loose_devices:
            by_area[area or t("no_area")].append(name)
        body += [f"## {t('ov_loose_devices')}", "", t("ov_loose_devices_text"), ""]
        for area in sorted(by_area, key=lambda x: (x == t("no_area"), x.lower())):
            body.append(f"- **{md_escape(area)}:** " + ", ".join(md_escape(n) for n in by_area[area]))
        body.append("")
    if smap.unlabeled:
        body += [f"## {t('ov_unlabeled')}", "", f"> [!NOTE]", f"> {t('ov_unlabeled_hint')}", ""]
        for u in smap.unlabeled:
            if u["suggestion"]:
                sug = t("ov_unl_suggest_exists" if u["label_exists"] else "ov_unl_suggest_new", label=md_escape(u["suggestion"]))
            else:
                sug = t("ov_unl_none")
            body.append(f"- {link(p, u['path'], u['title'])} – _{sug}_ ([{t('ov_unl_open_ha')}]({u['ha_url']}))")
        body += ["", f"[{t('ov_unl_labels_page')}](/config/labels/dashboard)", ""]
    body += [f"## {t('ov_how_sure')}", ""]
    body += [t("ov_how_sure_text"), ""]
    return body


def render_day(day: dict[str, list[tuple[int, str, Any]]], smap: SystemMap, renderer: Any, t: Any, md_escape: Any) -> list[str]:
    p = "overview/day.md"
    link = renderer.link
    topic_name = {topic.key: topic.name for topic in smap.topics}
    body = [t("ov_day_intro"), "", "> [!NOTE]", f"> {t('ov_day_note')}", ""]
    for phase in PHASES:
        rows = day[phase]
        if not rows:
            continue
        body += [f"## {t('ov_phase_' + phase)}", "", t("ov_phase_" + phase + "_text"), ""]
        if phase == "reactive":
            grouped: dict[str, list[Any]] = defaultdict(list)
            for _, _, a in rows:
                grouped[topic_name.get(smap.topic_of.get(a.path, ""), t("ov_topic_other"))].append(a)
            for name in sorted(grouped):
                shown = grouped[name][:8]
                body.append(f"- **{md_escape(name)}:** " + ", ".join(link(p, a.path, a.title) for a in shown)
                            + (f" (+{len(grouped[name]) - 8})" if len(grouped[name]) > 8 else ""))
            body.append("")
            continue
        for _, label, a in rows:
            off = f" _({t('ov_disabled')})_" if a.item.state == "off" else ""
            text = _sentence(a)
            head = f"**{label}** – " if label else ""
            body.append(f"- {head}{link(p, a.path, a.title)}{off}" + (f" – {text}" if text else ""))
        body.append("")
    return body


# ------------------------------------------------------------------ Das große Ganze
PATTERN_CATEGORY = {
    "presence_sim": "security", "open_alert": "security", "window_heating": "energy",
    "motion_light": "comfort", "motion_light_delay": "comfort", "cover_sun": "comfort", "schedule": "comfort",
    "remote": "comfort", "presence": "comfort", "battery": "monitoring", "threshold_alert": "monitoring",
}
TOPIC_CATEGORY = {"light": "comfort", "covers": "comfort", "audio": "comfort", "switches": "comfort", "heating": "energy",
                  "security": "security", "cleaning": "comfort", "notifications": "monitoring", "other": "other"}
CATEGORIES = ("comfort", "energy", "security", "monitoring", "other")
HELPER_DOMAIN_NAMES = ("input_boolean", "input_number", "input_select", "input_text", "input_datetime", "input_button", "counter", "timer", "schedule")


def categorize(smap: SystemMap) -> tuple[dict[str, list[Any]], list[Topic]]:
    """Automationen/Skripte in Alltags-Kategorien; Themen aus Labels bilden eigene „Themen und Hobbys“."""
    cats: dict[str, list[Any]] = {c: [] for c in CATEGORIES}
    projects = [topic for topic in smap.topics if topic.origin == "label"]
    for topic in smap.topics:
        if topic.origin == "label":
            continue
        for a in topic.items:
            patterns = [PATTERN_CATEGORY[p] for p in getattr(a, "patterns", []) if p in PATTERN_CATEGORY]
            cats[patterns[0] if patterns else TOPIC_CATEGORY.get(topic.key, "other")].append(a)
    return cats, projects


def big_picture_facts(snapshot: Any, items: list[Any], dashboards: list[Any], smap: SystemMap) -> dict[str, int]:
    s = snapshot
    helpers = [e for e in s.entities if e.split(".", 1)[0] in HELPER_DOMAIN_NAMES]
    areas = set(s.areas) | {i.area for i in s.entities.values() if i.area}
    autos = [a for a in items if a.item.kind == "automation"]
    return {
        "devices": len(s.devices), "areas": len(areas), "entities": len(s.entities),
        "automations": len(autos), "active": sum(1 for a in autos if a.item.state != "off"),
        "scripts": len(items) - len(autos), "dashboards": len(dashboards),
        "integrations": len(set(s.integrations) | {i.integration for i in s.entities.values() if i.integration}),
        "helpers": len(helpers), "topics": len(smap.topics),
    }


def render_big_picture(renderer: Any, snapshot: Any, items: list[Any], dashboards: list[Any], smap: SystemMap,
                       t: Any, slugify: Any, md_escape: Any) -> tuple[list[str], str]:
    """Markdown-Zeilen der Einstiegsseite und die Faktenliste für die optionale KI-Erklärung."""
    s = snapshot
    p = "overview/big-picture.md"
    link = renderer.link
    f = big_picture_facts(s, items, dashboards, smap)
    cats, projects = categorize(smap)
    facts = [t("ov_facts_numbers", **f)]

    body = [f"## {t('ov_vision_heading')}", "", t("ov_vision_placeholder"), ""]
    body += [f"## {t('ov_what_is')}", "", t("ov_what_is_text", **f), ""]
    body += ["{{AI}}"]  # Platzhalter für die optionale KI-Erklärung
    body += [f"## {t('ov_tip_title')}", "", t("ov_tip_text"), "",
             f"- [{t('ov_unl_labels_page')}](/config/labels/dashboard)",
             f"- [{t('ov_tip_areas')}](/config/areas/dashboard)",
             f"- {link(p, 'overview/topics.md', t('ov_tip_unlabeled'))}", ""]

    body += [f"## {t('ov_numbers')}", ""]
    for key in ("devices", "areas", "automations", "scripts", "dashboards", "integrations", "helpers"):
        extra = f" ({t('ov_active', n=f['active'])})" if key == "automations" and f["automations"] else ""
        body.append(f"- **{f[key]}** {t('ov_num_' + key)}{extra}")
    body.append("")

    body += [f"## {t('ov_does')}", "", t("ov_does_intro"), ""]
    any_cat = False
    for cat in CATEGORIES:
        rows = cats[cat]
        if not rows:
            continue
        any_cat = True
        examples = ", ".join(link(p, a.path, a.title) for a in rows[:3])
        body.append(f"- **{t('ov_cat_' + cat)}:** {t('ov_cat_' + cat + '_text')} ({t('ov_cat_count', n=len(rows))}: {examples}{' …' if len(rows) > 3 else ''})")
        facts.append(f"{t('ov_cat_' + cat)}: {len(rows)} ({', '.join(a.title for a in rows[:4])})")
    if projects:
        any_cat = True
        names = ", ".join(link(p, f"overview/topics.md#{slugify(tp.name)}", tp.name) for tp in projects)
        body.append(f"- **{t('ov_cat_projects')}:** {t('ov_cat_projects_text')} ({names})")
        facts.append(f"{t('ov_cat_projects')}: " + ", ".join(tp.name for tp in projects))
    if not any_cat:
        body.append(t("none"))
    body.append("")

    body += [f"## {t('ov_blocks')}", "", t("ov_blocks_intro", link=link(p, "overview/topics.md", t("ov_topics_title"))), ""]
    for topic in smap.topics:
        autos = sum(1 for a in topic.items if a.item.kind == "automation")
        scripts = len(topic.items) - autos
        parts = [t("ov_block_counts", a=autos, s=scripts)]
        if topic.areas:
            parts.append(t("ov_block_areas", areas=", ".join(topic.areas[:4]) + (" …" if len(topic.areas) > 4 else "")))
        if topic.dashboards:
            parts.append(t("ov_block_dash", dash=", ".join(link(p, f"dashboards/{slugify(d.url_path)}.md", d.title) for d in topic.dashboards[:2])))
        body.append(f"- **{link(p, 'overview/topics.md#' + slugify(topic.name), topic.name)}:** " + " · ".join(parts))
        facts.append(f"{topic.name} ({t('ov_conf_' + topic.confidence)}): " + "; ".join(a.title for a in topic.items[:5]))
    body.append("")

    body += [f"## {t('ov_operate')}", "", t("ov_operate_text"), ""]
    if dashboards:
        body += [f"- **{t('dashboards')}:** " + ", ".join(link(p, f"dashboards/{slugify(d.url_path)}.md", d.title) for d in dashboards[:8])]
    helper_names = sorted({i.name for e, i in s.entities.items() if e.split(".", 1)[0] in HELPER_DOMAIN_NAMES})
    if helper_names:
        body.append(f"- **{t('ov_helpers')}:** {t('ov_helpers_text', n=len(helper_names))} " + ", ".join(md_escape(h) for h in helper_names[:6]) + (" …" if len(helper_names) > 6 else ""))
    body.append("")

    integ = Counter(i.integration for i in s.entities.values() if i.integration)
    body += [f"## {t('ov_runs_on')}", "", t("ov_runs_on_text"), ""]
    for domain, count in integ.most_common(12):
        title = s.integrations[domain].title if domain in s.integrations else domain
        body.append(f"- {link(p, f'integrations/{slugify(domain)}.md', title)} ({count} {t('ov_entities')})")
    if len(integ) > 12:
        body.append(f"- {t('ov_more', n=len(integ) - 12)}")
    addons = sorted(
        {d.name for d in s.devices.values() if "hassio" in d.integrations and (d.model or "").lower() in ("home assistant add-on", "add-on")},
        key=str.casefold,
    )
    if addons:
        body += ["", f"## {t('ov_addons')}", "", t("ov_addons_text", n=len(addons)), ""]
        body += [f"- {md_escape(a)}" for a in addons]
        facts.append(t("ov_addons") + ": " + ", ".join(addons[:12]))
    else:
        body += ["", t("ov_addons_note"), ""]
    facts.append(t("ov_facts_integrations") + ": " + ", ".join(s.integrations[d].title if d in s.integrations else d for d, _ in integ.most_common(8)))
    return body, "\n".join(facts)
