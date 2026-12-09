"""Erklärungen pro Schritt: Zuordnung nach Schritt statt Position, Fallback, Dienste."""

from __future__ import annotations

from pathlib import Path

from homeassistant.core import HomeAssistant

from custom_components.ha_auto_wiki.const import DOMAIN
from custom_components.ha_auto_wiki.step_notes import OK, STALE, StepInfo, StepNotes, fingerprint, resolve, step_key, step_signature

from .test_ai import _setup, _settle


def infos(*steps):
    return [StepInfo(i, step_key(s), fingerprint(s), step_signature(s), "x") for i, s in enumerate(steps, 1)]


def shutter(n):
    return {"action": "cover.open_cover", "target": {"entity_id": f"cover.r{n}"}}


def flow_for(old, *groups):
    store = StepNotes.__new__(StepNotes)
    store.flows = {}
    store.put("p", old, "Absicht", [(t, "x", n) for t, n in groups], "Claude", "2026-12-09")
    return store.flows["p"]


def test_groups_survive_insert_reorder_and_removed_steps():
    old = infos(*[shutter(n) for n in range(1, 5)])
    flow = flow_for(old, ("EG", [1, 2]), ("DG", [3, 4]))
    new = infos({"delay": 1}, shutter(3), shutter(4), shutter(1), shutter(2))
    views, loose = resolve(new, flow)
    assert [v.group["title"] for v in views] == ["DG", "EG"] and all(v.status == OK for v in views)
    assert loose == [1]  # eingefügter Schritt ohne Gruppe


def test_changed_step_marks_only_its_group_stale():
    old = infos(*[shutter(n) for n in range(1, 5)])
    flow = flow_for(old, ("EG", [1, 2]), ("DG", [3, 4]))
    changed = infos(shutter(1), shutter(2), shutter(3), {"action": "cover.close_cover", "target": {"entity_id": "cover.r4"}})
    views, loose = resolve(changed, flow)
    assert [(v.group["title"], v.status) for v in views] == [("EG", OK), ("DG", STALE)] and loose == []


def test_overlapping_or_invalid_groups_rejected():
    import pytest

    old = infos(shutter(1), shutter(2))
    store = StepNotes.__new__(StepNotes)
    store.flows = {}
    with pytest.raises(ValueError):
        store.put("p", old, "", [("a", "x", [1]), ("b", "x", [1, 2])], "m", "d")
    with pytest.raises(ValueError):
        store.put("p", old, "", [("a", "x", [3])], "m", "d")


async def test_flow_services_render_once_and_mark_stale(hass: HomeAssistant, tmp_path: Path):
    await _setup(hass, tmp_path, ai_enabled=True, ai_provider="mcp")
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    await _settle(hass)
    page = tmp_path / "wiki" / "automations" / "flur.md"
    assert "Worum geht es?" not in page.read_text(encoding="utf-8")
    res = await hass.services.async_call(DOMAIN, "get_steps", {"path": "automations/flur.md"}, blocking=True, return_response=True)
    assert len(res["steps"]) == 1 and res["unexplained_steps"] == [1] and res["groups"] == []
    await hass.services.async_call(DOMAIN, "save_flow", {
        "path": "automations/flur.md", "intent": "Das Flurlicht geht bei Bewegung an.",
        "groups": [{"title": "Licht an", "text": "Das Flurlicht wird eingeschaltet.", "steps": [1]}], "model": "Claude"}, blocking=True)
    await _settle(hass)
    text = page.read_text(encoding="utf-8")
    assert "Worum geht es?" in text and "Das Flurlicht geht bei Bewegung an." in text and "**Licht an**" in text
    assert text.count("Claude, ") == 1 and "kann von KI erweitert werden" not in text
    # gültiger KI-Ablauf steht oben, der automatische Text eingeklappt darunter (vor den technischen Details)
    pos = {k: text.find(k) for k in ("## Worum geht es?", "## Automatisch erzeugte Beschreibung", "### Kurz gesagt",
                                      "### Was passiert dann?", "## Technische Details")}
    assert all(v >= 0 for v in pos.values()), pos
    assert pos["## Worum geht es?"] < pos["## Automatisch erzeugte Beschreibung"] < pos["### Kurz gesagt"] < pos["## Technische Details"]
    assert "\n## Kurz gesagt" not in text and "\n## Was passiert dann?" not in text
    manager = next(iter(hass.data[DOMAIN].values()))
    assert manager.pages and next(x for x in manager.pages if x.path == "automations/flur.md").meta["ai_flow"] is True
    manager.step_notes.flows["automations/flur.md"]["groups"][0]["items"][0]["fp"] = "alt"
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    await _settle(hass)
    text = page.read_text(encoding="utf-8")
    assert "**Licht an**" in text and "bitte prüfen" in text
    # „bitte prüfen“: automatischer Text wieder oben, KI-Ablauf darunter
    assert "## Automatisch erzeugte Beschreibung" not in text
    assert text.find("\n## Kurz gesagt") < text.find("\n## Worum geht es?") < text.find("\n## Was passiert dann?")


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
