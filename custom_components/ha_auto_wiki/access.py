"""Zugriffsschutz für Dienste: Wer über die Oberfläche/API einen Dienst aufruft, muss Administrator sein."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import Unauthorized


async def require_admin(hass: HomeAssistant, call: ServiceCall) -> None:
    """Aufrufe ohne Benutzer (Automationen, Skripte, Add-ons wie ha-mcp mit Systemrechten) sind erlaubt, Nicht-Admins nicht."""
    user_id = call.context.user_id
    if user_id is None:
        return
    user = await hass.auth.async_get_user(user_id)
    if user is None or not user.is_admin:
        raise Unauthorized(context=call.context, user_id=user_id)


def admin_only(hass: HomeAssistant, handler: Callable[[ServiceCall], Awaitable[Any]]) -> Callable[[ServiceCall], Awaitable[Any]]:
    async def wrapper(call: ServiceCall) -> Any:
        await require_admin(hass, call)
        return await handler(call)

    return wrapper
