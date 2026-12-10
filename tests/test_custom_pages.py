"""Eigene Wiki-Seiten: anlegen, ändern, löschen, Schutz, Schwärzen, Einbindung."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from custom_components.ha_auto_wiki.websocket import ws_page_create, ws_page_delete, ws_page_update
from custom_components.ha_auto_wiki.const import DOMAIN
from custom_components.ha_auto_wiki.custom_pages import CustomPageError, parse, slugify, unique_path

from .test_notes import _rebuilt


async def _create(hass, **data):
    return await hass.services.async_call(DOMAIN, "create_page", data, blocking=True, return_response=True)


def test_slug_and_unique_path(tmp_path: Path):
    assert slugify("Wärme & Pumpe: Übersicht!") == "waerme-pumpe-uebersicht"
    assert unique_path(str(tmp_path), "index") == "custom/index-seite.md"
    (tmp_path / "custom").mkdir()
    (tmp_path / "custom" / "a.md").write_text("x")
    assert unique_path(str(tmp_path), "A") == "custom/a-2.md"


async def test_create_update_delete_with_protection(hass: HomeAssistant, tmp_path: Path):
    manager = await _rebuilt(hass, tmp_path)
    resp = await _create(hass, title="Wechselrichter neu starten", text="Siehe [[Flurlicht]] und [[gibt-es-nicht]].\nPasswort: hunter2xyz",
                         category="Technik", labels=["BBQ"])
    path = resp["path"]
    assert path == "custom/wechselrichter-neu-starten.md"
    file = tmp_path / "wiki" / path
    text = file.read_text(encoding="utf-8")
    assert "hunter2xyz" not in text and parse(text, path).by == "claude"
    page = next(p for p in manager.pages if p.path == path)
    assert page.kind == "custom" and "(../automations/flur.md)" in page.text and "_(?)_" in page.text
    assert page.meta["by"] == "claude" and "hunter2xyz" not in page.meta["body"]
    assert "custom/index.md" in {p.path for p in manager.pages}
    # Label ordnet die Seite dem Thema zu
    topics = next(p for p in manager.pages if p.path == "overview/topics.md").text
    assert "Eigene Seiten" in topics and "wechselrichter-neu-starten.md" in topics
    # Rebuild überschreibt die Seite nie
    file.write_text(file.read_text(encoding="utf-8").replace("Technik", "Technik2"), encoding="utf-8")
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    assert "Technik2" in file.read_text(encoding="utf-8")
    # Claude darf Seiten ändern, die er angelegt hat
    await hass.services.async_call(DOMAIN, "update_page", {"path": path, "text": "Neu."}, blocking=True)
    assert "Neu." in file.read_text(encoding="utf-8")
    # ... aber keine von Hand geschriebene
    conn = MagicMock()
    ws_page_create(hass, conn, {"id": 1, "type": "ha_auto_wiki/page_create", "title": "Von Hand", "text": "Mein Text"})
    await hass.async_block_till_done(wait_background_tasks=True)
    hand = conn.send_result.call_args[0][1]["path"]
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(DOMAIN, "update_page", {"path": hand, "text": "xyz abc"}, blocking=True)
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(DOMAIN, "delete_page", {"path": hand}, blocking=True)
    # Panel (Admin) darf ändern und löschen
    conn = MagicMock()
    ws_page_update(hass, conn, {"id": 2, "type": "ha_auto_wiki/page_update", "path": hand, "title": "Von Hand 2", "text": "Geändert"})
    await hass.async_block_till_done(wait_background_tasks=True)
    assert conn.send_result.called and "Geändert" in (tmp_path / "wiki" / hand).read_text(encoding="utf-8")
    conn = MagicMock()
    ws_page_delete(hass, conn, {"id": 3, "type": "ha_auto_wiki/page_delete", "path": hand})
    await hass.async_block_till_done(wait_background_tasks=True)
    assert not (tmp_path / "wiki" / hand).exists()
    assert hand not in {p.path for p in manager.pages}


async def test_custom_pages_reject_paths_foreign_files_and_oversize(hass: HomeAssistant, tmp_path: Path):
    await _rebuilt(hass, tmp_path)
    wiki = tmp_path / "wiki"
    (wiki / "custom").mkdir(exist_ok=True)
    (wiki / "custom" / "fremd.md").write_text("# ohne Marker\n", encoding="utf-8")
    for bad in ("../secrets.yaml", "custom/../../secrets.yaml", "automations/flur.md", "custom/fremd.md", "custom/gibt-es-nicht.md"):
        conn = MagicMock()
        ws_page_delete(hass, conn, {"id": 9, "type": "ha_auto_wiki/page_delete", "path": bad})
        await hass.async_block_till_done(wait_background_tasks=True)
        assert conn.send_error.called and not conn.send_result.called, bad
    assert (wiki / "custom" / "fremd.md").exists() and (tmp_path / "secrets.yaml").exists()
    import voluptuous as vol

    with pytest.raises(vol.Invalid):  # zu langer Titel wird schon vom Schema abgelehnt
        await _create(hass, title="x" * 200, text="abc")
    with pytest.raises(CustomPageError):
        from custom_components.ha_auto_wiki.custom_pages import clean_fields
        clean_fields("t", "x" * 60000, "", [], lambda t: t)


async def test_no_secret_in_any_custom_file_after_rebuild(hass: HomeAssistant, tmp_path: Path):
    await _rebuilt(hass, tmp_path)
    await _create(hass, title="Zugang", text="Der Webhook geheimer-hook-4711 und token: abcd1234efgh5678", category="x")
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    for f in (tmp_path / "wiki").rglob("*"):
        if f.is_file():
            t = f.read_text(encoding="utf-8")
            assert "geheimer-hook-4711" not in t and "abcd1234efgh5678" not in t, f


async def test_emergency_page_seeded_once_and_stays_deleted(hass: HomeAssistant, tmp_path: Path):
    manager = await _rebuilt(hass, tmp_path)
    page = tmp_path / "wiki" / "custom" / "wenn-etwas-nicht-geht.md"
    assert page.is_file()
    text = page.read_text(encoding="utf-8")
    assert "Router und Internet" in text and "Wen anrufen" in text
    await manager.async_delete_page(manager.custom["custom/wenn-etwas-nicht-geht.md"].path, source="user")
    await manager.async_rebuild()
    assert not page.exists()


async def test_overview_has_label_tip():
    from .test_overview import render

    _, pages = render()
    text = pages["overview/big-picture.md"].text
    assert "/config/labels/dashboard" in text and "/config/areas/dashboard" in text


async def test_old_emergency_page_gets_new_sections_once(hass: HomeAssistant, tmp_path: Path):
    manager = await _rebuilt(hass, tmp_path)
    page = tmp_path / "wiki" / "custom" / "wenn-etwas-nicht-geht.md"
    text = page.read_text(encoding="utf-8")
    assert "Wo sind die Passwörter?" in text and "Datensicherung" in text
    # Altbestand (0.4/0.5): ohne neue Abschnitte, mit eigener Eintragung
    cut = text.split("## Wo sind die Passwörter?")[0].rstrip() + "\n"
    page.write_text(cut.replace("Hier eintragen: Wo ist der Sicherungskasten", "Sicherungskasten im Keller. Hier eintragen: Wo ist der Sicherungskasten"), encoding="utf-8")
    manager.hist["emergency_v"] = 1
    await manager.async_rebuild()
    again = page.read_text(encoding="utf-8")
    assert "Wo sind die Passwörter?" in again and "Sicherungskasten im Keller" in again
    await manager.async_rebuild()
    assert page.read_text(encoding="utf-8").count("Wo sind die Passwörter?") == 1


async def _log(hass, **data):
    return await hass.services.async_call(DOMAIN, "project_log", data, blocking=True, return_response=True)


async def test_project_log_creates_and_prepends(hass: HomeAssistant, tmp_path: Path):
    await _rebuilt(hass, tmp_path)
    r1 = await _log(hass, project="Garagensteuerung", text="Erste Version mit Laufzeit.", version="1", summary="Steuert das Tor.",
                    parts=["[[Flurlicht]]"], why="Passwort: hunter2xyz")
    assert r1["created"] is True
    file = tmp_path / "wiki" / r1["path"]
    page = parse(file.read_text(encoding="utf-8"), r1["path"])
    assert page.category == "Projekte" and page.by == "claude" and "hunter2xyz" not in page.body
    r2 = await _log(hass, project="garagensteuerung", text="Kontaktsensor statt Laufzeit.", version="2", status="Läuft stabil.", author="Gemini")
    assert r2["created"] is False and r2["path"] == r1["path"]
    body = parse(file.read_text(encoding="utf-8"), r1["path"]).body
    assert "Steuert das Tor." in body and "- [[Flurlicht]]" in body and "Läuft stabil." in body
    assert "**Version:** 2" in body and "**Version:** 1" not in body
    log = body.split("## Verlauf")[1]
    assert log.index("Kontaktsensor") < log.index("Erste Version") and "Gemini" in log
    await _log(hass, project="Garagensteuerung", text="Nur Notiz.")
    assert "Läuft stabil." in parse(file.read_text(encoding="utf-8"), r1["path"]).body  # Stand bleibt


async def test_project_log_appends_to_hand_written_project_but_not_other_pages(hass: HomeAssistant, tmp_path: Path):
    await _rebuilt(hass, tmp_path)
    r = await hass.services.async_call(DOMAIN, "create_page", {"title": "Bewässerung", "text": "Alt.", "category": "Projekte"},
                                       blocking=True, return_response=True)
    manager = hass.data[DOMAIN][next(iter(hass.data[DOMAIN]))]
    manager.custom[r["path"]].by = "user"
    await _log(hass, project="Bewässerung", text="Regenpause eingebaut.")
    assert "Regenpause eingebaut." in (tmp_path / "wiki" / r["path"]).read_text(encoding="utf-8")
    await hass.services.async_call(DOMAIN, "create_page", {"title": "Wechselrichter", "text": "Text", "category": "Technik"}, blocking=True, return_response=True)
    with pytest.raises(HomeAssistantError):
        await _log(hass, project="Wechselrichter", text="Eintrag")
