"""Werkzeuge für MCP-Clients (über Home Assistants MCP-Server).

Der Nutzer wählt in der Integration „Model Context Protocol Server“ die API „Auto Wiki“
zusätzlich aus. Danach kann sein KI-Client Seiten suchen, lesen und Erklärungen speichern.
Es wird nichts nach außen gesendet: Der Client holt sich die Seiten selbst.
"""

from __future__ import annotations

from typing import Any, TYPE_CHECKING

import voluptuous as vol

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import llm
from homeassistant.util.json import JsonObjectType

from .ai import OVERVIEW_PROMPT, SYSTEM_PROMPT
from .const import DOMAIN

if TYPE_CHECKING:
    from . import WikiManager

API_ID = DOMAIN
MAX_PAGE_CHARS = 12000
MAX_SAVE_CHARS = 4000
DEFAULT_MCP_MODEL = "über MCP"


def _manager(hass: Any) -> WikiManager:
    managers = list(hass.data.get(DOMAIN, {}).values())
    managers = [m for m in managers if hasattr(m, "pages")]
    if not managers:
        raise HomeAssistantError("Auto Wiki is not set up")
    return managers[0]


def _ai_manager(hass: Any) -> WikiManager:
    """Wie _manager, aber mit klarer Meldung, wenn die KI-Erklärung nicht eingeschaltet ist."""
    manager = _manager(hass)
    if not manager.ai.usable:
        raise HomeAssistantError(
            "AI explanations are switched off. Enable them under Settings > Devices & services > Auto Wiki > Configure "
            "(\"Add AI explanations\", provider MCP). / KI-Erklärungen sind ausgeschaltet: Einstellungen > Geräte & Dienste > "
            "Auto Wiki > Konfigurieren > \"KI-Erklärungen ergänzen\" (Anbieter MCP) aktivieren."
        )
    return manager


class SearchTool(llm.Tool):
    name = "wiki_search"
    description = "Search the Home Assistant wiki (automations, scripts, dashboards, projects) by words. Returns paths and titles."
    parameters = vol.Schema({vol.Required("query"): str, vol.Optional("kind"): vol.In(["automation", "script", "dashboard", "project", "area", "integration"])})

    async def async_call(self, hass: Any, tool_input: llm.ToolInput, llm_context: llm.LLMContext) -> JsonObjectType:
        manager = _manager(hass)
        terms = [t for t in str(tool_input.tool_args["query"]).lower().split() if t]
        kind = tool_input.tool_args.get("kind")
        hits = []
        for page in manager.pages:
            if kind and page.kind != kind:
                continue
            haystack = f"{page.title} {page.text}".lower()
            if terms and all(t in haystack for t in terms):
                hits.append({"path": page.path, "title": page.title, "kind": page.kind})
        return {"results": hits[:20], "total": len(hits)}


class GetPageTool(llm.Tool):
    name = "wiki_get_page"
    description = "Read one wiki page (locally generated, secrets already removed) and its current AI explanation, if any."
    parameters = vol.Schema({vol.Required("path"): str})

    async def async_call(self, hass: Any, tool_input: llm.ToolInput, llm_context: llm.LLMContext) -> JsonObjectType:
        manager = _manager(hass)
        path = str(tool_input.tool_args["path"])
        page = next((p for p in manager.pages if p.path == path), None)
        if page is None:
            raise HomeAssistantError(f"Unknown wiki page: {path}")
        return {
            "path": page.path,
            "title": page.title,
            "kind": page.kind,
            "text": page.text[:MAX_PAGE_CHARS],
            "ai_explanation": manager.current_explanation(path),
            "needs_explanation": manager.needs_explanation(path),
        }


class PendingTool(llm.Tool):
    name = "wiki_pending_explanations"
    description = "List automations and scripts that have no current AI explanation yet (new or changed since the last one)."
    parameters = vol.Schema({vol.Optional("limit", default=10): vol.All(int, vol.Range(min=1, max=50))})

    async def async_call(self, hass: Any, tool_input: llm.ToolInput, llm_context: llm.LLMContext) -> JsonObjectType:
        manager = _ai_manager(hass)
        pending = manager.pending_explanations()
        limit = int(tool_input.tool_args.get("limit", 10))
        return {"pending": [{"path": p, "title": t} for p, t in pending[:limit]], "total": len(pending)}


class SaveExplanationTool(llm.Tool):
    name = "wiki_save_explanation"
    description = (
        "Save a short plain-language explanation for one automation or script page. "
        "It is shown on that page, clearly marked as AI-generated. Do not include secrets."
    )
    parameters = vol.Schema({
        vol.Required("path"): str,
        vol.Required("text"): vol.All(str, vol.Length(min=10, max=MAX_SAVE_CHARS)),
        vol.Optional("model"): vol.All(str, vol.Length(max=60)),
    })

    async def async_call(self, hass: Any, tool_input: llm.ToolInput, llm_context: llm.LLMContext) -> JsonObjectType:
        manager = _ai_manager(hass)
        args = tool_input.tool_args
        await manager.async_save_explanation(str(args["path"]), str(args["text"]), str(args.get("model") or DEFAULT_MCP_MODEL))
        return {"saved": True, "path": args["path"]}


class SaveNoteTool(llm.Tool):
    name = "wiki_save_note"
    description = (
        "Append a note to the Notes section (or the owner's 'Idea and vision' section) of a wiki page. "
        "It is added below existing text and marked as a note from Claude, never as an AI explanation. "
        "Existing notes are never overwritten. Do not include secrets."
    )
    parameters = vol.Schema({
        vol.Required("path"): str,
        vol.Required("text"): vol.All(str, vol.Length(min=3, max=MAX_SAVE_CHARS)),
        vol.Optional("section", default="notes"): vol.In(["notes", "vision"]),
    })

    async def async_call(self, hass: Any, tool_input: llm.ToolInput, llm_context: llm.LLMContext) -> JsonObjectType:
        manager = _manager(hass)
        args = tool_input.tool_args
        await manager.async_save_note(str(args["path"]), str(args["text"]), section=str(args.get("section", "notes")), mode="append", source="claude")
        return {"saved": True, "path": args["path"]}


class WikiLLMApi(llm.API):
    """Die LLM-API „Auto Wiki“."""

    async def async_get_api_instance(self, llm_context: llm.LLMContext) -> llm.APIInstance:
        language = "de" if (llm_context.language or "").startswith("de") else "en"
        prompt = (
            "Tools for the Auto Wiki of this Home Assistant installation. Workflow: call wiki_pending_explanations, "
            "read each page with wiki_get_page, write an explanation and store it with wiki_save_explanation. "
            f"Style guide for explanations: {SYSTEM_PROMPT[language]} "
            f"For the page overview/big-picture.md (kind overview) write instead: {OVERVIEW_PROMPT[language]}"
        )
        return llm.APIInstance(api=self, api_prompt=prompt, llm_context=llm_context,
                               tools=[SearchTool(), GetPageTool(), PendingTool(), SaveExplanationTool(), SaveNoteTool()])


# ---------------------------------------------------------------- Dienste (für ha-mcp & Co.)
SERVICE_TOOLS: dict[str, type[llm.Tool]] = {
    "search": SearchTool,
    "get_page": GetPageTool,
    "pending_explanations": PendingTool,
    "save_explanation": SaveExplanationTool,
    "save_note": SaveNoteTool,
}


def async_register_services(hass: Any) -> None:
    """Dieselben vier Funktionen als Dienste mit Antwort, für jeden MCP-Server, der HA-Dienste aufrufen kann."""
    from homeassistant.core import ServiceCall, SupportsResponse

    def make(tool_cls: type[llm.Tool]):
        tool = tool_cls()

        async def handler(call: ServiceCall) -> dict[str, Any]:
            data = tool.parameters(dict(call.data))
            return dict(await tool.async_call(hass, llm.ToolInput(tool_name=tool.name, tool_args=data), None))  # type: ignore[arg-type]

        return tool, handler

    for name, tool_cls in SERVICE_TOOLS.items():
        tool, handler = make(tool_cls)
        response = SupportsResponse.OPTIONAL if name in ("save_explanation", "save_note") else SupportsResponse.ONLY
        hass.services.async_register(DOMAIN, name, handler, schema=tool.parameters, supports_response=response)
