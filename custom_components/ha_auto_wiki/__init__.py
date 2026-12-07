"""ha_auto_wiki: erzeugt ein selbstaktualisierendes Wiki der HA-Installation."""

from __future__ import annotations

import asyncio
import logging
from dataclasses import asdict
from pathlib import Path
from typing import Any

import voluptuous as vol

from homeassistant.components import frontend, panel_custom, websocket_api
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
from homeassistant.core import CoreState, Event, HomeAssistant, ServiceCall, callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.debounce import Debouncer
from homeassistant.helpers.typing import ConfigType

from .collector import async_collect
from .const import (
    CONF_LANGUAGE,
    CONF_OUTPUT_DIR,
    CONF_PANEL,
    DEBOUNCE_SECONDS,
    DEFAULT_OUTPUT_DIR,
    DOMAIN,
    PANEL_COMPONENT,
    PANEL_ICON,
    PANEL_STATIC_URL,
    PANEL_URL_PATH,
    REBUILD_EVENTS,
    SERVICE_REBUILD_NOW,
    WS_TYPE_DATA,
)
from .i18n import TEXTS, Translator
from .renderer_markdown import MarkdownRenderer, Page
from .storage import Redactor, load_secret_values, write_pages

_LOGGER = logging.getLogger(__name__)

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
VERSION = "0.1.0"


def default_language(hass: HomeAssistant) -> str:
    return "de" if (hass.config.language or "").lower().startswith("de") else "en"


def resolve_output_dir(config_dir: str, value: str) -> Path:
    """Ausgabeordner muss innerhalb von /config liegen."""
    base = Path(config_dir).resolve()
    target = (base / (value or DEFAULT_OUTPUT_DIR)).resolve()
    if target == base or base not in target.parents:
        raise ValueError(f"output_dir must be a sub folder of {base}")
    return target


class WikiManager:
    """Hält den Zustand einer Instanz und baut das Wiki (entprellt) neu."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        opts = {**entry.data, **entry.options}
        self.language: str = opts.get(CONF_LANGUAGE) or default_language(hass)
        self.output_dir = resolve_output_dir(hass.config.config_dir, opts.get(CONF_OUTPUT_DIR, DEFAULT_OUTPUT_DIR))
        self.show_panel: bool = opts.get(CONF_PANEL, True)
        self.pages: list[Page] = []
        self.generated_at: str | None = None
        self.last_error: str | None = None
        self._lock = asyncio.Lock()
        self.debouncer = Debouncer(
            hass, _LOGGER, cooldown=DEBOUNCE_SECONDS, immediate=False, function=self.async_rebuild
        )

    @callback
    def schedule(self, _event: Event | None = None) -> None:
        self.hass.async_create_task(self.debouncer.async_call(), eager_start=True)

    async def async_rebuild(self) -> None:
        async with self._lock:
            try:
                await self._rebuild()
                self.last_error = None
            except Exception as err:
                self.last_error = str(err)
                _LOGGER.exception("Wiki konnte nicht erzeugt werden")

    async def _rebuild(self) -> None:
        hass = self.hass
        snapshot = await async_collect(hass, self.language)
        secrets = await hass.async_add_executor_job(load_secret_values, hass.config.config_dir)
        # Rendern ist reines Python auf Kopien der Daten: im Executor, damit
        # auch 400+ Automationen den Event-Loop nicht blockieren.
        pages = await hass.async_add_executor_job(_render_and_redact, snapshot, secrets)
        placeholders = tuple(TEXTS[lang]["notes_placeholder"] for lang in TEXTS)
        result = await hass.async_add_executor_job(
            write_pages, str(self.output_dir), {p.path: p.text for p in pages}, placeholders
        )
        for page in pages:
            page.text = result.pages.get(page.path, page.text)  # inkl. erhaltener Notizen
        self.pages = pages
        self.generated_at = snapshot.generated_at
        _LOGGER.info(
            "Wiki aktualisiert: %s Seiten (%s geschrieben, %s unverändert, %s entfernt, %s verwaist) in %s",
            len(pages), result.written, result.unchanged, result.removed, len(result.orphaned), self.output_dir,
        )


def _render_and_redact(snapshot: Any, secrets: set[str]) -> list[Page]:
    pages = MarkdownRenderer(snapshot).render()
    redactor = Redactor(secrets)
    for page in pages:
        page.text = redactor.redact(page.text)
    return pages


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    async def _rebuild_now(call: ServiceCall) -> None:
        for manager in hass.data.get(DOMAIN, {}).values():
            await manager.async_rebuild()

    hass.services.async_register(DOMAIN, SERVICE_REBUILD_NOW, _rebuild_now, schema=vol.Schema({}))
    websocket_api.async_register_command(hass, ws_get_data)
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
        await _async_register_panel(hass, manager.language)

    if hass.state is CoreState.running:
        manager.schedule()
    else:
        entry.async_on_unload(
            hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, manager.schedule)
        )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    manager: WikiManager | None = hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)
    if manager and manager.show_panel:
        frontend.async_remove_panel(hass, PANEL_URL_PATH, warn_if_unknown=False)
    return True


async def _async_update_listener(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def _async_register_panel(hass: HomeAssistant, language: str) -> None:
    flag = f"{DOMAIN}_static_registered"
    if not hass.data.get(flag):
        await hass.http.async_register_static_paths(
            [StaticPathConfig(PANEL_STATIC_URL, str(Path(__file__).parent / "frontend"), False)]
        )
        hass.data[flag] = True
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_URL_PATH,
        webcomponent_name=PANEL_COMPONENT,
        sidebar_title="Wiki",
        sidebar_icon=PANEL_ICON,
        module_url=f"{PANEL_STATIC_URL}/ha-auto-wiki-panel.js?v={VERSION}",
        require_admin=True,
        config={"language": language},
    )


@websocket_api.websocket_command({vol.Required("type"): WS_TYPE_DATA})
@websocket_api.require_admin
@callback
def ws_get_data(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Liefert alle Wiki-Seiten an das Seitenleisten-Panel."""
    managers = list(hass.data.get(DOMAIN, {}).values())
    if not managers:
        connection.send_result(msg["id"], {"pages": [], "generated_at": None, "language": "en"})
        return
    manager: WikiManager = managers[0]
    t = Translator(manager.language)
    connection.send_result(
        msg["id"],
        {
            "pages": [asdict(p) for p in manager.pages],
            "generated_at": manager.generated_at,
            "language": manager.language,
            "error": manager.last_error,
            "output_dir": str(manager.output_dir),
            "home_title": t("home_title"),
        },
    )
