"""Config Flow für ha_auto_wiki."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    BooleanSelector,
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .ai import DEFAULT_MAX_PER_RUN, PROVIDER_AI_TASK, PROVIDER_ANTHROPIC, PROVIDER_MCP, PROVIDER_OPENAI, PROVIDERS
from .const import (
    CONF_AI_API_KEY,
    CONF_AI_BASE_URL,
    CONF_AI_ENABLED,
    CONF_AI_MAX,
    CONF_AI_MODEL,
    CONF_AI_PROVIDER,
    CONF_AI_TASK_ENTITY,
    CONF_BACKUP_DIR,
    CONF_ORPHAN_CLEANUP,
    CONF_READ_ACCESS,
    CONF_READ_SECRETS,
    CONF_LANGUAGE,
    CONF_OUTPUT_DIR,
    CONF_PANEL,
    DEFAULT_OUTPUT_DIR,
    DOMAIN,
    SUPPORTED_LANGUAGES,
)


def _schema(defaults: dict[str, Any]) -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(CONF_LANGUAGE, default=defaults[CONF_LANGUAGE]): SelectSelector(
                SelectSelectorConfig(
                    options=list(SUPPORTED_LANGUAGES),
                    mode=SelectSelectorMode.DROPDOWN,
                    translation_key="language",
                )
            ),
            vol.Required(CONF_OUTPUT_DIR, default=defaults[CONF_OUTPUT_DIR]): TextSelector(),
            vol.Required(CONF_PANEL, default=defaults[CONF_PANEL]): BooleanSelector(),
            vol.Required(CONF_READ_ACCESS, default=defaults.get(CONF_READ_ACCESS, False)): BooleanSelector(),
            vol.Required(CONF_READ_SECRETS, default=defaults.get(CONF_READ_SECRETS, True)): BooleanSelector(),
            vol.Optional(CONF_BACKUP_DIR, description={"suggested_value": defaults.get(CONF_BACKUP_DIR, "")}): TextSelector(),
            vol.Required(CONF_ORPHAN_CLEANUP, default=defaults.get(CONF_ORPHAN_CLEANUP, False)): BooleanSelector(),
            vol.Required(CONF_AI_ENABLED, default=defaults.get(CONF_AI_ENABLED, False)): BooleanSelector(),
        }
    )


def _ai_schema(defaults: dict[str, Any]) -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(CONF_AI_PROVIDER, default=defaults.get(CONF_AI_PROVIDER, PROVIDER_MCP)): SelectSelector(
                SelectSelectorConfig(options=list(PROVIDERS), mode=SelectSelectorMode.DROPDOWN, translation_key="ai_provider")
            ),
            vol.Optional(CONF_AI_TASK_ENTITY, description={"suggested_value": defaults.get(CONF_AI_TASK_ENTITY) or None}): EntitySelector(
                EntitySelectorConfig(domain="ai_task")
            ),
            vol.Optional(CONF_AI_API_KEY, default=defaults.get(CONF_AI_API_KEY, "")): TextSelector(
                TextSelectorConfig(type=TextSelectorType.PASSWORD)
            ),
            vol.Optional(CONF_AI_MODEL, default=defaults.get(CONF_AI_MODEL, "")): TextSelector(),
            vol.Optional(CONF_AI_BASE_URL, default=defaults.get(CONF_AI_BASE_URL, "")): TextSelector(),
            vol.Required(CONF_AI_MAX, default=defaults.get(CONF_AI_MAX, DEFAULT_MAX_PER_RUN)): NumberSelector(
                NumberSelectorConfig(min=1, max=500, step=1, mode="box")
            ),
        }
    )


def _validate(user_input: dict[str, Any]) -> dict[str, str]:
    value = str(user_input.get(CONF_OUTPUT_DIR, "")).strip().strip("/")
    if not value or value.startswith(("/", "~")) or ".." in value.split("/"):
        return {CONF_OUTPUT_DIR: "invalid_output_dir"}
    user_input[CONF_OUTPUT_DIR] = value
    backup = str(user_input.get(CONF_BACKUP_DIR) or "").strip()
    if backup and (not backup.startswith("/") or ".." in backup.split("/") or backup.startswith(("/config/www", "/config/.storage"))):
        return {CONF_BACKUP_DIR: "invalid_backup_dir"}
    user_input[CONF_BACKUP_DIR] = backup
    return {}


def _validate_ai(user_input: dict[str, Any]) -> dict[str, str]:
    provider = user_input.get(CONF_AI_PROVIDER)
    key = str(user_input.get(CONF_AI_API_KEY) or "").strip()
    url = str(user_input.get(CONF_AI_BASE_URL) or "").strip()
    user_input[CONF_AI_API_KEY] = key
    user_input[CONF_AI_BASE_URL] = url
    user_input[CONF_AI_MAX] = int(user_input.get(CONF_AI_MAX) or DEFAULT_MAX_PER_RUN)
    if provider == PROVIDER_ANTHROPIC and not key:
        return {CONF_AI_API_KEY: "ai_key_required"}
    if provider == PROVIDER_OPENAI and not url.startswith(("http://", "https://")):
        return {CONF_AI_BASE_URL: "ai_url_invalid"}
    if url and not url.startswith(("http://", "https://")):
        return {CONF_AI_BASE_URL: "ai_url_invalid"}
    return {}


class _AiStepMixin:
    """Gemeinsamer zweiter Schritt „KI“ für Einrichtung und Optionen."""

    _base: dict[str, Any]

    async def _async_finish(self, data: dict[str, Any]) -> ConfigFlowResult:  # pragma: no cover - überschrieben
        raise NotImplementedError

    async def async_step_ai(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _validate_ai(user_input)
            if not errors:
                return await self._async_finish({**self._base, **user_input})
        defaults = {**self._base, **(user_input or {})}
        return self.async_show_form(step_id="ai", data_schema=_ai_schema(defaults), errors=errors)  # type: ignore[attr-defined]


class AutoWikiConfigFlow(_AiStepMixin, ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def _async_finish(self, data: dict[str, Any]) -> ConfigFlowResult:
        return self.async_create_entry(title="Auto Wiki", data=data)

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _validate(user_input)
            if not errors:
                self._base = dict(user_input)
                if user_input.get(CONF_AI_ENABLED):
                    return await self.async_step_ai()
                return await self._async_finish(self._base)
        lang = "de" if (self.hass.config.language or "").startswith("de") else "en"
        defaults = {CONF_LANGUAGE: lang, CONF_OUTPUT_DIR: DEFAULT_OUTPUT_DIR, CONF_PANEL: True, CONF_AI_ENABLED: False}
        if user_input:
            defaults.update(user_input)
        return self.async_show_form(step_id="user", data_schema=_schema(defaults), errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return AutoWikiOptionsFlow()


class AutoWikiOptionsFlow(_AiStepMixin, OptionsFlow):
    async def _async_finish(self, data: dict[str, Any]) -> ConfigFlowResult:
        return self.async_create_entry(data=data)

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        current = {
            CONF_LANGUAGE: "de",
            CONF_OUTPUT_DIR: DEFAULT_OUTPUT_DIR,
            CONF_PANEL: True,
            CONF_AI_ENABLED: False,
            **self.config_entry.data,
            **self.config_entry.options,
        }
        if user_input is not None:
            errors = _validate(user_input)
            if not errors:
                self._base = {**current, **user_input}
                if user_input.get(CONF_AI_ENABLED):
                    return await self.async_step_ai()
                return await self._async_finish(self._base)
        return self.async_show_form(step_id="init", data_schema=_schema(current), errors=errors)
