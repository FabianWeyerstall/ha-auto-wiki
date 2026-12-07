"""Themen-Landkarte und Tagesablauf."""

from __future__ import annotations

from custom_components.ha_auto_wiki.i18n import Translator
from custom_components.ha_auto_wiki.overview import condition_window, trigger_slots
from custom_components.ha_auto_wiki.renderer_markdown import MarkdownRenderer

from .mock_data import snapshot


def render(lang: str = "de"):
    snap = snapshot()
    snap.language = lang
    renderer = MarkdownRenderer(snap)
    pages = {p.path: p for p in renderer.render()}
    return renderer, pages


def test_overview_pages_exist_and_are_linked_from_home():
    _, pages = render()
    assert pages["overview/topics.md"].kind == "overview" and pages["overview/day.md"].kind == "overview"
    home = pages["index.md"].text
    assert "(overview/topics.md)" in home and "(overview/day.md)" in home


def test_topics_group_by_label_then_device_type_and_flag_uncertainty():
    renderer, pages = render()
    text = pages["overview/topics.md"].text
    topics = {t.name: t for t in renderer.system_map.topics}
    assert topics["BBQ"].confidence == "high" and topics["BBQ"].origin == "label"
    # Garraum-Wächter hat kein Label, beobachtet aber BBQ-Entitäten: vermutet beim BBQ-Thema
    garraum = "automations/1700000000001.md"
    assert garraum in topics["BBQ"].guessed
    assert "(vermutet, weil sie überwiegend Geräte dieses Themas beobachtet)" in text
    assert topics["Licht"].confidence == "medium" and topics["Sonstiges"].confidence == "low"
    assert "Wie sicher ist diese Gruppierung?" in text and "● über Label (sicher)" in text
    # jede Automation steht in genau einem Thema
    paths = [a.path for t in renderer.system_map.topics for a in t.items]
    assert len(paths) == len(set(paths)) == 11


def test_graph_structure_is_ready_for_a_diagram():
    renderer, _ = render()
    graph = renderer.system_map.to_graph()
    kinds = {n["kind"] for n in graph["nodes"]}
    assert {"topic", "automation", "script", "dashboard", "area", "helper"} <= kinds
    ids = {n["id"] for n in graph["nodes"]}
    assert all(e["source"] in ids and e["target"] in ids for e in graph["edges"])


def test_day_schedule_phases():
    _, pages = render()
    day = pages["overview/day.md"].text
    morning = day.split("## Morgens")[1].split("## ")[0]
    assert "60 Min. nach Sonnenaufgang" in morning and "Urlaub" in morning
    evening = day.split("## Abends")[1].split("## ")[0]
    assert "30 Min. vor Sonnenuntergang" in evening
    # Bewegungslicht mit Bedingung „nach Sonnenuntergang, vor Sonnenaufgang“ landet nachts, als Ereignis
    night = day.split("## Nachts")[1].split("## ")[0]
    assert "bei Ereignis" in night and "Flurlicht" in night
    assert "## Jederzeit, wenn etwas passiert" in day and "**BBQ:**" in day


def test_overview_in_english():
    _, pages = render("en")
    assert "## Morning" in pages["overview/day.md"].text and "## Topics" in pages["overview/topics.md"].text


def test_trigger_and_condition_helpers():
    t = Translator("de")
    name = lambda e: e  # noqa: E731
    assert trigger_slots({"trigger": "time", "at": "06:30:00"}, t, name)[0].phase == "morning"
    assert trigger_slots({"trigger": "time", "at": "23:15"}, t, name)[0].phase == "night"
    assert trigger_slots({"trigger": "time", "at": "input_datetime.wecker"}, t, name)[0].phase == "variable"
    assert trigger_slots({"trigger": "sun", "event": "sunset", "offset": "-00:30:00"}, t, name)[0].label == "30 Min. vor Sonnenuntergang"
    assert trigger_slots({"trigger": "state", "entity_id": "person.fabian", "to": "home"}, t, name)[0].phase == "presence"
    assert trigger_slots({"trigger": "state", "entity_id": "sensor.x"}, t, name)[0].phase == "reactive"
    assert condition_window([{"condition": "time", "after": "22:00:00", "before": "06:00:00"}]) == "night"
    assert condition_window([{"condition": "sun", "after": "sunset"}]) == "evening"
    assert condition_window([{"condition": "state", "entity_id": "x", "state": "on"}]) is None


def test_big_picture_page():
    renderer, pages = render()
    text = pages["overview/big-picture.md"].text
    assert "## Idee und Vision" in text and "Das System in Zahlen" in text
    assert "**14** Geräte" in text and "**10** Automationen (8 davon eingeschaltet)" in text
    for part in ("## Was das System für die Bewohner erledigt", "## Die Hauptbausteine", "## So bedienst du es", "## Was es zum Laufen braucht"):
        assert part in text
    assert "(../overview/topics.md#bbq)" in text and "Eigene Themen und Hobbys" in text
    assert "{{AI}}" not in text and "Beteiligte" not in text
    assert "(overview/big-picture.md)" in pages["index.md"].text
    en = render("en")[1]["overview/big-picture.md"].text
    assert "## Idea and vision" in en and "The system in numbers" in en


def test_big_picture_vision_is_kept_and_ai_allowed(tmp_path):
    from custom_components.ha_auto_wiki.i18n import TEXTS
    from custom_components.ha_auto_wiki.storage import write_pages

    _, pages = render()
    placeholders = tuple(TEXTS[lang]["notes_placeholder"] for lang in TEXTS)
    vision = tuple(TEXTS[lang]["ov_vision_placeholder"] for lang in TEXTS)
    texts = {p: pg.text for p, pg in pages.items()}
    write_pages(str(tmp_path), texts, placeholders, vision)
    target = tmp_path / "overview" / "big-picture.md"
    edited = target.read_text(encoding="utf-8").replace(vision[0], "Wir wollen abends nichts mehr von Hand schalten.")
    target.write_text(edited, encoding="utf-8")
    write_pages(str(tmp_path), texts, placeholders, vision)
    again = target.read_text(encoding="utf-8")
    assert "Wir wollen abends nichts mehr von Hand schalten." in again and vision[0] not in again
    # auch nach Sprachwechsel bleibt der Text
    en_texts = {p: pg.text for p, pg in render("en")[1].items()}
    write_pages(str(tmp_path), en_texts, placeholders, vision)
    assert "Wir wollen abends nichts mehr von Hand schalten." in target.read_text(encoding="utf-8")
    assert "## Idea and vision" in target.read_text(encoding="utf-8")


def test_big_picture_gets_ai_input_with_facts():
    snap = snapshot()
    renderer = MarkdownRenderer(snap, ai_lookup=lambda item: ("Dieses Zuhause hilft beim Grillen.", "Claude", "2026-12-07") if item.kind == "overview" else None)
    pages = {p.path: p for p in renderer.render()}
    text = pages["overview/big-picture.md"].text
    assert "## KI-Erklärung" in text and "Dieses Zuhause hilft beim Grillen." in text and "KI-generiert (Claude" in text
    inputs = [i for i in renderer.ai_inputs if i.kind == "overview"]
    assert len(inputs) == 1 and "BBQ" in inputs[0].yaml and "Geräte: 14" in inputs[0].yaml


def test_graph_has_devices_and_loose_devices():
    renderer, _ = render()
    graph = renderer.system_map.to_graph()
    devices = {n["title"] for n in graph["nodes"] if n["kind"] == "device"}
    assert "Grillthermometer" in devices and "Bewegungsmelder Flur" in devices
    ids = {n["id"] for n in graph["nodes"]}
    assert all(e["source"] in ids and e["target"] in ids for e in graph["edges"])
    assert any(e["rel"] == "uses" and e["target"] == "device:Grillthermometer" for e in graph["edges"])


def test_unlabeled_items_listed_with_suggestion_and_hint():
    renderer, pages = render()
    unl = renderer.system_map.unlabeled
    assert unl and all(u["entity_id"] and u["ha_url"].startswith("/config/") for u in unl)
    garraum = next(u for u in unl if u["path"] == "automations/1700000000001.md")
    assert garraum["suggestion"] == "BBQ" and garraum["label_exists"] and garraum["basis"] == "entities"
    text = pages["overview/topics.md"].text
    assert "## Ohne Label" in text and "Vorschlag: Label „BBQ“" in text and "(/config/labels/dashboard)" in text


def test_addons_listed_in_big_picture_when_detected():
    from custom_components.ha_auto_wiki.model import DeviceInfo

    snap = snapshot()
    snap.devices["a1"] = DeviceInfo("a1", "Mosquitto broker", None, "Home Assistant Community Add-ons", "Home Assistant Add-on", ["hassio"])
    pages = {p.path: p for p in MarkdownRenderer(snap).render()}
    text = pages["overview/big-picture.md"].text
    assert "Mosquitto broker" in text and "Add-ons" in text or "Zusatzprogramme" in text
    other = {p.path: p for p in MarkdownRenderer(snapshot()).render()}["overview/big-picture.md"].text
    assert "Mosquitto broker" not in other


def test_troubleshooting_section_only_uses_known_facts():
    for lang in ("de", "en"):
        _, pages = render(lang)
        autos = [p for p in pages.values() if p.kind == "automation"]
        assert autos
        for p in autos:
            assert "/config/automation/trace/" in p.text or "/config/automation/dashboard" not in p.text
        text = autos[0].text
        marker = "## Wenn es nicht klappt" if lang == "de" else "## If it does not work"
        assert marker in text
        section = text.split(marker, 1)[1].split("\n## ", 1)[0]
        assert "1." in section and "2." in section
        scripts = [p for p in pages.values() if p.kind == "script"]
        if scripts:
            assert "/config/script/trace/" in scripts[0].text
