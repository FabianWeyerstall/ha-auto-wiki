"""Eigenheiten-Scanner und Entitäts-Extraktion für Automationen/Skripte."""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Any

from .explain import as_list, get_actions, get_conditions, get_triggers
from .i18n import Translator

HELPER_DOMAINS = (
    "input_boolean",
    "input_number",
    "input_select",
    "input_datetime",
    "input_text",
    "input_button",
    "timer",
    "schedule",
    "counter",
)

ENTITY_RE = re.compile(r"^[a-z_][a-z0-9_]*\.[a-z0-9_]+$")
TEMPLATE_ENTITY_RE = re.compile(
    r"""(?:states|is_state|state_attr|is_state_attr|has_value|expand)\(\s*['"]([a-z_]+\.[a-z0-9_]+)['"]"""
    r"""|states\.([a-z_]+\.[a-z0-9_]+)"""
)
# Schlüssel, deren Werte Entitäten sind
ENTITY_KEYS = ("entity_id", "entity", "zone", "scene")
THRESHOLD_KEYS = ("above", "below", "at", "after", "before")
# Diese Domains sind keine Entitäts-Domains, auch wenn der String passt.
NOT_ENTITY_PREFIXES = ("trigger.", "states.", "this.", "repeat.", "wait.", "var.")


def looks_like_entity(value: Any) -> bool:
    return (
        isinstance(value, str)
        and bool(ENTITY_RE.match(value))
        and not value.startswith(NOT_ENTITY_PREFIXES)
    )


def collect_entities(node: Any, found: set[str] | None = None) -> set[str]:
    """Sammelt alle referenzierten Entitäten, inkl. Templates und Skript-Aufrufe."""
    if found is None:
        found = set()
    if isinstance(node, dict):
        for key, val in node.items():
            if key in ENTITY_KEYS or key in THRESHOLD_KEYS:
                for item in as_list(val):
                    if looks_like_entity(item):
                        found.add(item)
            elif key in ("action", "service") and isinstance(val, str) and val.startswith("script.") and val.split(".", 1)[1] not in ("turn_on", "turn_off", "toggle", "reload"):
                found.add(val)
            collect_entities(val, found)
    elif isinstance(node, list):
        for item in node:
            collect_entities(item, found)
    elif isinstance(node, str) and ("{{" in node or "{%" in node):
        for match in TEMPLATE_ENTITY_RE.finditer(node):
            eid = match.group(1) or match.group(2)
            if eid:
                found.add(eid)
    return found


def _scan(node: Any, stats: dict[str, int]) -> None:
    if isinstance(node, dict):
        if "choose" in node or "if" in node:
            stats["branch"] += 1
        if "delay" in node:
            stats["delay"] += 1
        if "wait_template" in node:
            stats["wait_template"] += 1
        if "wait_for_trigger" in node:
            stats["wait_trigger"] += 1
        if "repeat" in node:
            stats["repeat"] += 1
        if "parallel" in node:
            stats["parallel"] += 1
        if "variables" in node:
            stats["variables"] += 1
        if node.get("continue_on_error") is True:
            stats["continue_on_error"] += 1
        if node.get("enabled") is False:
            stats["disabled"] += 1
        if "for" in node and isinstance(node.get("for"), (str, int, float, dict)):
            stats["for"] += 1
        for val in node.values():
            _scan(val, stats)
    elif isinstance(node, list):
        for item in node:
            _scan(item, stats)
    elif isinstance(node, str) and ("{{" in node or "{%" in node):
        stats["inline_template"] += 1


def scan_quirks(
    config: dict[str, Any],
    t: Translator,
    name_fn: Callable[[str], str],
    *,
    is_script: bool = False,
    state: str | None = None,
) -> list[str]:
    """Liefert die Eigenheiten als Liste von Klartext-Sätzen."""
    quirks: list[str] = []
    mode = config.get("mode", "single")
    max_runs = config.get("max")
    max_text = t("mode_max", max=max_runs) if max_runs else ""
    if mode in ("single", "restart"):
        quirks.append(t(f"mode_{mode}"))
    elif mode in ("queued", "parallel"):
        quirks.append(t(f"mode_{mode}", max=max_text))
    else:
        quirks.append(t("mode_other", mode=mode))

    if not is_script and state == "off":
        quirks.append(t("quirk_disabled"))

    trigger_ids = [str(tr["id"]) for tr in get_triggers(config) if isinstance(tr, dict) and tr.get("id") not in (None, "")]
    if trigger_ids:
        quirks.append(t("quirk_trigger_ids", ids=", ".join(trigger_ids)))

    stats = dict.fromkeys(
        ("branch", "delay", "wait_template", "wait_trigger", "repeat", "parallel", "variables",
         "continue_on_error", "disabled", "for", "template", "inline_template"),
        0,
    )
    _scan(get_triggers(config), stats)
    _scan(get_conditions(config), stats)
    _scan(get_actions(config), stats)
    if "variables" in config:
        stats["variables"] += 1

    if stats["branch"]:
        quirks.append(t("quirk_branching", count=stats["branch"]))
    waits = [t(k) for k, n in (("wait_delay", stats["delay"]), ("wait_template", stats["wait_template"]), ("wait_trigger", stats["wait_trigger"])) if n]
    if waits:
        quirks.append(t("quirk_waiting", what=", ".join(waits)))
    if stats["for"]:
        quirks.append(t("quirk_for"))
    templates = stats["template"] + stats["inline_template"]
    if templates:
        quirks.append(t("quirk_template", count=templates))
    if stats["repeat"]:
        quirks.append(t("quirk_repeat"))
    if stats["parallel"]:
        quirks.append(t("quirk_parallel"))
    if stats["variables"]:
        quirks.append(t("quirk_variables"))
    if stats["continue_on_error"]:
        quirks.append(t("quirk_continue_on_error"))
    if stats["disabled"]:
        quirks.append(t("quirk_disabled_steps", count=stats["disabled"]))

    entities = sorted(collect_entities(config))
    helpers = [e for e in entities if e.split(".", 1)[0] in HELPER_DOMAINS]
    if helpers:
        quirks.append(t("quirk_helpers", names=", ".join(f"{name_fn(h)} (`{h}`)" for h in helpers)))
    scripts = [e for e in entities if e.startswith("script.")]
    if scripts:
        quirks.append(t("quirk_scripts", names=", ".join(f"{name_fn(s)} (`{s}`)" for s in scripts)))
    return quirks


HEX_ID_RE = re.compile(r"^[0-9a-f]{32}$")


def collect_refs(node: Any, registry_ids: set[str] | None = None, device_ids: set[str] | None = None) -> tuple[set[str], set[str]]:
    """Registry-IDs (Geräte-Aktionen) und Geräte-IDs, die in einer Konfiguration vorkommen."""
    registry_ids = set() if registry_ids is None else registry_ids
    device_ids = set() if device_ids is None else device_ids
    if isinstance(node, dict):
        for key, val in node.items():
            if key == "entity_id":
                registry_ids.update(v for v in as_list(val) if isinstance(v, str) and HEX_ID_RE.match(v))
            elif key == "device_id":
                device_ids.update(v for v in as_list(val) if isinstance(v, str))
            collect_refs(val, registry_ids, device_ids)
    elif isinstance(node, list):
        for item in node:
            collect_refs(item, registry_ids, device_ids)
    return registry_ids, device_ids
