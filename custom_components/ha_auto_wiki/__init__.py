"""ha_auto_wiki: erzeugt ein selbstaktualisierendes Wiki der HA-Installation."""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
from homeassistant.core import CoreState, HomeAssistant
from homeassistant.helpers import config_validation as cv, llm
from homeassistant.helpers.typing import ConfigType

from .ai import PROVIDER_MCP, REMOVED_PROVIDERS
from .const import DOMAIN, PANEL_COMPONENT, PANEL_ICON, PANEL_STATIC_URL, PANEL_URL_PATH, REBUILD_EVENTS, VERSION
from .mcp_tools import API_ID, WikiLLMApi
from . import services, websocket
from .manager import WikiManager

_LOGGER = logging.getLogger(__name__)

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    services.async_register(hass)
    websocket.async_register(hass)
    return True


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Version 1 -> 2: direkte KI-Anbieter entfernt. API-Schlüssel und Adressen werden aus der Konfiguration gelöscht."""
    if entry.version > 2:
        return False
    if entry.version == 1:
        def clean(values: dict) -> dict:
            out = {k: v for k, v in values.items() if k not in ("ai_api_key", "ai_model", "ai_base_url")}
            if out.get("ai_provider") in REMOVED_PROVIDERS:
                out["ai_provider"] = PROVIDER_MCP
                _LOGGER.warning(
                    "Auto Wiki: Der KI-Anbieter %s wird nicht mehr unterstützt und wurde auf MCP umgestellt. "
                    "Alternativ unter Konfigurieren „Home-Assistant-KI (AI Task)“ wählen.", values["ai_provider"],
                )
            return out

        hass.config_entries.async_update_entry(entry, data=clean(dict(entry.data)), options=clean(dict(entry.options)), version=2)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    try:
        manager = WikiManager(hass, entry)
    except ValueError as err:
        _LOGGER.error("Ungültiger Ausgabeordner: %s", err)
        return False
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = manager

    for event_type in REBUILD_EVENTS:
        entry.async_on_unload(hass.bus.async_listen(event_type, manager.schedule))
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))
    entry.async_on_unload(manager.debouncer.async_shutdown)

    if manager.show_panel:
        await _async_register_panel(hass, manager.language, require_admin=not manager.read_access)
    if manager.ai.enabled and manager.ai.provider == PROVIDER_MCP:
        entry.async_on_unload(llm.async_register_api(hass, WikiLLMApi(hass=hass, id=API_ID, name="Auto Wiki")))

    if hass.state is CoreState.running:
        manager.schedule()
    else:
        entry.async_on_unload(
            hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, manager.schedule)
        )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    manager: WikiManager | None = hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)
    if manager and manager._ai_task and not manager._ai_task.done():
        manager._ai_task.cancel()
    if manager and manager.show_panel:
        frontend.async_remove_panel(hass, PANEL_URL_PATH, warn_if_unknown=False)
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def _async_register_panel(hass: HomeAssistant, language: str, *, require_admin: bool = True) -> None:
    flag = f"{DOMAIN}_static_registered"
    if not hass.data.get(flag):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(PANEL_STATIC_URL, str(Path(__file__).parent / "frontend"), False)]
        )
        hass.data[flag] = True
    js = Path(__file__).parent / "frontend" / "ha-auto-wiki-panel.js"
    # Inhalts-Hash statt fester Version: nach einem Update lädt der Browser das neue Panel-Skript ohne Cache-Leeren
    digest = await hass.async_add_executor_job(lambda: hashlib.sha1(js.read_bytes()).hexdigest()[:10])
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_URL_PATH,
        webcomponent_name=PANEL_COMPONENT,
        sidebar_title="Wiki",
        sidebar_icon=PANEL_ICON,
        module_url=f"{PANEL_STATIC_URL}/ha-auto-wiki-panel.js?v={VERSION}-{digest}",
        require_admin=require_admin,
        config={"language": language},
    )
