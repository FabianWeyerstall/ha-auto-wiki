"""Eigenheiten-Scanner und Dashboard-Zuordnung (Grillthermometer)."""

from custom_components.ha_auto_wiki.dashboards import DashboardAnalyzer, dashboard_labels, match_items
from custom_components.ha_auto_wiki.i18n import Translator
from custom_components.ha_auto_wiki.quirks import collect_entities, scan_quirks

from .mock_data import bbq_automations, bbq_dashboard, entities, home_dashboard, other_automations, scripts

ENTS = entities()
T = Translator("de")


def name(eid: str) -> str:
    return ENTS[eid].name if eid in ENTS else eid


def test_collect_entities_includes_templates_thresholds_and_scripts():
    cfg = {
        "triggers": [{"trigger": "numeric_state", "entity_id": "sensor.a", "above": "input_number.limit"}],
        "actions": [
            {"action": "script.do_it"},
            {"action": "script.turn_on", "target": {"entity_id": "script.other"}},
            {"wait_template": "{{ is_state('binary_sensor.x', 'on') and states.sensor.y.state | float > 3 }}"},
            {"action": "notify.x", "data": {"message": "{{ trigger.to_state.state }}"}},
        ],
    }
    assert collect_entities(cfg) == {
        "sensor.a", "input_number.limit", "script.do_it", "script.other", "binary_sensor.x", "sensor.y",
    }


def test_quirks_garraum_waechter():
    garraum = next(a for a in bbq_automations() if a.key == "1700000000001")
    quirks = scan_quirks(garraum.config, T, name)
    joined = "\n".join(quirks)
    assert quirks[0].startswith("Startet bei erneutem Auslösen neu (Modus „restart“)")
    assert "Mehrere Auslöser" in joined and "zu_heiss, zu_kalt, offline" in joined
    assert "an 2 Stelle(n)" in joined
    assert "Warten auf Bedingung" in joined
    assert "eine Weile anhalten" in joined
    assert "Jinja2" in joined
    assert "Fehlertolerant" in joined


def test_quirks_helpers_and_disabled_state():
    bbq1 = bbq_automations()[0]
    quirks = scan_quirks(bbq1.config, T, name, state="off")
    joined = "\n".join(quirks)
    assert "Zieltemperatur Fühler 1 (`input_number.bbq_ziel_1`)" in joined
    assert "Alarm Fühler 1 (`input_boolean.bbq_alarm_1`)" in joined
    assert "aktuell ausgeschaltet" in joined


def test_queued_mode_with_max_in_english():
    quirks = scan_quirks({"mode": "queued", "max": 5, "actions": []}, Translator("en"), name)
    assert quirks[0] == "Queues up (mode “queued”): several triggers are handled one after another (at most 5)."


def test_dashboard_structure():
    d = bbq_dashboard()
    info = DashboardAnalyzer(T, name).analyze(d.url_path, d.title, d.config)
    assert [v.title for v in info.views] == ["Grill", "Einstellungen"]
    cards = info.views[0].cards
    stack = cards[0]
    assert stack.type == "vertical-stack" and stack.depth == 0
    assert stack.visibility == ["**Grill Fühler 1** im Bereich -20–…"]
    assert cards[1].type == "custom:mushroom-entity-card" and cards[1].depth == 1
    button = next(c for c in cards if c.type == "button")
    assert button.actions == [
        "Tippen: führt „script.bbq_alarm_quittieren“ aus",
        "Gedrückt halten: wechselt zu „/dashboard-bbq/einstellungen“",
    ]
    cond = next(c for c in cards if c.type == "conditional")
    assert cond.visibility == ["**Grillthermometer online** ist „off“"]
    for n in (1, 2, 3, 4):
        assert f"sensor.grill_fuehler_{n}" in info.entities
        assert f"input_number.bbq_ziel_{n}" in info.entities
    assert "script.bbq_alarm_quittieren" in info.entities


def _candidates():
    items = bbq_automations() + other_automations() + scripts()
    return [(i.kind, i.key, collect_entities(i.config), i.labels) for i in items]


def test_bbq_dashboard_matches_all_bbq_items_and_nothing_else():
    d = bbq_dashboard()
    info = DashboardAnalyzer(T, name).analyze(d.url_path, d.title, d.config)
    labels = dashboard_labels(info, {e: i.labels for e, i in ENTS.items()}, ["BBQ", "Urlaub"])
    assert labels == ["BBQ"]
    matches = match_items(info, _candidates(), labels)
    keys = {m.key for m in matches}
    assert keys == {
        "bbq_ziel_erreicht_1", "bbq_ziel_erreicht_2", "bbq_ziel_erreicht_3", "bbq_ziel_erreicht_4",
        "1700000000001",  # ohne Label, aber gemeinsame Entitäten
        "bbq_ruhezeit_ende",
        "bbq_alarm_quittieren",
    }
    garraum = next(m for m in matches if m.key == "1700000000001")
    assert garraum.labels == []
    assert "sensor.grill_garraum" in garraum.shared


def test_sun_and_person_alone_do_not_create_a_match():
    d = home_dashboard()
    info = DashboardAnalyzer(T, name).analyze(d.url_path, d.title, d.config)
    matches = match_items(info, _candidates(), [])
    keys = {m.key for m in matches}
    assert keys == {"1650000000002"}  # Wohnzimmer: Licht + Heizung
    # Garraum-Wächter nutzt sun.sun, das reicht nicht für eine Zuordnung
    assert "1700000000001" not in keys
