"""Liest den aktuellen Zustand aus Home Assistant in ein :class:`Snapshot`.

Läuft im Event-Loop, liest aber nur Registries und bereits geladene Daten
(keine Datei-IO). Automationen und Skripte kommen direkt aus den geladenen
Entitäten (``raw_config``), nicht aus der automations.yaml. So werden auch
Packages, ``!include``-Splits und UI-Automationen gleich behandelt.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import (
    area_registry as ar,
    device_registry as dr,
    entity_registry as er,
    label_registry as lr,
)
from homeassistant.loader import async_get_integrations
from homeassistant.util import dt as dt_util

from .model import Dashboard, DeviceInfo, EntityInfo, IntegrationInfo, ScriptLike, Snapshot

_LOGGER = logging.getLogger(__name__)


def _label_names(label_ids: Any, label_reg: lr.LabelRegistry) -> list[str]:
    names = []
    for label_id in label_ids or ():
        label = label_reg.async_get_label(label_id)
        if label:
            names.append(label.name)
    return sorted(names)


def _format_ts(value: Any) -> str | None:
    if isinstance(value, datetime):
        return dt_util.as_local(value).strftime("%Y-%m-%d %H:%M")
    if isinstance(value, str) and value:
        parsed = dt_util.parse_datetime(value)
        return dt_util.as_local(parsed).strftime("%Y-%m-%d %H:%M") if parsed else value
    return None


async def async_collect(hass: HomeAssistant, language: str) -> Snapshot:
    ent_reg = er.async_get(hass)
    dev_reg = dr.async_get(hass)
    area_reg = ar.async_get(hass)
    label_reg = lr.async_get(hass)

    snapshot = Snapshot(
        language=language,
        generated_at=dt_util.now().strftime("%Y-%m-%d %H:%M"),
        areas=sorted(a.name for a in area_reg.async_list_areas()),
        labels=sorted(lbl.name for lbl in label_reg.async_list_labels()),
        area_names={a.id: a.name for a in area_reg.async_list_areas()},
    )

    def area_name(area_id: str | None) -> str | None:
        if area_id and (area := area_reg.async_get_area(area_id)):
            return area.name
        return None

    # Geräte
    for device in dev_reg.devices.values():
        domains = []
        for entry_id in device.config_entries:
            if entry := hass.config_entries.async_get_entry(entry_id):
                domains.append(entry.domain)
        snapshot.devices[device.id] = DeviceInfo(
            device_id=device.id,
            name=device.name_by_user or device.name or device.id,
            area=area_name(device.area_id),
            manufacturer=device.manufacturer,
            model=device.model,
            integrations=sorted(set(domains)),
        )

    # Entitäten: Registry + Zustände (auch YAML-Entitäten ohne unique_id)
    for entry in ent_reg.entities.values():
        state = hass.states.get(entry.entity_id)
        device = snapshot.devices.get(entry.device_id) if entry.device_id else None
        snapshot.entities[entry.entity_id] = EntityInfo(
            entity_id=entry.entity_id,
            name=(state.name if state else None) or entry.name or entry.original_name or entry.entity_id,
            area=area_name(entry.area_id) or (device.area if device else None),
            device=device.name if device else None,
            integration=entry.platform,
            labels=_label_names(entry.labels, label_reg),
            registry_id=entry.id,
            device_id=entry.device_id,
        )
        snapshot.registry_ids[entry.id] = entry.entity_id
    for state in hass.states.async_all():
        if state.entity_id not in snapshot.entities:
            snapshot.entities[state.entity_id] = EntityInfo(
                entity_id=state.entity_id,
                name=state.name,
                integration=state.domain,
            )

    # Integrationen
    entries_by_domain: dict[str, list[str]] = {}
    for entry in hass.config_entries.async_entries():
        if entry.domain == "ha_auto_wiki":
            continue
        entries_by_domain.setdefault(entry.domain, []).append(entry.title)
    domains = set(entries_by_domain) | {e.integration for e in snapshot.entities.values() if e.integration}
    try:
        integrations = await async_get_integrations(hass, domains)
    except Exception:  # noqa: BLE001
        integrations = {}
    for domain in sorted(domains):
        integ = integrations.get(domain)
        title = getattr(integ, "name", None) if integ and not isinstance(integ, Exception) else None
        snapshot.integrations[domain] = IntegrationInfo(
            domain=domain,
            title=title or domain,
            entry_titles=sorted(entries_by_domain.get(domain, [])),
        )

    snapshot.automations = _collect_scriptlike(hass, "automation", ent_reg, label_reg, area_name)
    snapshot.scripts = _collect_scriptlike(hass, "script", ent_reg, label_reg, area_name)
    snapshot.dashboards = await _collect_dashboards(hass, language)
    return snapshot


def _component(hass: HomeAssistant, domain: str) -> Any:
    try:
        if domain == "automation":
            from homeassistant.components.automation import DATA_COMPONENT  # noqa: PLC0415
        else:
            from homeassistant.components.script import DATA_COMPONENT  # noqa: PLC0415
        return hass.data.get(DATA_COMPONENT)
    except ImportError:
        return hass.data.get(domain)


def _collect_scriptlike(hass, kind, ent_reg, label_reg, area_name) -> list[ScriptLike]:
    component = _component(hass, kind)
    if component is None:
        return []
    items: list[ScriptLike] = []
    without_config = 0
    for entity in component.entities:
        raw = getattr(entity, "raw_config", None)
        if not isinstance(raw, dict):
            without_config += 1
            continue
        try:
            items.append(_to_item(hass, kind, entity, raw, ent_reg, label_reg, area_name))
        except Exception:  # noqa: BLE001
            _LOGGER.warning("%s übersprungen", entity.entity_id)
    if without_config and not items:
        # raw_config ist keine offizielle Schnittstelle: Fehlt sie bei allen, hat sich vermutlich Home Assistant geändert.
        _LOGGER.warning(
            "Auto Wiki konnte keine der %s %s lesen (raw_config fehlt). Vermutlich hat ein Home-Assistant-Update "
            "die interne Schnittstelle geändert; bitte ein Issue melden.", without_config, kind,
        )
    items.sort(key=lambda i: (i.alias or i.key).lower())
    return items


def _to_item(hass, kind, entity, raw, ent_reg, label_reg, area_name) -> ScriptLike:
    entry = ent_reg.async_get(entity.entity_id)
    state = hass.states.get(entity.entity_id)
    key = getattr(entity, "unique_id", None) or raw.get("id") or ""
    if kind == "script" and not key:
        key = entity.entity_id.split(".", 1)[1]
    return ScriptLike(
        kind=kind,
        key=str(key),
        entity_id=entity.entity_id,
        config=dict(raw),
        state=state.state if state else None,
        last_triggered=_format_ts(state.attributes.get("last_triggered")) if state else None,
        labels=_label_names(entry.labels, label_reg) if entry else [],
        area=area_name(entry.area_id) if entry else None,
    )


async def _collect_dashboards(hass: HomeAssistant, language: str) -> list[Dashboard]:
    data = hass.data.get("lovelace")
    if data is None:
        return []
    dashboards = getattr(data, "dashboards", None)
    if dashboards is None and isinstance(data, dict):
        dashboards = data.get("dashboards")
    if dashboards is None:
        # hass.data["lovelace"] ist keine offizielle Schnittstelle (siehe _collect_scriptlike).
        _LOGGER.warning("Auto Wiki konnte die Dashboards nicht lesen. Vermutlich hat ein Home-Assistant-Update die interne Schnittstelle geändert.")
        return []
    result: list[Dashboard] = []
    for url_path, dash in dashboards.items():
        try:
            config = await dash.async_load(False)
        except Exception as err:  # noqa: BLE001  (z. B. auto-generiertes Dashboard)
            _LOGGER.debug("Dashboard %s übersprungen: %s", url_path, type(err).__name__)
            continue
        if not isinstance(config, dict) or not config.get("views"):
            continue
        meta = getattr(dash, "config", None) or {}
        default_title = "Übersicht" if language == "de" else "Overview"
        title = meta.get("title") or config.get("title") or (default_title if url_path is None else url_path)
        result.append(Dashboard(
            url_path=url_path or "lovelace",
            title=str(title),
            config=config,
            mode=getattr(dash, "mode", "storage"),
        ))
    return result
