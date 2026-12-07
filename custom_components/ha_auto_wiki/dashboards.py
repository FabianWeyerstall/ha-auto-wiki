"""Dashboard-Analyse (Lovelace) und Zuordnung von Automationen/Skripten."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from typing import Any

from .explain import as_list
from .i18n import Translator
from .quirks import HELPER_DOMAINS, collect_entities, looks_like_entity

# Entitäten, die fast überall vorkommen und daher kaum etwas über die
# Zugehörigkeit aussagen.
LOW_WEIGHT_DOMAINS = ("sun", "person", "zone", "device_tracker", "weather")
HIGH_WEIGHT_DOMAINS = (*HELPER_DOMAINS, "script")
LOW_WEIGHT = 0.2
HIGH_WEIGHT = 2.0
MATCH_THRESHOLD = 1.0

CONTAINER_KEYS = ("cards", "card", "elements", "sections", "badges")
ACTION_KEYS = (("tap_action", "card_tap"), ("hold_action", "card_hold"), ("double_tap_action", "card_double_tap"))


def entity_weight(entity_id: str) -> float:
    domain = entity_id.split(".", 1)[0]
    if domain in LOW_WEIGHT_DOMAINS:
        return LOW_WEIGHT
    if domain in HIGH_WEIGHT_DOMAINS:
        return HIGH_WEIGHT
    return 1.0


def card_entities(card: Any) -> set[str]:
    """Entitäten einer Karte inkl. Unterkarten, Aktionen und Templates."""
    found: set[str] = set()
    _collect(card, found)
    return found


def _collect(node: Any, found: set[str]) -> None:
    if isinstance(node, dict):
        for key in ("entity", "entity_id", "entities", "camera_image", "image_entity"):
            for item in as_list(node.get(key)):
                if looks_like_entity(item):
                    found.add(item)
                elif isinstance(item, dict) and looks_like_entity(item.get("entity")):
                    found.add(item["entity"])
        for key in ("perform_action", "service"):
            svc = node.get(key)
            if isinstance(svc, str) and svc.startswith("script.") and svc.split(".", 1)[1] not in ("turn_on", "turn_off", "toggle"):
                found.add(svc)
        for val in node.values():
            _collect(val, found)
    elif isinstance(node, list):
        for item in node:
            _collect(item, found)
    elif isinstance(node, str) and ("{{" in node or "{%" in node):
        found.update(collect_entities(node))


@dataclass
class CardInfo:
    depth: int
    type: str
    title: str | None
    entities: list[str]
    actions: list[str] = field(default_factory=list)
    script_ids: list[str] = field(default_factory=list)
    visibility: list[str] = field(default_factory=list)


@dataclass
class ViewInfo:
    title: str
    path: str | None
    cards: list[CardInfo]
    visibility: list[str] = field(default_factory=list)


@dataclass
class DashboardInfo:
    url_path: str
    title: str
    views: list[ViewInfo]
    entities: list[str]


class DashboardAnalyzer:
    def __init__(self, t: Translator, name_fn: Callable[[str], str]) -> None:
        self.t = t
        self.name = name_fn

    def analyze(self, url_path: str, title: str, config: dict[str, Any]) -> DashboardInfo:
        views: list[ViewInfo] = []
        all_entities: set[str] = set()
        for index, view in enumerate(as_list(config.get("views"))):
            if not isinstance(view, dict):
                continue
            view_title = view.get("title") or view.get("path") or f"#{index + 1}"
            cards: list[CardInfo] = []
            for card in as_list(view.get("badges")):
                if isinstance(card, dict):
                    self._walk(card, 0, cards)
            for card in as_list(view.get("cards")):
                self._walk(card, 0, cards)
            for section in as_list(view.get("sections")):
                if isinstance(section, dict):
                    for card in as_list(section.get("cards")):
                        self._walk(card, 0, cards)
            for card in cards:
                all_entities.update(card.entities)
            views.append(ViewInfo(
                title=str(view_title),
                path=view.get("path"),
                cards=cards,
                visibility=self.visibility(view.get("visible") if isinstance(view.get("visible"), list) else None),
            ))
        return DashboardInfo(url_path=url_path, title=title, views=views, entities=sorted(all_entities))

    def _walk(self, card: Any, depth: int, out: list[CardInfo]) -> None:
        if not isinstance(card, dict):
            return
        own = dict(card)
        children: list[Any] = []
        for key in CONTAINER_KEYS:
            val = own.pop(key, None)
            if isinstance(val, dict):
                children.append(val)
            elif isinstance(val, list):
                children.extend(v for v in val if isinstance(v, dict))
        ctype = str(card.get("type", "?"))
        visibility = self.visibility(card.get("visibility"))
        if ctype == "conditional":
            visibility = self.visibility(card.get("conditions"))
        actions = []
        script_ids = []
        for key, label in ACTION_KEYS:
            desc = self.action(card.get(key))
            if desc:
                actions.append(f"{self.t(label)}: {desc}")
            act = card.get(key)
            if isinstance(act, dict):
                svc = act.get("perform_action") or act.get("service")
                if isinstance(svc, str) and svc.startswith("script."):
                    script_ids.append(svc)
        out.append(CardInfo(
            depth=depth,
            type=ctype,
            title=card.get("title") or card.get("name") or card.get("primary") or card.get("heading"),
            entities=sorted(card_entities(own)),
            actions=actions,
            script_ids=script_ids,
            visibility=visibility,
        ))
        for child in children:
            self._walk(child, depth + 1, out)

    def action(self, action: Any) -> str | None:
        if not isinstance(action, dict):
            return None
        kind = action.get("action")
        t = self.t
        if kind == "toggle":
            return t("card_action_toggle")
        if kind == "more-info":
            return None  # Standardverhalten, nicht erwähnenswert
        if kind == "navigate":
            return t("card_action_navigate", path=action.get("navigation_path", "?"))
        if kind == "url":
            return t("card_action_url", url=action.get("url_path", "?"))
        if kind in ("call-service", "perform-action"):
            service = action.get("perform_action") or action.get("service") or "?"
            if isinstance(service, str) and service.startswith("script.") and service.split(".", 1)[1] not in ("turn_on", "turn_off", "toggle"):
                return t("card_action_script", script=f"**{self.name(service)}**")
            target = action.get("target") or action.get("data") or action.get("service_data") or {}
            ids = [e for e in as_list(target.get("entity_id")) if looks_like_entity(e)] if isinstance(target, dict) else []
            text = t("card_action_service", service=service)
            if ids:
                text += " → " + ", ".join(self.name(e) for e in ids)
            return text
        if kind == "none":
            return t("card_action_none")
        return kind if isinstance(kind, str) else None

    def visibility(self, rules: Any) -> list[str]:
        out: list[str] = []
        for rule in as_list(rules):
            if not isinstance(rule, dict):
                continue
            cond = rule.get("condition", "state" if "entity" in rule else "?")
            entity = rule.get("entity")
            name = f"**{self.name(entity)}**" if entity else "?"
            if cond == "state":
                if "state_not" in rule:
                    out.append(self.t("vis_state_not", entity=name, state=rule["state_not"]))
                else:
                    out.append(self.t("vis_state", entity=name, state=rule.get("state", "?")))
            elif cond == "numeric_state":
                rng = f"{rule.get('above', '…')}–{rule.get('below', '…')}"
                out.append(self.t("vis_numeric", entity=name, range=rng))
            elif cond == "screen":
                out.append(self.t("vis_screen", media=rule.get("media_query", "?")))
            elif cond == "user":
                out.append(self.t("vis_user"))
            elif cond in ("and", "or"):
                inner = self.visibility(rule.get("conditions"))
                out.append(f" {self.t(cond)} ".join(inner))
            else:
                out.append(self.t("vis_generic", condition=cond))
        return out


# ---------------------------------------------------------------- Zuordnung
@dataclass
class Match:
    key: str
    kind: str  # automation | script
    score: float
    shared: list[str]
    labels: list[str]


def dashboard_labels(
    dashboard: DashboardInfo,
    entity_labels: dict[str, list[str]],
    all_labels: Iterable[str],
) -> list[str]:
    """Labels, die zu einem Dashboard gehören.

    Ein Label zählt, wenn sein Name im Titel/der URL des Dashboards steht
    (z. B. Label „BBQ“ ↔ Dashboard „BBQ Grill“) oder wenn mindestens ein
    Drittel (und mind. zwei) der Dashboard-Entitäten dieses Label tragen.
    """
    result: list[str] = []
    haystack = f"{dashboard.title} {dashboard.url_path}".lower()
    for label in all_labels:
        if label and label.lower() in haystack:
            result.append(label)
    counts: dict[str, int] = {}
    for eid in dashboard.entities:
        for label in entity_labels.get(eid, []):
            counts[label] = counts.get(label, 0) + 1
    total = max(len(dashboard.entities), 1)
    for label, count in counts.items():
        if count >= 2 and count / total >= 1 / 3 and label not in result:
            result.append(label)
    return result


def match_items(
    dashboard: DashboardInfo,
    items: Iterable[tuple[str, str, set[str], list[str]]],
    dash_labels: list[str],
    threshold: float = MATCH_THRESHOLD,
) -> list[Match]:
    """Ordnet Automationen/Skripte einem Dashboard zu.

    ``items``: (kind, key, entities, labels). Ein gemeinsames Label ist eine
    explizite Projektzuordnung und zählt immer. Sonst entscheidet die
    gewichtete Entitäts-Schnittmenge (Helfer/Skripte zählen doppelt,
    sun.sun/person.* kaum).
    """
    dash_set = set(dashboard.entities)
    label_set = set(dash_labels)
    matches: list[Match] = []
    for kind, key, entities, labels in items:
        shared = sorted(dash_set & entities)
        if kind == "script" and f"script.{key}" in dash_set and f"script.{key}" not in shared:
            shared.append(f"script.{key}")
        shared_labels = sorted(label_set & set(labels))
        score = sum(entity_weight(e) for e in shared)
        if shared_labels:
            score += 10.0
        if score >= threshold:
            matches.append(Match(key=key, kind=kind, score=round(score, 2), shared=shared, labels=shared_labels))
    matches.sort(key=lambda m: (-m.score, m.key))
    return matches
