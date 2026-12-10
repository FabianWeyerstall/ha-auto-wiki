"""Dienste von Auto Wiki (ha_auto_wiki.*)."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import config_validation as cv


from .mcp_tools import async_register_services
from .const import (
    DOMAIN,
    SERVICE_REBUILD_NOW,
)
from .access import admin_only

from .manager import get_manager


@callback
def async_register(hass: HomeAssistant) -> None:
    """Dienste von Auto Wiki registrieren (alle nur für Admins oder Systemaufrufe)."""
    async def _rebuild_now(call: ServiceCall) -> None:
        await get_manager(hass).async_rebuild()

    hass.services.async_register(DOMAIN, SERVICE_REBUILD_NOW, admin_only(hass, _rebuild_now), schema=vol.Schema({}))

    async def _set_label(call: ServiceCall) -> dict[str, str]:
        manager = get_manager(hass)
        ids = call.data["entity_id"]
        if isinstance(ids, str):
            return await manager.async_set_label(ids, call.data["label"], create=call.data["create"])
        done: list[str] = []
        failed: dict[str, str] = {}
        for entity_id in ids:
            try:
                await manager.async_set_label(entity_id, call.data["label"], create=True if done else call.data["create"])
                done.append(entity_id)
            except HomeAssistantError as err:
                failed[entity_id] = str(err)
        return {"labelled": done, "failed": failed}  # type: ignore[dict-item]

    hass.services.async_register(
        DOMAIN, "set_label", admin_only(hass, _set_label),
        schema=vol.Schema({
            vol.Required("entity_id"): vol.Any(cv.entity_id, vol.All([cv.entity_id], vol.Length(min=1, max=200))),
            vol.Required("label"): vol.All(cv.string, vol.Length(min=1, max=255)),
            vol.Optional("create", default=False): cv.boolean,
        }),
        supports_response=SupportsResponse.OPTIONAL,
    )
    async def _export(call: ServiceCall) -> dict[str, str]:
        manager = get_manager(hass)
        return {"path": await manager.async_export(to_file=True)}

    async def _orphans(call: ServiceCall) -> dict[str, Any]:
        found = await get_manager(hass).async_orphans()
        return {"orphans": found, "total": len(found)}

    async def _delete_orphans(call: ServiceCall) -> dict[str, Any]:
        deleted = await get_manager(hass).async_delete_orphans(call.data.get("paths"))
        return {"deleted": deleted, "total": len(deleted)}

    hass.services.async_register(DOMAIN, "orphans", admin_only(hass, _orphans), schema=vol.Schema({}), supports_response=SupportsResponse.ONLY)
    hass.services.async_register(
        DOMAIN, "delete_orphans", admin_only(hass, _delete_orphans),
        schema=vol.Schema({vol.Optional("paths"): vol.All([str], vol.Length(max=500))}), supports_response=SupportsResponse.OPTIONAL,
    )

    async def _backup_now(call: ServiceCall) -> dict[str, str]:
        manager = get_manager(hass)
        return {"path": str(await manager.async_backup(force=True))}

    hass.services.async_register(DOMAIN, "backup_now", admin_only(hass, _backup_now), schema=vol.Schema({}), supports_response=SupportsResponse.OPTIONAL)
    hass.services.async_register(DOMAIN, "export", admin_only(hass, _export), schema=vol.Schema({}), supports_response=SupportsResponse.OPTIONAL)
    async_register_services(hass)
