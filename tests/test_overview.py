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
