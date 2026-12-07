"""Config Flow für ha_auto_wiki."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    BooleanSelector,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
)

from .const import (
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
        }
    )


def _validate(user_input: dict[str, Any]) -> dict[str, str]:
    value = str(user_input.get(CONF_OUTPUT_DIR, "")).strip().strip("/")
    if not value or value.startswith(("/", "~")) or ".." in value.split("/"):
        return {CONF_OUTPUT_DIR: "invalid_output_dir"}
    user_input[CONF_OUTPUT_DIR] = value
    return {}


class AutoWikiConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _validate(user_input)
            if not errors:
                return self.async_create_entry(title="Auto Wiki", data=user_input)
        lang = "de" if (self.hass.config.language or "").startswith("de") else "en"
        defaults = {CONF_LANGUAGE: lang, CONF_OUTPUT_DIR: DEFAULT_OUTPUT_DIR, CONF_PANEL: True}
        if user_input:
            defaults.update(user_input)
        return self.async_show_form(step_id="user", data_schema=_schema(defaults), errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return AutoWikiOptionsFlow()


class AutoWikiOptionsFlow(OptionsFlow):
    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            errors = _validate(user_input)
            if not errors:
                return self.async_create_entry(data=user_input)
        defaults = {
            CONF_LANGUAGE: "de",
            CONF_OUTPUT_DIR: DEFAULT_OUTPUT_DIR,
            CONF_PANEL: True,
            **self.config_entry.data,
            **self.config_entry.options,
        }
        return self.async_show_form(step_id="init", data_schema=_schema(defaults), errors=errors)
