"""Änderungsverlauf: nur inhaltliche Änderungen zählen, kein Inhalt wird gespeichert."""

from __future__ import annotations

from custom_components.ha_auto_wiki.manager import _render_and_redact
from custom_components.ha_auto_wiki.history import diff, fingerprint, merge_log

from .mock_data import snapshot


def test_diff_added_changed_removed_and_volatile_lines_ignored():
    snap = snapshot()
    hist: dict = {}
    pages, *_ = _render_and_redact(snap, set(), None, None, hist)
    assert hist["log"] == [] and "technical/history.md" in {p.path for p in pages}
    assert "Noch keine Änderungen" in next(p for p in pages if p.path == "technical/history.md").text

    # zweiter Lauf ohne Änderung, nur andere Erzeugungszeit -> kein Eintrag
    snap.generated_at = "2099-01-01 10:00"
    hist["hashes"] = hist["new_hashes"]
    _render_and_redact(snap, set(), None, None, hist)
    assert hist["log"] == []

    # Automation entfernen -> "removed", Seite wird nicht mehr verlinkt
    gone = snap.automations.pop()
    snap.generated_at = "2099-01-01 11:00"
    hist["hashes"] = hist["new_hashes"]
    pages, *_ = _render_and_redact(snap, set(), None, None, hist)
    assert any(e["type"] == "removed" for e in hist["log"])
    text = next(p for p in pages if p.path == "technical/history.md").text
    assert "entfernt" in text and "2099-01-01" in text and gone.alias not in {e["title"] for e in hist["log"] if e["type"] == "added"}


def test_fingerprint_stores_no_text_and_log_is_capped():
    snap = snapshot()
    pages, *_ = _render_and_redact(snap, set(), None, None, {})
    fp = fingerprint(pages, set())
    assert all(len(v) == 3 and len(v[2]) == 16 for v in fp.values())
    entries = diff({}, fp, "2099-01-01 10:00")
    assert len(merge_log([], entries * 50)) <= 400


def test_export_zip_is_redacted_and_rotates(tmp_path):
    import zipfile

    from custom_components.ha_auto_wiki.export import KEEP, build_zip, write_export

    wiki = tmp_path / "wiki"
    (wiki / "custom").mkdir(parents=True)
    (wiki / "a.md").write_text("Passwort: hunter2hunter2\n", encoding="utf-8")
    (wiki / "custom" / "b.md").write_text("hallo\n", encoding="utf-8")
    (wiki / "x.tmp").write_text("nein", encoding="utf-8")
    data = build_zip(str(wiki), lambda t: t.replace("hunter2hunter2", "***"))
    import io

    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        assert sorted(zf.namelist()) == ["a.md", "custom/b.md"]
        assert "hunter2" not in zf.read("a.md").decode()
    for _ in range(KEEP + 2):
        path = write_export(str(tmp_path), str(wiki), lambda t: t)
        import time

        time.sleep(1.1)
    assert len(list((tmp_path / "ha_auto_wiki_exports").glob("wiki-*.zip"))) == KEEP
    assert path.endswith(".zip")


async def test_note_check_after_page_changes_and_confirm(hass, tmp_path):
    from custom_components.ha_auto_wiki.const import DOMAIN

    from .test_notes import _rebuilt

    manager = await _rebuilt(hass, tmp_path)
    page = next(p for p in manager.pages if p.kind == "automation")
    await manager.async_save_note(page.path, "Eigene Notiz zum Grill", section="notes")
    assert "note_check" not in next(p for p in manager.pages if p.path == page.path).meta
    # Seite ändert sich später (Verlaufseintrag nach dem Notiz-Zeitpunkt)
    manager.hist["log"].insert(0, {"ts": "2099-01-01 10:00", "type": "changed", "path": page.path, "title": page.title, "kind": page.kind})
    placeholders = tuple(__import__("custom_components.ha_auto_wiki.i18n", fromlist=["TEXTS"]).TEXTS[lang]["notes_placeholder"] for lang in ("de", "en"))
    manager._mark_outdated_notes(manager.pages, placeholders)
    assert next(p for p in manager.pages if p.path == page.path).meta["note_check"] == "2099-01-01 10:00"
    await manager.async_note_ok(page.path)
    assert "note_check" not in next(p for p in manager.pages if p.path == page.path).meta
    assert DOMAIN


def test_glossary_page_carries_inline_terms():
    from .test_overview import render

    _, pages = render()
    terms = pages["glossary.md"].meta["terms"]
    assert any("Helfer" in t["words"] for t in terms) and all(t["text"] for t in terms)


async def test_setup_assistant_writes_vision_and_contact(hass, tmp_path):
    import pytest
    from homeassistant.exceptions import HomeAssistantError

    from .test_notes import _rebuilt

    manager = await _rebuilt(hass, tmp_path)
    await manager.async_setup_assistant(audience="survivors", who="Anna und Ben", idea="Das Haus soll sich selbst um Licht kümmern.", helper="Onkel Karl, 0151 123456")
    big = (tmp_path / "wiki" / "overview" / "big-picture.md").read_text(encoding="utf-8")
    assert "Hinterbliebene" in big and "Anna und Ben" in big and "Licht kümmern" in big
    emergency = (tmp_path / "wiki" / "custom" / "wenn-etwas-nicht-geht.md").read_text(encoding="utf-8")
    assert "Onkel Karl" in emergency and "Hier eintragen: Name und Telefonnummer" not in emergency
    assert manager.hist["setup"] == "done"
    await manager.async_rebuild()
    assert "Anna und Ben" in (tmp_path / "wiki" / "overview" / "big-picture.md").read_text(encoding="utf-8")  # bleibt erhalten
    with pytest.raises(HomeAssistantError):
        await manager.async_setup_assistant(audience="xyz")
    manager.hist.pop("setup")
    await manager.async_setup_assistant(audience="me", skip=True)
    assert manager.hist["setup"] == "skipped"


# ---------------------------------------------------------------- Review-Korrekturen 0.6.1
PH = ("_Hier Notizen_",)
VPH = ("_Hier Vision_",)


def _page(notes: str = "", vision: str = "") -> str:
    return f"# T\n\n## Idee und Vision\n\n{vision or VPH[0]}\n\n## Inhalt\n\nx\n\n## Notizen\n\n{notes or PH[0]}\n"


def test_orphans_never_overwritten_and_notes_come_back(tmp_path):
    from custom_components.ha_auto_wiki.storage import write_pages

    base = str(tmp_path)
    write_pages(base, {"a.md": _page("Notiz eins")}, PH, VPH)
    write_pages(base, {}, PH, VPH)  # verschwindet zum ersten Mal
    first = (tmp_path / "_verwaist" / "a.md")
    assert "Notiz eins" in first.read_text(encoding="utf-8")
    write_pages(base, {"a.md": _page()}, PH, VPH)  # kommt zurück -> Notiz wieder da, Kopie weg
    assert "Notiz eins" in (tmp_path / "a.md").read_text(encoding="utf-8") and not first.exists()


def test_second_orphaning_keeps_older_copy(tmp_path):
    from custom_components.ha_auto_wiki.const import GENERATED_MARKER
    from custom_components.ha_auto_wiki.storage import write_pages

    base = str(tmp_path)
    (tmp_path / "_verwaist").mkdir()
    (tmp_path / "_verwaist" / "a.md").write_text(f"{GENERATED_MARKER}\n{_page('Alt')}", encoding="utf-8")
    (tmp_path / "a.md").write_text(f"{GENERATED_MARKER}\n{_page('Neu')}", encoding="utf-8")
    write_pages(base, {"b.md": _page()}, PH, VPH)
    assert "Alt" in (tmp_path / "_verwaist" / "a.md").read_text(encoding="utf-8")
    assert "Neu" in (tmp_path / "_verwaist" / "a.2.md").read_text(encoding="utf-8")


def test_vision_comes_back_from_orphan(tmp_path):
    from custom_components.ha_auto_wiki.storage import write_pages

    base = str(tmp_path)
    write_pages(base, {"overview/big-picture.md": _page(vision="Meine Idee")}, PH, VPH)
    write_pages(base, {}, PH, VPH)
    write_pages(base, {"overview/big-picture.md": _page()}, PH, VPH)
    assert "Meine Idee" in (tmp_path / "overview" / "big-picture.md").read_text(encoding="utf-8")


def test_short_secrets_do_not_wreck_text_but_context_still_redacts():
    from custom_components.ha_auto_wiki.redaction import Redactor

    r = Redactor({"home", "1883", "Sup3rGeheim!"})
    assert r.redact("Das Haus ist home, Port 1883.") == "Das Haus ist home, Port 1883."
    assert "home" not in r.redact("password: home") and "1883" not in r.redact("mqtt_password: 1883")
    assert "Sup3rGeheim" not in r.redact("Sup3rGeheim! steht hier")
    assert "home" not in r.redact("mqtt://user:home@broker/x")


def test_secrets_in_subfolders_are_read(tmp_path):
    from custom_components.ha_auto_wiki.storage import load_secret_values

    (tmp_path / "secrets.yaml").write_text("a: oberste-geheimnis\n")
    (tmp_path / "packages").mkdir()
    (tmp_path / "packages" / "secrets.yaml").write_text("b: unterordner-geheimnis\nnested:\n  c: tief-vergraben-1\n")
    (tmp_path / "custom_components").mkdir()
    (tmp_path / "custom_components" / "secrets.yaml").write_text("x: sollte-uebersprungen-werden\n")
    values = load_secret_values(str(tmp_path))
    assert {"oberste-geheimnis", "unterordner-geheimnis", "tief-vergraben-1"} <= values
    assert "sollte-uebersprungen-werden" not in values


def test_version_change_is_a_rebaseline_not_a_change():
    snap = snapshot()
    hist: dict = {}
    _render_and_redact(snap, set(), None, None, hist)
    hist["hashes"] = {k: [v[0], v[1], "anderer-hash"] for k, v in hist["new_hashes"].items()}
    hist["rebaseline"] = True
    _render_and_redact(snap, set(), None, None, hist)
    assert hist["log"] == []
    hist["hashes"] = {k: [v[0], v[1], "anderer-hash"] for k, v in hist["new_hashes"].items()}
    hist["rebaseline"] = False
    _render_and_redact(snap, set(), None, None, hist)
    assert hist["log"]


async def test_services_require_admin(hass, hass_admin_user, hass_read_only_user, tmp_path):
    import pytest
    from homeassistant.core import Context
    from homeassistant.exceptions import Unauthorized

    from custom_components.ha_auto_wiki.const import DOMAIN

    from .test_notes import _rebuilt

    await _rebuilt(hass, tmp_path)
    for name, data in (("search", {"query": "licht"}), ("export", {}), ("rebuild_now", {})):
        with pytest.raises(Unauthorized):
            await hass.services.async_call(DOMAIN, name, data, blocking=True, context=Context(user_id=hass_read_only_user.id), return_response=name == "search")
    await hass.services.async_call(DOMAIN, "export", {}, blocking=True, context=Context(user_id=hass_admin_user.id))
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)  # ohne Benutzer (Automation) erlaubt


def test_mass_disappearance_keeps_pages(tmp_path):
    from custom_components.ha_auto_wiki.storage import write_pages

    base = str(tmp_path)
    write_pages(base, {f"p{i}.md": _page(f"Notiz {i}") for i in range(10)}, PH, VPH)
    result = write_pages(base, {"p0.md": _page("Notiz 0")}, PH, VPH)  # 9 von 10 weg: unvollständiger Lauf
    assert result.skipped_cleanup == 9 and result.removed == 0 and not (tmp_path / "_verwaist").exists()
    assert (tmp_path / "p5.md").exists()


def test_vision_heading_is_demoted_and_output_dir_protected(tmp_path):
    import pytest

    from custom_components.ha_auto_wiki.manager import resolve_output_dir
    from custom_components.ha_auto_wiki.const import GENERATED_MARKER
    from custom_components.ha_auto_wiki.storage import save_note_file

    (tmp_path / "a.md").write_text(f"{GENERATED_MARKER}\n{_page()}", encoding="utf-8")
    save_note_file(str(tmp_path), "a.md", "vision", "Idee\n\n## Ziele\n\nMehr", "replace", "", VPH[0], set())
    assert "### Ziele" in (tmp_path / "a.md").read_text(encoding="utf-8") and "\n## Inhalt" in (tmp_path / "a.md").read_text(encoding="utf-8")
    for bad in ("www/wiki", "www", ".storage/x", "custom_components/w"):
        with pytest.raises(ValueError):
            resolve_output_dir(str(tmp_path), bad)
    assert resolve_output_dir(str(tmp_path), "wiki").name == "wiki"


def test_same_named_yaml_automations_get_separate_pages():
    snap = snapshot()
    clone = type(snap.automations[0])(**{**snap.automations[0].__dict__, "key": "", "config": {"alias": "Gleich"}})
    clone2 = type(snap.automations[0])(**{**snap.automations[0].__dict__, "key": "", "config": {"alias": "Gleich"}})
    snap.automations += [clone, clone2]
    from custom_components.ha_auto_wiki.renderer_markdown import MarkdownRenderer

    paths = [p.path for p in MarkdownRenderer(snap).render() if p.kind == "automation"]
    assert len(paths) == len(set(paths))


async def test_read_access_for_non_admins_is_opt_in_and_strips_technical_parts(hass, tmp_path):
    from unittest.mock import MagicMock

    from custom_components.ha_auto_wiki.websocket import ws_get_data

    from .test_notes import _rebuilt

    manager = await _rebuilt(hass, tmp_path)

    def call(is_admin: bool):
        conn = MagicMock()
        conn.user.is_admin = is_admin
        ws_get_data(hass, conn, {"id": 1, "type": "ha_auto_wiki/data"})
        return conn

    admin = call(True).send_result.call_args[0][1]
    assert admin["is_admin"] and any("```yaml" in p["text"] for p in admin["pages"])

    manager.read_access = False
    conn = call(False)
    assert conn.send_error.called and not conn.send_result.called

    manager.read_access = True
    data = call(False).send_result.call_args[0][1]
    assert data["is_admin"] is False and data["unlabeled"] == [] and data["pages"]
    assert not any("```yaml" in p["text"] or "## Technische Details" in p["text"] for p in data["pages"])
    assert not any(p["path"].startswith("technical/") for p in data["pages"])


async def test_backup_copy_outside_ha_weekly_and_on_demand(hass, tmp_path):
    import pytest
    from homeassistant.exceptions import HomeAssistantError

    from .test_notes import _rebuilt

    manager = await _rebuilt(hass, tmp_path)
    target = tmp_path / "nas"
    with pytest.raises(HomeAssistantError):
        await manager.async_backup(force=True)  # nicht eingerichtet
    manager.backup_dir = str(target)
    path = await manager.async_backup()
    assert path and (target / path.rsplit("/", 1)[1]).is_file()
    assert await manager.async_backup() is None  # frisch: nicht erneut
    manager.hist["backup"]["ts"] = "2000-01-01T10:00+00:00"
    assert await manager.async_backup() is not None  # fällig
    manager.backup_dir = "/proc/nicht-beschreibbar/x"
    with pytest.raises(HomeAssistantError):
        await manager.async_backup(force=True)
    assert manager.hist["backup"]["error"]


def test_backup_dir_validation():
    from custom_components.ha_auto_wiki.config_flow import _validate

    assert _validate({"output_dir": "wiki", "backup_dir": "/share/kopie"}) == {}
    assert _validate({"output_dir": "wiki", "backup_dir": "kopie"}) == {"backup_dir": "invalid_backup_dir"}
    assert _validate({"output_dir": "wiki", "backup_dir": "/share/../etc"}) == {"backup_dir": "invalid_backup_dir"}
    assert _validate({"output_dir": "wiki"}) == {}


async def test_setup_assistant_repeat_replaces_instead_of_appending(hass, tmp_path):
    from .test_notes import _rebuilt

    manager = await _rebuilt(hass, tmp_path)
    await manager.async_setup_assistant(audience="family", who="Anna", idea="Erste Idee", helper="Onkel Karl, 111")
    await manager.async_setup_assistant(audience="survivors", who="Ben", idea="Zweite Idee", helper="Tante Eva, 222")
    big = (tmp_path / "wiki" / "overview" / "big-picture.md").read_text(encoding="utf-8")
    assert "Zweite Idee" in big and "Ben" in big
    assert "Erste Idee" not in big and big.count("Dieses Wiki ist für") == 1
    emergency = (tmp_path / "wiki" / "custom" / "wenn-etwas-nicht-geht.md").read_text(encoding="utf-8")
    assert "Tante Eva, 222" in emergency and "Onkel Karl" not in emergency
    assert manager.hist["setup_answers"] == {"audience": "survivors", "who": "Ben", "idea": "Zweite Idee"}
    await manager.async_rebuild()  # Zustand überlebt Neuaufbau
    assert manager.hist["setup_answers"]["idea"] == "Zweite Idee" and manager.hist["setup"] == "done"
    # echte Notiz des Nutzers im Vision-Abschnitt bleibt beim Ändern erhalten
    await manager.async_save_note("overview/big-picture.md", "Meine Notiz.\n\n" + manager.hist["setup_block"], section="vision")
    await manager.async_setup_assistant(audience="me", idea="Dritte Idee")
    big = (tmp_path / "wiki" / "overview" / "big-picture.md").read_text(encoding="utf-8")
    assert "Meine Notiz." in big and "Dritte Idee" in big and "Zweite Idee" not in big


async def test_setup_assistant_fills_emergency_sections_and_reports_progress(hass, tmp_path):
    from .test_notes import _rebuilt

    manager = await _rebuilt(hass, tmp_path)
    state = manager.setup_state()
    headings = [s["heading"] for s in state["emergency"]]
    assert "Router und Internet" in headings and "Wen anrufen" in headings and "Wo sind die Passwörter?" in headings
    assert all(s["answer"] == "" and s["question"] for s in state["emergency"])
    assert state["progress"]["em_filled"] == 0 and state["progress"]["notes_missing"] > 0
    await manager.async_setup_assistant(audience="family", emergency={"Router und Internet": "Im Flur, Stecker ziehen.", "Strom": ""})
    await manager.async_setup_assistant(audience="family", emergency={"Router und Internet": "Im Keller, Knopf hinten."})
    emergency = (tmp_path / "wiki" / "custom" / "wenn-etwas-nicht-geht.md").read_text(encoding="utf-8")
    assert "Im Keller, Knopf hinten." in emergency and "Im Flur" not in emergency
    assert emergency.count("## Router und Internet") == 1 and emergency.count("## Strom") == 1
    assert "Hier eintragen: Wo ist der Sicherungskasten" in emergency  # leer gelassen: Platzhalter bleibt
    state = manager.setup_state()
    assert state["progress"]["em_filled"] == 1
    assert next(s for s in state["emergency"] if s["heading"] == "Router und Internet")["answer"] == "Im Keller, Knopf hinten."
    # Antwort leeren setzt den Platzhalter zurück
    await manager.async_setup_assistant(audience="family", emergency={"Router und Internet": ""})
    emergency = (tmp_path / "wiki" / "custom" / "wenn-etwas-nicht-geht.md").read_text(encoding="utf-8")
    assert "Im Keller" not in emergency and "Hier eintragen: Wo steht der Router" in emergency
    # „Später“ nach erledigter Einrichtung setzt den Zustand nicht zurück
    await manager.async_setup_assistant(audience="me", skip=True)
    assert manager.hist["setup"] == "done"


def test_emergency_section_helpers_keep_custom_sections():
    from custom_components.ha_auto_wiki.setup_wizard import apply_emergency_answers, emergency_sections, template_questions

    q = template_questions("## A\n\nHier eintragen: Frage A?\n\n## B\n\nHier eintragen: Frage B?\n")
    body = "_Intro_\n\n## A\n\nHier eintragen: Frage A?\n\n## Eigenes\n\nMein Text.\n\n## B\n\nSchon ausgefüllt.\n"
    secs = emergency_sections(body, q)
    assert [(s["heading"], s["answer"]) for s in secs] == [("A", ""), ("B", "Schon ausgefüllt.")]
    out = apply_emergency_answers(body, {"A": "Antwort A", "B": "Neu B", "Fehlt": "x"}, q)
    assert out == "_Intro_\n\n## A\n\nAntwort A\n\n## Eigenes\n\nMein Text.\n\n## B\n\nNeu B\n"
    assert apply_emergency_answers(out, {"A": "Antwort A", "B": "Neu B"}, q) == out


async def test_secrets_file_is_not_opened_when_switch_is_off(hass, tmp_path):
    from unittest.mock import patch

    from .test_notes import _rebuilt

    manager = await _rebuilt(hass, tmp_path)
    manager.read_secrets = False
    with patch("custom_components.ha_auto_wiki.manager.load_secret_values") as loader:
        assert await manager._load_secrets() == set()
        loader.assert_not_called()
    manager.read_secrets = True
    with patch("custom_components.ha_auto_wiki.manager.load_secret_values", return_value={"geheim123"}) as loader:
        assert await manager._load_secrets() == {"geheim123"}
        loader.assert_called_once()


def test_orphan_dates_survive_restart():
    """Ohne gespeichertes Fund-Datum würde das Löschen nach 30 Tagen nach jedem Neustart neu zu zählen beginnen."""
    from custom_components.ha_auto_wiki.manager import PERSISTED_STATE

    assert {"orphan_seen", "orphan_list"} <= set(PERSISTED_STATE)
