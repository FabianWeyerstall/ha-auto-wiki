"""End-to-end mit einer echten (Test-)Home-Assistant-Instanz."""

from __future__ import annotations

from datetime import timedelta
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_fire_time_changed

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import entity_registry as er, label_registry as lr
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util

from custom_components.ha_auto_wiki import collector
from custom_components.ha_auto_wiki.websocket import ws_get_data
from custom_components.ha_auto_wiki.const import DOMAIN

from .mock_data import bbq_dashboard

AUTOMATIONS = [
    {
        "id": "bbq_ziel_1",
        "alias": "BBQ: Fühler 1 Ziel erreicht",
        "triggers": [{"trigger": "numeric_state", "entity_id": "sensor.grill_fuehler_1", "above": "input_number.bbq_ziel_1"}],
        "actions": [{"action": "script.bbq_alarm_quittieren"}],
    },
    {
        "id": "garage_hook",
        "alias": "Garage per Webhook",
        "triggers": [{"trigger": "webhook", "webhook_id": "geheimer-hook-4711", "local_only": True}],
        "actions": [{"delay": 1}],
    },
]


class FakeDashboard:
    def __init__(self, title, config):
        self.config = {"title": title}
        self._config = config
        self.mode = "storage"

    async def async_load(self, force):
        return self._config


class FakeLovelace:
    def __init__(self):
        dash = bbq_dashboard()
        self.dashboards = {dash.url_path: FakeDashboard(dash.title, dash.config)}


@pytest.fixture
async def ha(hass: HomeAssistant, tmp_path: Path):
    hass.config.config_dir = str(tmp_path)
    (tmp_path / "secrets.yaml").write_text("hook: geheimer-hook-4711\n", encoding="utf-8")
    # Frontend/HTTP sind in der Testumgebung nicht verfügbar: als geladen markieren.
    for comp in ("http", "frontend", "panel_custom", "websocket_api"):
        hass.config.components.add(comp)
    hass.states.async_set("sensor.grill_fuehler_1", "21.5", {"friendly_name": "Grill Fühler 1"})
    hass.states.async_set("input_number.bbq_ziel_1", "92", {"friendly_name": "Zieltemperatur Fühler 1"})
    assert await async_setup_component(hass, "automation", {"automation": AUTOMATIONS})
    assert await async_setup_component(hass, "script", {"script": {"bbq_alarm_quittieren": {
        "alias": "BBQ Alarm quittieren", "sequence": [{"action": "input_boolean.turn_off", "target": {"entity_id": "input_boolean.bbq_alarm_1"}}],
    }}})
    await hass.async_block_till_done()
    hass.data["lovelace"] = FakeLovelace()

    label = lr.async_get(hass).async_create("BBQ")
    ent_reg = er.async_get(hass)
    entry = ent_reg.async_get("automation.bbq_fuhler_1_ziel_erreicht")
    assert entry is not None
    ent_reg.async_update_entity(entry.entity_id, labels={label.label_id})
    return hass


async def _setup_entry(hass: HomeAssistant) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, data={"language": "de", "output_dir": "wiki", "show_panel": False})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_rebuild_service_writes_wiki(ha: HomeAssistant, tmp_path: Path):
    await _setup_entry(ha)
    await ha.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)

    wiki = tmp_path / "wiki"
    page = wiki / "automations" / "bbq-ziel-1.md"
    assert page.exists()
    text = page.read_text(encoding="utf-8")
    assert "wenn **Grill Fühler 1** über **Zieltemperatur Fühler 1** steigt" in text
    assert "[BBQ](../projects/bbq.md)" in text
    assert "[BBQ Grill](../dashboards/dashboard-bbq.md)" in text
    assert (wiki / "scripts" / "bbq-alarm-quittieren.md").exists()
    assert (wiki / "dashboards" / "dashboard-bbq.md").exists()

    hook = (wiki / "automations" / "garage-hook.md").read_text(encoding="utf-8")
    assert "geheimer-hook-4711" not in hook

    # Websocket-Daten für das Panel
    connection = MagicMock()
    ws_get_data(ha, connection, {"id": 1, "type": "ha_auto_wiki/data"})
    result = connection.send_result.call_args[0][1]
    paths = {p["path"] for p in result["pages"]}
    assert "automations/bbq-ziel-1.md" in paths
    assert result["language"] == "de"
    assert "overview/big-picture.md" in paths


async def test_notes_survive_rebuild(ha: HomeAssistant, tmp_path: Path):
    await _setup_entry(ha)
    await ha.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    page = tmp_path / "wiki" / "automations" / "bbq-ziel-1.md"
    page.write_text(page.read_text(encoding="utf-8").replace("_Hier eigene Notizen", "Fühler 1 misst 3 °C zu hoch. _Hier eigene Notizen"), encoding="utf-8")
    await ha.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    assert "Fühler 1 misst 3 °C zu hoch." in page.read_text(encoding="utf-8")


async def test_events_are_debounced(ha: HomeAssistant):
    await _setup_entry(ha)
    real = collector.async_collect
    calls = 0

    async def counting(*args, **kwargs):
        nonlocal calls
        calls += 1
        return await real(*args, **kwargs)

    # Start-Lauf abwarten
    async_fire_time_changed(ha, dt_util.utcnow() + timedelta(seconds=11))
    await ha.async_block_till_done()

    with patch("custom_components.ha_auto_wiki.manager.async_collect", side_effect=counting):
        for _ in range(5):
            ha.bus.async_fire("automation_reloaded")
            ha.bus.async_fire("entity_registry_updated", {"action": "update", "entity_id": "sensor.x"})
        await ha.async_block_till_done()
        assert calls == 0
        async_fire_time_changed(ha, dt_util.utcnow() + timedelta(seconds=11))
        await ha.async_block_till_done()
        assert calls == 1


async def test_config_flow(hass: HomeAssistant):
    for comp in ("http", "frontend", "panel_custom", "websocket_api"):
        hass.config.components.add(comp)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": config_entries.SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    with patch("custom_components.ha_auto_wiki.async_setup_entry", return_value=True):
        bad = await hass.config_entries.flow.async_configure(
            result["flow_id"], {"language": "de", "output_dir": "../etc", "show_panel": False}
        )
        assert bad["errors"] == {"output_dir": "invalid_output_dir"}
        ok = await hass.config_entries.flow.async_configure(
            result["flow_id"], {"language": "en", "output_dir": "/wiki/", "show_panel": False}
        )
    assert ok["type"] is FlowResultType.CREATE_ENTRY
    assert ok["data"]["output_dir"] == "wiki"


async def test_set_label_writes_to_registry_and_listed_as_unlabeled(ha: HomeAssistant, tmp_path: Path):
    from homeassistant.exceptions import HomeAssistantError

    from custom_components.ha_auto_wiki.websocket import ws_set_label

    await _setup_entry(ha)
    await ha.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    connection = MagicMock()
    ws_get_data(ha, connection, {"id": 1, "type": "ha_auto_wiki/data"})
    data = connection.send_result.call_args[0][1]
    ids = {u["entity_id"] for u in data["unlabeled"]}
    assert "automation.garage_per_webhook" in ids and "automation.bbq_fuhler_1_ziel_erreicht" not in ids
    assert "BBQ" in data["labels"]

    # Websocket (Panel): vorhandenes Label
    conn = MagicMock()
    ws_set_label(ha, conn, {"id": 2, "type": "ha_auto_wiki/set_label", "entity_id": "automation.garage_per_webhook", "label": "bbq", "create": False})
    await ha.async_block_till_done(wait_background_tasks=True)
    assert conn.send_result.call_args[0][1]["label"] == "BBQ"
    entry = er.async_get(ha).async_get("automation.garage_per_webhook")
    bbq = next(item for item in lr.async_get(ha).async_list_labels() if item.name == "BBQ")
    assert bbq.label_id in entry.labels

    # Dienst: neues Label anlegen, bestehendes bleibt erhalten
    resp = await ha.services.async_call(DOMAIN, "set_label", {"entity_id": "automation.garage_per_webhook", "label": "Garage", "create": True}, blocking=True, return_response=True)
    assert resp["label"] == "Garage"
    entry = er.async_get(ha).async_get("automation.garage_per_webhook")
    assert len(entry.labels) == 2

    # Mehrere auf einmal
    bulk = await ha.services.async_call(DOMAIN, "set_label", {"entity_id": ["automation.garage_per_webhook", "light.x"], "label": "Sammel", "create": True}, blocking=True, return_response=True)
    assert bulk["labelled"] == ["automation.garage_per_webhook"] and "light.x" in bulk["failed"]

    # Fehler: unbekanntes Label ohne create, falsche Domain
    with pytest.raises(HomeAssistantError):
        await ha.services.async_call(DOMAIN, "set_label", {"entity_id": "automation.garage_per_webhook", "label": "Gibtsnicht"}, blocking=True)
    with pytest.raises(HomeAssistantError):
        await ha.services.async_call(DOMAIN, "set_label", {"entity_id": "light.x", "label": "BBQ"}, blocking=True)


def test_warns_when_internal_api_changed(hass, caplog):
    """Liefert HA keine raw_config mehr, steht ein klarer Hinweis im Log statt eines still leeren Wikis."""
    from types import SimpleNamespace
    from unittest.mock import patch as _patch

    from homeassistant.helpers import entity_registry as er, label_registry as lr

    fake = SimpleNamespace(entities=[SimpleNamespace(entity_id="automation.a"), SimpleNamespace(entity_id="automation.b")])
    with _patch.object(collector, "_component", return_value=fake):
        items = collector._collect_scriptlike(hass, "automation", er.async_get(hass), lr.async_get(hass), lambda _a: None)
    assert items == []
    assert "raw_config" in caplog.text
