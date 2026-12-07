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
    guessed: set[str] = field(default_factory=set)  # Seitenpfade, die nur vermutet hier einsortiert sind


@dataclass
class SystemMap:
    topics: list[Topic] = field(default_factory=list)
    loose_dashboards: list[Any] = field(default_factory=list)
    topic_of: dict[str, str] = field(default_factory=dict)  # Seitenpfad der Automation/des Skripts -> Themen-Key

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
            for helper in topic.helpers:
                edges.append({"source": tid, "target": node(f"helper:{helper}", "helper", helper), "rel": "uses"})
            for other, via in topic.touches.items():
                if topic.key < other:
                    edges.append({"source": tid, "target": f"topic:{other}", "rel": "shares", "via": ", ".join(via[:3])})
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
                     dash_matches: dict[str, list[Any]], services_of: Any, t: Any) -> SystemMap:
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
    ordered = sorted(topics.values(), key=lambda x: ({"label": 0, "domain": 1, "other": 2}[x.origin], x.name.lower()))
    return SystemMap(topics=ordered, loose_dashboards=loose, topic_of=topic_of)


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
            body += [f"**{t('devices')}:** " + ", ".join(md_escape(d) for d in topic.devices[:8]) + more, ""]
        if topic.helpers:
            more = f" (+{len(topic.helpers) - 8})" if len(topic.helpers) > 8 else ""
            body += [f"**{t('ov_helpers')}:** " + ", ".join(md_escape(h) for h in topic.helpers[:8]) + more, ""]
        if topic.dashboards:
            body += [f"**{t('dashboards')}:** " + ", ".join(link(p, f"dashboards/{slugify(d.url_path)}.md", d.title) for d in topic.dashboards), ""]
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
