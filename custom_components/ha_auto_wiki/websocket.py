"""Websocket-Befehle für das Seitenleisten-Panel (ha_auto_wiki/*)."""

from __future__ import annotations

import re
import base64
from dataclasses import asdict
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import label_registry as lr

from homeassistant.util import dt as dt_util

from .const import (
    VERSION,
    WS_TYPE_DATA,
)
from .i18n import TEXTS, Translator

from .manager import WikiManager, find_manager


@websocket_api.websocket_command({
    vol.Required("type"): "ha_auto_wiki/save_note",
    vol.Required("path"): str,
    vol.Required("text"): vol.All(str, vol.Length(max=20000)),
    vol.Optional("section", default="notes"): vol.In(["notes", "vision"]),
})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_save_note(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Notiz aus dem Panel speichern (ersetzt den Abschnitt)."""
    manager = find_manager(hass)
    if manager is None:
        connection.send_error(msg["id"], "not_loaded", "Auto Wiki is not set up")
        return
    try:
        text = await manager.async_save_note(msg["path"], msg["text"], section=msg["section"], mode="replace", source="user")
    except HomeAssistantError as err:
        connection.send_error(msg["id"], "save_failed", str(err))
        return
    connection.send_result(msg["id"], {"text": text, "redacted": manager.last_redacted})


@websocket_api.websocket_command({
    vol.Required("type"): "ha_auto_wiki/set_label",
    vol.Required("entity_id"): vol.All(str, vol.Length(max=255)),
    vol.Required("label"): vol.All(str, vol.Length(min=1, max=255)),
    vol.Optional("create", default=False): bool,
})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_set_label(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Label aus dem Panel in Home Assistant setzen."""
    manager = find_manager(hass)
    if manager is None:
        connection.send_error(msg["id"], "not_loaded", "Auto Wiki is not set up")
        return
    try:
        result = await manager.async_set_label(msg["entity_id"], msg["label"], create=msg["create"])
    except HomeAssistantError as err:
        connection.send_error(msg["id"], "label_failed", str(err))
        return
    connection.send_result(msg["id"], result)


@websocket_api.websocket_command({
    vol.Required("type"): "ha_auto_wiki/setup",
    vol.Optional("skip", default=False): bool,
    vol.Optional("audience", default="family"): vol.In(["family", "survivors", "successor", "me"]),
    vol.Optional("who", default=""): vol.All(str, vol.Length(max=200)),
    vol.Optional("idea", default=""): vol.All(str, vol.Length(max=2000)),
    vol.Optional("helper", default=""): vol.All(str, vol.Length(max=300)),
    vol.Optional("emergency", default={}): vol.All({vol.All(str, vol.Length(max=200)): vol.All(str, vol.Length(max=2000))}, vol.Length(max=30)),
})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_setup(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Einrichtungsassistent aus dem Panel."""
    manager = find_manager(hass)
    if manager is None:
        connection.send_error(msg["id"], "not_loaded", "Auto Wiki is not set up")
        return
    try:
        await manager.async_setup_assistant(audience=msg["audience"], who=msg["who"], idea=msg["idea"], helper=msg["helper"], emergency=msg["emergency"], skip=msg["skip"])
    except HomeAssistantError as err:
        connection.send_error(msg["id"], "setup_failed", str(err))
        return
    connection.send_result(msg["id"], {})


@websocket_api.websocket_command({vol.Required("type"): "ha_auto_wiki/note_ok", vol.Required("path"): vol.All(str, vol.Length(max=300))})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_note_ok(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Notiz als weiterhin gültig bestätigen."""
    manager = find_manager(hass)
    if manager is None:
        connection.send_error(msg["id"], "not_loaded", "Auto Wiki is not set up")
        return
    try:
        await manager.async_note_ok(msg["path"])
    except HomeAssistantError as err:
        connection.send_error(msg["id"], "note_failed", str(err))
        return
    connection.send_result(msg["id"], {})


@websocket_api.websocket_command({vol.Required("type"): "ha_auto_wiki/export"})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_export(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Wiki als ZIP (Base64) für den Download im Panel."""
    manager = find_manager(hass)
    if manager is None:
        connection.send_error(msg["id"], "not_loaded", "Auto Wiki is not set up")
        return
    data = await manager.async_export(to_file=False)
    if len(data) > 3_000_000:
        connection.send_error(msg["id"], "too_large", "Export too large for the panel, use the ha_auto_wiki.export service")
        return
    connection.send_result(msg["id"], {"filename": f"ha-auto-wiki-{dt_util.now().strftime('%Y-%m-%d')}.zip", "data": base64.b64encode(data).decode("ascii")})


def _custom_ws(schema_extra: dict[Any, Any], name: str):
    def decorator(func: Any):
        func = websocket_api.async_response(func)
        func = websocket_api.require_admin(func)
        return websocket_api.websocket_command({vol.Required("type"): f"ha_auto_wiki/{name}", **schema_extra})(func)

    return decorator


_PAGE_FIELDS = {
    vol.Optional("category"): vol.All(str, vol.Length(max=60)),
    vol.Optional("labels"): vol.All([vol.All(str, vol.Length(max=40))], vol.Length(max=10)),
}


async def _run_page_op(hass: HomeAssistant, connection: Any, msg: dict[str, Any], op: Any) -> None:
    manager = find_manager(hass)
    if manager is None:
        connection.send_error(msg["id"], "not_loaded", "Auto Wiki is not set up")
        return
    try:
        result = await op(manager)
    except HomeAssistantError as err:
        connection.send_error(msg["id"], "save_failed", str(err))
        return
    connection.send_result(msg["id"], result)


@_custom_ws({vol.Required("title"): vol.All(str, vol.Length(min=1, max=120)), vol.Required("text"): vol.All(str, vol.Length(max=50000)), **_PAGE_FIELDS}, "page_create")
async def ws_page_create(hass: HomeAssistant, connection: Any, msg: dict[str, Any]) -> None:
    async def op(m: WikiManager) -> dict[str, Any]:
        path = await m.async_create_page(msg["title"], msg["text"], category=msg.get("category", ""), labels=msg.get("labels"))
        return {"path": path, "redacted": m.last_redacted}

    await _run_page_op(hass, connection, msg, op)


@_custom_ws({vol.Required("path"): str, vol.Optional("title"): vol.All(str, vol.Length(min=1, max=120)),
             vol.Optional("text"): vol.All(str, vol.Length(max=50000)), **_PAGE_FIELDS}, "page_update")
async def ws_page_update(hass: HomeAssistant, connection: Any, msg: dict[str, Any]) -> None:
    async def op(m: WikiManager) -> dict[str, Any]:
        await m.async_update_page(msg["path"], title=msg.get("title"), body=msg.get("text"), category=msg.get("category"), labels=msg.get("labels"))
        return {"path": msg["path"], "redacted": m.last_redacted}

    await _run_page_op(hass, connection, msg, op)


@_custom_ws({vol.Required("path"): str}, "page_delete")
async def ws_page_delete(hass: HomeAssistant, connection: Any, msg: dict[str, Any]) -> None:
    async def op(m: WikiManager) -> dict[str, Any]:
        await m.async_delete_page(msg["path"])
        return {"path": msg["path"]}

    await _run_page_op(hass, connection, msg, op)


_TECH_SECTION_RE = re.compile(r"(?ms)^## (?:Technische Details|Technical details)\s*$.*?(?=^## |\Z)")
_DETAILS_RE = re.compile(r"(?s)<details>.*?</details>")


def _public_page(page: dict[str, Any]) -> dict[str, Any]:
    """Für Nicht-Admins: ohne Technische Details, YAML und Roh-Konfiguration."""
    out = dict(page)
    out["text"] = _DETAILS_RE.sub("", _TECH_SECTION_RE.sub("", page["text"]))
    out["meta"] = {k: v for k, v in (page.get("meta") or {}).items() if k != "body"}
    out["link"] = None
    return out


# Abschnitte, die das Panel erkennen muss (einklappen, ausblenden, bearbeiten), mit ihrem Textschlüssel.
PANEL_SECTIONS = {
    "short": "in_short", "when": "when_section", "what": "what_section", "auto": "auto_text", "tech": "technical",
    "quirks": "quirks", "entities": "entities", "notes": "notes_heading", "vision": "ov_vision_heading",
}


def section_titles() -> dict[str, list[str]]:
    """Überschriften in allen Sprachen, damit das Panel keine eigenen Kopien braucht."""
    return {name: [TEXTS[lang][key] for lang in TEXTS] for name, key in PANEL_SECTIONS.items()}


@websocket_api.websocket_command({vol.Required("type"): WS_TYPE_DATA})
@callback
def ws_get_data(hass: HomeAssistant, connection: websocket_api.ActiveConnection, msg: dict[str, Any]) -> None:
    """Liefert alle Wiki-Seiten an das Seitenleisten-Panel."""
    manager = find_manager(hass)
    if manager is None:
        connection.send_result(msg["id"], {"pages": [], "generated_at": None, "language": "en"})
        return
    is_admin = bool(connection.user and connection.user.is_admin)
    if not is_admin and not manager.read_access:
        connection.send_error(msg["id"], "unauthorized", "Unauthorized")
        return
    t = Translator(manager.language)
    pages = [asdict(p) for p in manager.pages]
    if not is_admin:
        pages = [_public_page(p) for p in pages if not p["path"].startswith("technical/")]
    backup = manager.hist.get("backup") or {}
    connection.send_result(
        msg["id"],
        {
            "is_admin": is_admin,
            "backup": {"enabled": bool(manager.backup_dir), "ts": backup.get("ts", ""), "error": backup.get("error", "")} if is_admin else {},
            "pages": pages,
            "version": VERSION,
            "graph": manager.graph,
            "unlabeled": manager.unlabeled if is_admin else [],
            "setup": manager.hist.get("setup", "") if is_admin else "done",
            "setup_state": manager.setup_state() if is_admin else {},
            "labels": sorted(item.name for item in lr.async_get(hass).async_list_labels()),
            "sections": section_titles(),
            "placeholders": {
                "notes": [TEXTS[lang]["notes_placeholder"] for lang in TEXTS],
                "vision": [TEXTS[lang]["ov_vision_placeholder"] for lang in TEXTS],
            },
            "generated_at": manager.generated_at,
            "language": manager.language,
            "error": manager.last_error,
            "output_dir": str(manager.output_dir),
            "home_title": t("home_title"),
            "ai": {"enabled": manager.ai.usable, "pending": manager.ai_pending},
        },
    )


@callback
def async_register(hass: HomeAssistant) -> None:
    """Websocket-Befehle für das Panel registrieren."""
    for handler in (ws_get_data, ws_export, ws_note_ok, ws_setup, ws_save_note, ws_set_label, ws_page_create, ws_page_update, ws_page_delete):
        websocket_api.async_register_command(hass, handler)
