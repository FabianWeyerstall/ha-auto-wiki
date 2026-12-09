"""Erklärungen pro Schritt: Zuordnung nach Schritt statt Position, Fallback, Dienste."""

from __future__ import annotations

from pathlib import Path

from homeassistant.core import HomeAssistant

from custom_components.ha_auto_wiki.const import DOMAIN
from custom_components.ha_auto_wiki.step_notes import NONE, OK, STALE, StepInfo, fingerprint, match, step_key, step_signature

from .test_ai import _setup, _settle


def infos(*steps):
    return [StepInfo(i, step_key(s), fingerprint(s), step_signature(s), "x") for i, s in enumerate(steps, 1)]


def note(info, text="t"):
    return {"key": info.key, "fp": info.fp, "sig": info.sig, "idx": info.n, "text": text}


A = {"action": "light.turn_off", "target": {"entity_id": "light.a"}}
B = {"delay": 5}
C = {"action": "notify.x", "data": {"message": "hi"}}


def test_unchanged_steps_follow_when_inserted_or_reordered():
    old = infos(A, B)
    notes = [note(old[0], "a"), note(old[1], "b")]
    new = infos(C, B, A)
    res = match(new, notes)
    assert [s for _, s in res] == [NONE, OK, OK]
    assert res[1][0]["text"] == "b" and res[2][0]["text"] == "a"


def test_only_changed_step_is_stale():
    old = infos(A, B, C)
    notes = [note(i, str(i.n)) for i in old]
    changed = {"action": "light.turn_off", "target": {"entity_id": "light.other"}}
    res = match(infos(changed, B, C), notes)
    assert [s for _, s in res] == [STALE, OK, OK]
    assert res[0][0]["text"] == "1"


def test_alias_keeps_note_when_content_changes():
    a1 = {"alias": "Licht aus", "action": "light.turn_off"}
    a2 = {"alias": "Licht aus", "action": "light.turn_on"}
    res = match(infos(B, a2), [note(infos(a1)[0], "x")])
    assert [s for _, s in res] == [NONE, STALE]


async def test_steps_services_render_keep_and_mark_stale(hass: HomeAssistant, tmp_path: Path):
    await _setup(hass, tmp_path, ai_enabled=True, ai_provider="mcp")
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    await _settle(hass)
    page = tmp_path / "wiki" / "automations" / "flur.md"
    assert "Schritt für Schritt" not in page.read_text(encoding="utf-8")
    res = await hass.services.async_call(DOMAIN, "get_steps", {"path": "automations/flur.md"}, blocking=True, return_response=True)
    assert [s["status"] for s in res["steps"]] == ["none"]
    await hass.services.async_call(DOMAIN, "save_step_explanations", {
        "path": "automations/flur.md", "steps": [{"step": 1, "text": "Macht das Flurlicht an."}], "model": "Claude"}, blocking=True)
    await _settle(hass)
    text = page.read_text(encoding="utf-8")
    assert "Schritt für Schritt" in text and "Macht das Flurlicht an." in text and "Claude" in text
    # Schritt ändert sich: Erklärung bleibt, wird als „prüfen“ markiert
    manager = next(iter(hass.data[DOMAIN].values()))
    entries = manager.step_notes.entries["automations/flur.md"]
    entries[0]["fp"] = "alt"
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    await _settle(hass)
    text = page.read_text(encoding="utf-8")
    assert "Macht das Flurlicht an." in text and "bitte prüfen" in text


async def test_orphan_list_manual_and_automatic_delete(hass: HomeAssistant, tmp_path: Path):
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    await _setup(hass, tmp_path, ai_enabled=False, orphan_cleanup=True)
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    await _settle(hass)
    orphan = tmp_path / "wiki" / "_verwaist" / "automations"
    orphan.mkdir(parents=True)
    from custom_components.ha_auto_wiki.const import GENERATED_MARKER

    (orphan / "alt.md").write_text(f"{GENERATED_MARKER}\n# Alte Automation\n\nNotiz\n", encoding="utf-8")
    (orphan / "alt2.md").write_text(f"{GENERATED_MARKER}\n# Noch eine\n", encoding="utf-8")
    res = await hass.services.async_call(DOMAIN, "orphans", {}, blocking=True, return_response=True)
    assert res["total"] == 2 and res["orphans"][0]["title"] == "Alte Automation"
    await _settle(hass)
    page = (tmp_path / "wiki" / "technical" / "orphans.md").read_text(encoding="utf-8")
    assert "Alte Automation" in page and "wird gelöscht am" in page
    # selbst löschen; Pfade außerhalb von _verwaist werden ignoriert
    res = await hass.services.async_call(DOMAIN, "delete_orphans", {"paths": ["_verwaist/automations/alt2.md", "automations/flur.md"]}, blocking=True, return_response=True)
    assert res["deleted"] == ["_verwaist/automations/alt2.md"]
    assert (tmp_path / "wiki" / "automations" / "flur.md").exists() and (orphan / "alt.md").exists()
    # nach 30 Tagen automatisch
    manager = next(iter(hass.data[DOMAIN].values()))
    manager.hist["orphan_seen"]["_verwaist/automations/alt.md"] = (dt_util.now().date() - timedelta(days=31)).isoformat()
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    await _settle(hass)
    assert not (orphan / "alt.md").exists()
