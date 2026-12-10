"""Optionale KI-Erklärung: standardmäßig aus, Cache, Kennzeichnung, Geheimnisschutz."""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util

from custom_components.ha_auto_wiki.ai import (
    AiError,
    AiInput,
    AiSettings,
    build_prompt,
    content_hash,
)
from custom_components.ha_auto_wiki.const import DOMAIN
from custom_components.ha_auto_wiki.renderer_markdown import MarkdownRenderer
from custom_components.ha_auto_wiki.storage import Redactor

from .mock_data import snapshot

SECRET_YAML = """alias: Garage
triggers:
- trigger: webhook
  webhook_id: super-geheimer-webhook-123
actions:
- action: rest_command.garage
  data:
    password: Sommer2026!
    note: Code lautet 4711-geheim
"""


def _item(yaml: str = SECRET_YAML, local: str = "Öffnet die Garage.") -> AiInput:
    return AiInput(path="automations/garage.md", title="Garage", kind="automation", description="", local_text=local, yaml=yaml)


# ---------------------------------------------------------------- Einstellungen
def test_ai_is_off_by_default_and_only_has_two_ways():
    assert AiSettings.from_options({}).usable is False
    assert AiSettings.from_options({"ai_enabled": True}).provider == "mcp"
    assert AiSettings.from_options({"ai_enabled": True, "ai_provider": "ai_task"}).model == "AI Task"
    # Frühere direkte Anbieter fallen auf MCP zurück (nichts wird gesendet)
    old = AiSettings.from_options({"ai_enabled": True, "ai_provider": "anthropic", "ai_api_key": "sk-x"})
    assert old.provider == "mcp" and old.pull is True


# ---------------------------------------------------------------- Datenschutz
def test_prompt_never_contains_secrets_or_webhook_ids():
    prompt = build_prompt(_item(), "de", Redactor({"4711-geheim"}))
    assert "super-geheimer-webhook-123" not in prompt
    assert "Sommer2026!" not in prompt
    assert "4711-geheim" not in prompt
    assert "Öffnet die Garage." in prompt and "Typ: Automation" in prompt


def test_hash_changes_only_with_configuration():
    settings = AiSettings.from_options({"ai_enabled": True, "ai_provider": "ai_task"})
    base = content_hash(_item(), "de", settings)
    assert base == content_hash(_item(local="Anderer lokaler Text"), "de", settings)
    assert base != content_hash(_item(yaml=SECRET_YAML + "mode: restart\n"), "de", settings)
    assert base != content_hash(_item(), "en", settings)


# ---------------------------------------------------------------- Darstellung
def test_automation_pages_have_one_ai_result_the_flow():
    """Automationen bekommen keinen zweiten KI-Text mehr, nur Absicht und Gruppen; registriert werden sie trotzdem."""
    def lookup(item):
        return ("**Idee:** alter Text.", "Claude", "2026-12-07")

    renderer = MarkdownRenderer(snapshot(), lookup)
    pages = {p.path: p.text for p in renderer.render()}
    assert "KI-Erklärung" not in pages["automations/1650000000000.md"]
    assert "## Zweck" in pages["automations/1650000000000.md"]
    assert {i.path for i in renderer.ai_inputs} >= {"automations/1650000000000.md", "scripts/bbq-alarm-quittieren.md", "overview/big-picture.md"}
    assert "## KI-Erklärung" in pages["overview/big-picture.md"]  # „Das große Ganze“ behält seinen Text


def test_parse_flow_accepts_code_blocks_and_drops_bad_steps():
    from custom_components.ha_auto_wiki.ai import parse_flow

    intent, groups = parse_flow('```json\n{"intent": "Zweck.", "groups": [{"title": "A", "text": "a", "steps": [1, 2, 9]},'
                                ' {"title": "B", "text": "b", "steps": [2]}]}\n```', 2)
    assert intent == "Zweck." and groups == [("A", "a", [1, 2])]
    for bad in ("kein json", '{"groups": []}'):
        try:
            parse_flow(bad, 2)
        except AiError:
            pass
        else:
            raise AssertionError("AiError erwartet")


# ---------------------------------------------------------------- End-to-end
AUTOMATIONS = [{
    "id": "flur",
    "alias": "Flurlicht",
    "triggers": [{"trigger": "state", "entity_id": "binary_sensor.bewegung_flur", "to": "on"}],
    "actions": [{"action": "light.turn_on", "target": {"entity_id": "light.flur"}}],
}, {
    "id": "hook",
    "alias": "Garage",
    "triggers": [{"trigger": "webhook", "webhook_id": "geheimer-hook-4711", "local_only": True}],
    "actions": [{"delay": 1}],
}]
AI_TASK = "custom_components.ha_auto_wiki.manager.async_complete_ai_task"


async def _setup(hass: HomeAssistant, tmp_path: Path, **ai) -> MockConfigEntry:
    hass.config.config_dir = str(tmp_path)
    (tmp_path / "secrets.yaml").write_text("hook: geheimer-hook-4711\n", encoding="utf-8")
    for comp in ("http", "frontend", "panel_custom", "websocket_api"):
        hass.config.components.add(comp)
    assert await async_setup_component(hass, "automation", {"automation": AUTOMATIONS})
    await hass.async_block_till_done()
    entry = MockConfigEntry(domain=DOMAIN, data={"language": "de", "output_dir": "wiki", "show_panel": False, **ai})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def _settle(hass: HomeAssistant) -> None:
    for _ in range(3):
        async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=11))
        await hass.async_block_till_done()


async def test_disabled_ai_makes_no_requests(hass: HomeAssistant, tmp_path: Path, aioclient_mock):
    await _setup(hass, tmp_path)
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    await _settle(hass)
    assert aioclient_mock.call_count == 0
    assert "KI-Erklärung" not in (tmp_path / "wiki" / "automations" / "flur.md").read_text(encoding="utf-8")


async def test_ai_fill_cache_and_secret_protection(hass: HomeAssistant, tmp_path: Path):
    with patch(AI_TASK, return_value='{"intent": "Macht nachts Licht im Flur.", "groups": [{"title": "Licht", "text": "Das Flurlicht geht an.", "steps": [1]}]}') as mocked:
        await _setup(hass, tmp_path, ai_enabled=True, ai_provider="ai_task")
        await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
        await _settle(hass)

        page = (tmp_path / "wiki" / "automations" / "flur.md").read_text(encoding="utf-8")
        assert "## Worum geht es?" in page and "Macht nachts Licht im Flur." in page and "🤖 AI Task," in page
        calls = mocked.call_count
        assert calls >= 2  # beide Automationen (und „Das große Ganze“)
        for call in mocked.call_args_list:
            assert "geheimer-hook-4711" not in str(call)

        # Unveränderte Konfiguration: keine neuen Anfragen
        await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
        await _settle(hass)
        assert mocked.call_count == calls


async def test_ai_failure_keeps_local_page(hass: HomeAssistant, tmp_path: Path):
    with patch(AI_TASK, side_effect=AiError("boom")) as mocked:
        await _setup(hass, tmp_path, ai_enabled=True, ai_provider="ai_task")
        await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
        await _settle(hass)
        page = (tmp_path / "wiki" / "automations" / "flur.md").read_text(encoding="utf-8")
        assert "## Was passiert dann?" in page and "Worum geht es?" not in page
        calls = mocked.call_count
        # Fehlschläge werden nicht sofort wiederholt (keine Endlosschleife)
        await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
        await _settle(hass)
        assert mocked.call_count == calls


async def test_config_flow_ai_step(hass: HomeAssistant):
    for comp in ("http", "frontend", "panel_custom", "websocket_api"):
        hass.config.components.add(comp)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    with patch("custom_components.ha_auto_wiki.async_setup_entry", return_value=True):
        step = await hass.config_entries.flow.async_configure(
            result["flow_id"], {"language": "de", "output_dir": "wiki", "show_panel": True, "ai_enabled": True}
        )
        assert step["type"] is FlowResultType.FORM and step["step_id"] == "ai"
        ok = await hass.config_entries.flow.async_configure(result["flow_id"], {"ai_provider": "ai_task", "ai_max_per_run": 10})
    assert ok["type"] is FlowResultType.CREATE_ENTRY
    assert ok["data"]["ai_enabled"] is True and ok["data"]["ai_provider"] == "ai_task" and ok["data"]["ai_max_per_run"] == 10


async def test_migration_removes_api_keys(hass: HomeAssistant, tmp_path: Path):
    """Version 1 mit direktem Anbieter: Schlüssel und Adressen verschwinden, Anbieter wird MCP."""
    hass.config.config_dir = str(tmp_path)
    for comp in ("http", "frontend", "panel_custom", "websocket_api"):
        hass.config.components.add(comp)
    entry = MockConfigEntry(domain=DOMAIN, version=1, data={"language": "de", "output_dir": "wiki", "show_panel": False},
                            options={"ai_enabled": True, "ai_provider": "anthropic", "ai_api_key": "sk-geheim", "ai_model": "x", "ai_base_url": "https://a"})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.version == 2
    assert entry.options == {"ai_enabled": True, "ai_provider": "mcp"}


# ---------------------------------------------------------------- MCP + AI Task
async def _call(hass: HomeAssistant, tool: str, args: dict):
    from homeassistant.helpers import llm

    api = await llm.async_get_api(hass, "ha_auto_wiki", llm.LLMContext(
        platform="test", context=None, language="de", assistant=None, device_id=None))
    # Werkzeug direkt aufrufen (async_call_tool braucht „conversation“ samt hassil, das hier fehlt)
    found = next(t for t in api.tools if t.name == tool)
    return await found.async_call(hass, llm.ToolInput(tool_name=tool, tool_args=found.parameters(args)), api.llm_context)


async def test_mcp_tools_roundtrip(hass: HomeAssistant, tmp_path: Path, aioclient_mock):
    from homeassistant.helpers import llm

    await _setup(hass, tmp_path, ai_enabled=True, ai_provider="mcp")
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    await _settle(hass)
    assert aioclient_mock.call_count == 0
    ids = [a.id for a in llm.async_get_apis(hass)]
    assert "ha_auto_wiki" in ids

    pending = await _call(hass, "wiki_pending_explanations", {})
    paths = [p["path"] for p in pending["pending"]]
    assert "automations/flur.md" in paths

    found = await _call(hass, "wiki_search", {"query": "flurlicht"})
    assert any(r["path"] == "automations/flur.md" for r in found["results"])

    page = await _call(hass, "wiki_get_page", {"path": "automations/hook.md"})
    assert "geheimer-hook-4711" not in page["text"] and page["needs_explanation"] is True

    # Automationen bekommen keinen freien Text mehr, sondern Absicht und Gruppen
    try:
        await _call(hass, "wiki_save_explanation", {"path": "automations/hook.md", "text": "**Idee:** Öffnet nichts.", "model": "Claude"})
    except Exception as err:
        assert "save_flow" in str(err)
    else:
        raise AssertionError("Fehler erwartet")
    await _call(hass, "wiki_save_flow", {"path": "automations/hook.md", "intent": "Öffnet nichts. Code geheimer-hook-4711.",
                                         "groups": [{"title": "Warten", "text": "Wartet kurz.", "steps": [1]}], "model": "Claude"})
    await _settle(hass)
    text = (tmp_path / "wiki" / "automations" / "hook.md").read_text(encoding="utf-8")
    assert "## Worum geht es?" in text and "🤖 Claude," in text
    assert "geheimer-hook-4711" not in text
    pending = await _call(hass, "wiki_pending_explanations", {})
    assert "automations/hook.md" not in [p["path"] for p in pending["pending"]]


async def test_ai_task_provider(hass: HomeAssistant, tmp_path: Path, aioclient_mock):
    with patch(AI_TASK, return_value='{"intent": "Macht nachts Licht im Flur.", "groups": [{"title": "Licht", "text": "Das Flurlicht geht an.", "steps": [1]}]}') as mocked:
        await _setup(hass, tmp_path, ai_enabled=True, ai_provider="ai_task")
        await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
        await _settle(hass)
    assert mocked.called and aioclient_mock.call_count == 0
    text = (tmp_path / "wiki" / "automations" / "flur.md").read_text(encoding="utf-8")
    assert "Macht nachts Licht im Flur." in text and "1. **Licht**: Das Flurlicht geht an." in text


async def test_services_without_mcp_server(hass: HomeAssistant, tmp_path: Path, aioclient_mock):
    await _setup(hass, tmp_path, ai_enabled=True, ai_provider="mcp")
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    await _settle(hass)

    async def svc(name, data):
        return await hass.services.async_call(DOMAIN, name, data, blocking=True, return_response=True)

    pending = await svc("pending_explanations", {})
    assert "automations/hook.md" in [p["path"] for p in pending["pending"]]
    page = await svc("get_page", {"path": "automations/hook.md"})
    assert "geheimer-hook-4711" not in page["text"]
    assert (await svc("search", {"query": "flurlicht"}))["total"] >= 1
    await hass.services.async_call(DOMAIN, "save_flow", {
        "path": "automations/hook.md", "intent": "Tut nichts. geheimer-hook-4711",
        "groups": [{"title": "Warten", "text": "Wartet kurz.", "steps": [1]}]}, blocking=True)
    await _settle(hass)
    text = (tmp_path / "wiki" / "automations" / "hook.md").read_text(encoding="utf-8")
    assert "🤖 über MCP," in text and "geheimer-hook-4711" not in text
    assert aioclient_mock.call_count == 0
    try:
        await hass.services.async_call(DOMAIN, "save_explanation", {"path": "x.md", "text": "zu kurz"}, blocking=True)
    except Exception:
        pass
    else:
        raise AssertionError("Fehler erwartet")


async def test_services_report_disabled_ai(hass: HomeAssistant, tmp_path: Path):
    await _setup(hass, tmp_path)
    for name, data in (("pending_explanations", {}), ("save_explanation", {"path": "automations/flur.md", "text": "Zehn Zeichen."})):
        try:
            await hass.services.async_call(DOMAIN, name, data, blocking=True, return_response=name == "pending_explanations")
        except Exception as err:
            assert "Konfigurieren" in str(err)
        else:
            raise AssertionError("Fehler erwartet")


async def test_big_picture_explanation_via_service(hass: HomeAssistant, tmp_path: Path, aioclient_mock):
    await _setup(hass, tmp_path, ai_enabled=True, ai_provider="mcp")
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    await _settle(hass)
    pending = await hass.services.async_call(DOMAIN, "pending_explanations", {"limit": 50}, blocking=True, return_response=True)
    assert "overview/big-picture.md" in [p["path"] for p in pending["pending"]]
    await hass.services.async_call(DOMAIN, "save_explanation", {
        "path": "overview/big-picture.md", "text": "Dieses Zuhause schaltet Licht und warnt bei Hitze.", "model": "Claude"}, blocking=True)
    await _settle(hass)
    text = (tmp_path / "wiki" / "overview" / "big-picture.md").read_text(encoding="utf-8")
    assert "## KI-Erklärung" in text and "Dieses Zuhause schaltet Licht" in text
    assert aioclient_mock.call_count == 0


async def _save_hook_flow(hass: HomeAssistant, intent: str) -> None:
    await _call(hass, "wiki_save_flow", {"path": "automations/hook.md", "intent": intent,
                                         "groups": [{"title": "Warten", "text": "Wartet kurz.", "steps": [1]}], "model": "Claude"})
    await _settle(hass)


async def test_explanations_and_notes_survive_rebuild_and_reload(hass: HomeAssistant, tmp_path: Path, aioclient_mock):
    await _setup(hass, tmp_path, ai_enabled=True, ai_provider="mcp")
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    await _settle(hass)
    await _save_hook_flow(hass, "Bleibt erhalten.")
    page = tmp_path / "wiki" / "automations" / "hook.md"
    assert "Bleibt erhalten." in page.read_text(encoding="utf-8")
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    await _settle(hass)
    assert "Bleibt erhalten." in page.read_text(encoding="utf-8")
    # Neustart: Konfigurationseintrag neu laden
    entry = hass.config_entries.async_entries(DOMAIN)[0]
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    await _settle(hass)
    assert "Bleibt erhalten." in page.read_text(encoding="utf-8")


async def test_changed_steps_keep_flow_marked_for_checking(hass: HomeAssistant, tmp_path: Path, aioclient_mock):
    await _setup(hass, tmp_path, ai_enabled=True, ai_provider="mcp")
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    await _settle(hass)
    await _save_hook_flow(hass, "Alt aber da.")
    manager = next(iter(hass.data[DOMAIN].values()))
    for group in manager.step_notes.flows["automations/hook.md"]["groups"]:
        for item in group["items"]:
            item["fp"] = "geaendert"  # Schritt hat sich geändert
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    await _settle(hass)
    text = (tmp_path / "wiki" / "automations" / "hook.md").read_text(encoding="utf-8")
    assert "Alt aber da." in text and "bitte prüfen" in text
    pending = await _call(hass, "wiki_pending_explanations", {})
    assert "automations/hook.md" in [p["path"] for p in pending["pending"]]


async def test_changes_service_lists_pending_and_recent_changes(hass: HomeAssistant, tmp_path: Path, aioclient_mock):
    await _setup(hass, tmp_path, ai_enabled=True, ai_provider="mcp")
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    await _settle(hass)

    async def changes(data):
        return await hass.services.async_call(DOMAIN, "changes", data, blocking=True, return_response=True)

    res = await changes({"limit": 50})
    assert res["ai_explanations"] is True and res["pending_total"] >= 1
    assert "automations/hook.md" in [p["path"] for p in res["pending"]]
    await _save_hook_flow(hass, "Tut nichts Besonderes.")
    res = await changes({"limit": 1})
    assert len(res["pending"]) <= 1
    assert "automations/hook.md" not in [p["path"] for p in (await changes({}))["pending"]]
    assert isinstance(res["recent_changes"], list)
    assert (await changes({"since": "2999-01-01"}))["recent_changes"] == []


async def test_changes_service_works_without_ai(hass: HomeAssistant, tmp_path: Path):
    await _setup(hass, tmp_path)
    res = await hass.services.async_call(DOMAIN, "changes", {}, blocking=True, return_response=True)
    assert res["ai_explanations"] is False and res["pending"] == [] and res["pending_total"] == 0
