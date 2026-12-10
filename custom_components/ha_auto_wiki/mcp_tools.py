"""Werkzeuge für MCP-Clients (über Home Assistants MCP-Server).

Der Nutzer wählt in der Integration „Model Context Protocol Server“ die API „Auto Wiki“
zusätzlich aus. Danach kann sein KI-Client Seiten suchen, lesen und Erklärungen speichern.
Es wird nichts nach außen gesendet: Der Client holt sich die Seiten selbst.
"""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import llm
from homeassistant.util.json import JsonObjectType

from .access import admin_only
from .ai import OVERVIEW_PROMPT
from .const import DOMAIN
from .manager import WikiManager, get_manager


API_ID = DOMAIN
MAX_PAGE_CHARS = 12000
MAX_SAVE_CHARS = 4000
DEFAULT_MCP_MODEL = "über MCP"


def _manager(hass: Any) -> WikiManager:
    return get_manager(hass)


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
    parameters = vol.Schema({vol.Required("query"): str, vol.Optional("kind"): vol.In(["automation", "script", "dashboard", "project", "area", "integration", "custom"])})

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
    description = "Read one wiki page (locally generated, secrets already removed). needs_explanation tells whether it still needs AI work."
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
    description = (
        "List pages that need AI work: automations and scripts without a current summary (new, changed, or steps not in any group; "
        "fix them with wiki_get_steps and wiki_save_flow) and the page overview/big-picture.md if it has no current text "
        "(fix it with wiki_save_explanation)."
    )
    parameters = vol.Schema({vol.Optional("limit", default=10): vol.All(int, vol.Range(min=1, max=50))})

    async def async_call(self, hass: Any, tool_input: llm.ToolInput, llm_context: llm.LLMContext) -> JsonObjectType:
        manager = _ai_manager(hass)
        pending = manager.pending_explanations()
        limit = int(tool_input.tool_args.get("limit", 10))
        return {"pending": [{"path": p, "title": t} for p, t in pending[:limit]], "total": len(pending)}


class ChangesTool(llm.Tool):
    name = "wiki_changes"
    description = (
        "What changed in the wiki and what needs work? Returns (1) pending: automations and scripts without a current summary "
        "(use wiki_get_steps and wiki_save_flow) and the overview page if it needs a text (use wiki_save_explanation); "
        "only if AI explanations are switched on, at most `limit` per call, and (2) recent_changes: pages that were "
        "added, changed or removed lately (newest first), including dashboards, projects and areas. Stored explanations and notes are "
        "permanent and survive restarts; only pages in `pending` need new work. Call again after saving to get the next batch."
    )
    parameters = vol.Schema({
        vol.Optional("limit", default=50): vol.All(int, vol.Range(min=1, max=50)),
        vol.Optional("since"): vol.All(str, vol.Length(max=20)),
    })

    async def async_call(self, hass: Any, tool_input: llm.ToolInput, llm_context: llm.LLMContext) -> JsonObjectType:
        manager = _manager(hass)
        limit = int(tool_input.tool_args.get("limit", 50))
        since = str(tool_input.tool_args.get("since") or "")
        pending = manager.pending_explanations() if manager.ai.usable else []
        log = [e for e in manager.hist.get("log", []) if not since or str(e.get("ts", "")) >= since]
        return {
            "ai_explanations": bool(manager.ai.usable),
            "pending": [{"path": p, "title": t} for p, t in pending[:limit]],
            "pending_total": len(pending),
            "recent_changes": [{k: e.get(k, "") for k in ("ts", "type", "path", "title", "kind")} for e in log[:limit]],
        }


class SaveExplanationTool(llm.Tool):
    name = "wiki_save_explanation"
    description = (
        "Save the plain-language introduction for the page overview/big-picture.md, clearly marked as AI-generated. "
        "Automations and scripts get their summary with wiki_save_flow instead. Do not include secrets."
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


class GetStepsTool(llm.Tool):
    name = "wiki_get_steps"
    description = (
        "List the numbered steps of one automation or script page (automatic text) together with the stored plain-language summary: "
        "intent, groups (with status ok or stale) and the steps no group covers yet. Use it before wiki_save_flow."
    )
    parameters = vol.Schema({vol.Required("path"): str})

    async def async_call(self, hass: Any, tool_input: llm.ToolInput, llm_context: llm.LLMContext) -> JsonObjectType:
        manager = _manager(hass)
        path = str(tool_input.tool_args["path"])
        page = next((p for p in manager.pages if p.path == path), None)
        return {"path": path, "title": page.title if page else "", **manager.step_status(path)}


class SaveFlowTool(llm.Tool):
    name = "wiki_save_flow"
    description = (
        "Save a plain-language summary of one automation or script, for readers with no technical knowledge (no words like entity or ID, "
        "use room and device names). Give (1) `intent`: one or two sentences on what it is for and when it runs, and (2) `groups`: "
        "group similar steps instead of explaining each one (e.g. 'Ground floor: 8 shutters open'), each with a short title, one sentence "
        "and the step numbers from wiki_get_steps. Replaces the whole summary of the page. Groups stay attached to their steps when other "
        "steps change; a changed step marks only its group 'please check'. Do not include secrets."
    )
    parameters = vol.Schema({
        vol.Required("path"): str,
        vol.Optional("intent", default=""): vol.All(str, vol.Length(max=MAX_SAVE_CHARS)),
        vol.Optional("groups", default=[]): vol.All([vol.Schema({
            vol.Required("title"): vol.All(str, vol.Length(min=2, max=120)),
            vol.Required("text"): vol.All(str, vol.Length(min=2, max=MAX_SAVE_CHARS)),
            vol.Required("steps"): vol.All([vol.All(int, vol.Range(min=1, max=500))], vol.Length(min=1, max=500)),
        })], vol.Length(max=40)),
        vol.Optional("model"): vol.All(str, vol.Length(max=60)),
    })

    async def async_call(self, hass: Any, tool_input: llm.ToolInput, llm_context: llm.LLMContext) -> JsonObjectType:
        manager = _ai_manager(hass)
        args = tool_input.tool_args
        groups = [(str(g["title"]), str(g["text"]), [int(n) for n in g["steps"]]) for g in args.get("groups", [])]
        await manager.async_save_flow(str(args["path"]), str(args.get("intent", "")), groups, str(args.get("model") or DEFAULT_MCP_MODEL))
        return {"saved": True, "path": args["path"], "groups": len(groups)}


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


class CreatePageTool(llm.Tool):
    name = "wiki_create_page"
    description = (
        "Create a custom wiki page (knowledge that is not captured automatically: quirks, access routes, how-tos). "
        "It is stored under custom/, never overwritten by the generator and marked as created by Claude. "
        "Link to other wiki pages with [[Title]] or [[automation.entity_id]]. Optional labels attach it to topics. Do not include secrets."
    )
    parameters = vol.Schema({
        vol.Required("title"): vol.All(str, vol.Length(min=1, max=120)),
        vol.Required("text"): vol.All(str, vol.Length(min=3, max=50000)),
        vol.Optional("category"): vol.All(str, vol.Length(max=60)),
        vol.Optional("labels"): vol.All([vol.All(str, vol.Length(max=40))], vol.Length(max=10)),
    })

    async def async_call(self, hass: Any, tool_input: llm.ToolInput, llm_context: llm.LLMContext) -> JsonObjectType:
        a = tool_input.tool_args
        path = await _manager(hass).async_create_page(str(a["title"]), str(a["text"]), category=str(a.get("category", "")), labels=a.get("labels"), source="claude")
        return {"created": True, "path": path}


class UpdatePageTool(llm.Tool):
    name = "wiki_update_page"
    description = "Change a custom wiki page that Claude created earlier (title, text, category or labels). Pages written by hand are protected."
    parameters = vol.Schema({
        vol.Required("path"): str,
        vol.Optional("title"): vol.All(str, vol.Length(min=1, max=120)),
        vol.Optional("text"): vol.All(str, vol.Length(min=3, max=50000)),
        vol.Optional("category"): vol.All(str, vol.Length(max=60)),
        vol.Optional("labels"): vol.All([vol.All(str, vol.Length(max=40))], vol.Length(max=10)),
    })

    async def async_call(self, hass: Any, tool_input: llm.ToolInput, llm_context: llm.LLMContext) -> JsonObjectType:
        a = tool_input.tool_args
        await _manager(hass).async_update_page(str(a["path"]), title=a.get("title"), body=a.get("text"), category=a.get("category"), labels=a.get("labels"), source="claude")
        return {"updated": True, "path": a["path"]}


class ProjectLogTool(llm.Tool):
    name = "wiki_project_log"
    description = (
        "Add an entry to the history of a project page (a larger self-built system such as a garage controller or irrigation). "
        "The page (category 'Projects', stored under custom/) is created if it does not exist yet. The entry goes on top of the history "
        "with today's date; older entries are never changed. Optional: version, why (the reason), author (Claude, Gemini, ...), "
        "summary (short description, replaces the old one), status (current state), parts (automations, scripts, dashboards involved; "
        "[[links]] allowed). Read the history first with wiki_get_page or wiki_search. Do not include secrets."
    )
    parameters = vol.Schema({
        vol.Required("project"): vol.All(str, vol.Length(min=1, max=120)),
        vol.Required("text"): vol.All(str, vol.Length(min=3, max=4000)),
        vol.Optional("version"): vol.All(str, vol.Length(max=40)),
        vol.Optional("why"): vol.All(str, vol.Length(max=2000)),
        vol.Optional("author"): vol.All(str, vol.Length(max=40)),
        vol.Optional("summary"): vol.All(str, vol.Length(max=4000)),
        vol.Optional("status"): vol.All(str, vol.Length(max=2000)),
        vol.Optional("parts"): vol.All([vol.All(str, vol.Length(max=200))], vol.Length(max=30)),
    })

    async def async_call(self, hass: Any, tool_input: llm.ToolInput, llm_context: llm.LLMContext) -> JsonObjectType:
        a = tool_input.tool_args
        return await _manager(hass).async_project_log(
            str(a["project"]), str(a["text"]), version=str(a.get("version", "")), why=str(a.get("why", "")), author=str(a.get("author", "")),
            summary=str(a.get("summary", "")), status=str(a.get("status", "")), parts=a.get("parts"), source="claude")


class DeletePageTool(llm.Tool):
    name = "wiki_delete_page"
    description = "Delete a custom wiki page that Claude created earlier. Pages written by hand cannot be deleted this way."
    parameters = vol.Schema({vol.Required("path"): str})

    async def async_call(self, hass: Any, tool_input: llm.ToolInput, llm_context: llm.LLMContext) -> JsonObjectType:
        await _manager(hass).async_delete_page(str(tool_input.tool_args["path"]), source="claude")
        return {"deleted": True, "path": tool_input.tool_args["path"]}


class WikiLLMApi(llm.API):
    """Die LLM-API „Auto Wiki“."""

    async def async_get_api_instance(self, llm_context: llm.LLMContext) -> llm.APIInstance:
        language = "de" if (llm_context.language or "").startswith("de") else "en"
        prompt = (
            "Tools for the Auto Wiki of this Home Assistant installation. Workflow: call wiki_changes (or wiki_pending_explanations). "
            "For each pending automation or script call wiki_get_steps, then store intent and groups with wiki_save_flow. "
            "For the page overview/big-picture.md read it with wiki_get_page and store a text with wiki_save_explanation: "
            f"{OVERVIEW_PROMPT[language]}"
        )
        return llm.APIInstance(api=self, api_prompt=prompt, llm_context=llm_context,
                               tools=[SearchTool(), GetPageTool(), PendingTool(), ChangesTool(), SaveExplanationTool(), GetStepsTool(), SaveFlowTool(), SaveNoteTool(), CreatePageTool(), UpdatePageTool(), ProjectLogTool(), DeletePageTool()])


# ---------------------------------------------------------------- Dienste (für ha-mcp & Co.)
SERVICE_TOOLS: dict[str, type[llm.Tool]] = {
    "search": SearchTool,
    "get_page": GetPageTool,
    "pending_explanations": PendingTool,
    "changes": ChangesTool,
    "save_explanation": SaveExplanationTool,
    "get_steps": GetStepsTool,
    "save_flow": SaveFlowTool,
    "save_note": SaveNoteTool,
    "create_page": CreatePageTool,
    "update_page": UpdatePageTool,
    "project_log": ProjectLogTool,
    "delete_page": DeletePageTool,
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
        response = SupportsResponse.ONLY if name in ("search", "get_page", "pending_explanations", "changes", "get_steps") else SupportsResponse.OPTIONAL
        hass.services.async_register(DOMAIN, name, admin_only(hass, handler), schema=tool.parameters, supports_response=response)
