"""Klartext für Auslöser, Bedingungen und Aktionen."""

from custom_components.ha_auto_wiki.explain import Explainer
from custom_components.ha_auto_wiki.i18n import TEXTS, Translator

from .mock_data import bbq_automations, entities, other_automations

ENTS = entities()


def name(eid: str) -> str:
    return ENTS[eid].name if eid in ENTS else eid


def ex(lang: str = "de") -> Explainer:
    return Explainer(Translator(lang), name)


def test_language_tables_have_same_keys():
    assert set(TEXTS["de"]) == set(TEXTS["en"])


def test_numeric_state_with_helper_threshold_and_for():
    text = ex().trigger({"trigger": "numeric_state", "entity_id": "sensor.grill_fuehler_1",
                         "above": "input_number.bbq_ziel_1", "for": {"seconds": 30}})
    assert text == "wenn **Grill Fühler 1** über **Zieltemperatur Fühler 1** steigt und das für 30 Sek."


def test_legacy_platform_syntax_and_trigger_id():
    text = ex().trigger({"platform": "state", "entity_id": ["binary_sensor.bewegung_flur"], "from": "off", "to": "on", "id": "an"})
    assert text == "wenn **Bewegung Flur** von „off“ zu „on“ wechselt [Kennung: an]"


def test_triggers_english():
    e = ex("en")
    assert e.trigger({"trigger": "sun", "event": "sunset", "offset": "-00:30:00"}) == "at sunset (offset -00:30:00)"
    assert e.trigger({"trigger": "time", "at": "07:30:00"}) == "at 07:30:00"
    assert e.trigger({"trigger": "homeassistant", "event": "start"}) == "when Home Assistant starts"


def test_webhook_id_is_never_shown():
    text = ex().trigger({"trigger": "webhook", "webhook_id": "super-geheimer-webhook-123"})
    assert "super-geheimer" not in text


def test_durations():
    e = ex()
    assert e.duration("00:05:00") == "5 Min."
    assert e.duration({"hours": 1, "minutes": 30}) == "1 Std. 30 Min."
    assert e.duration(90) == "1 Min. 30 Sek."
    assert ex("en").duration("01:00:05") == "1 h 5 s"


def test_conditions():
    e = ex()
    assert e.condition({"condition": "sun", "after": "sunset", "before": "sunrise"}) == "Sonnenstand: nach Sonnenuntergang und vor Sonnenaufgang"
    assert e.condition({"condition": "time", "weekday": ["sat", "sun"]}) == "es ist Samstag oder Sonntag"
    assert e.condition("{{ now().hour > 6 }}") == "die Formel ist wahr: `{{ now().hour > 6 }}`"
    assert e.condition({"condition": "or", "conditions": [
        {"condition": "state", "entity_id": "person.fabian", "state": "home"},
        {"condition": "trigger", "id": "x"},
    ]}) == "mindestens eins davon: **Fabian** ist „home“; der Auslöser war „x“"


def test_service_calls():
    e = ex()
    assert e.service_call("light.turn_on", {"target": {"entity_id": "light.flur"}, "data": {"brightness_pct": 30}}) == \
        "schalte **Flur Licht** ein (Helligkeit 30 %)"
    assert e.service_call("climate.set_temperature", {"target": {"entity_id": "climate.wohnzimmer"}, "data": {"temperature": 21.5}}) == \
        "stelle **Heizung Wohnzimmer** auf 21.5 °C"
    assert e.service_call("script.bbq_alarm_quittieren", {}) == "starte das Skript **BBQ Alarm quittieren**"
    assert e.service_call("notify.mobile_app_pixel", {"data": {"message": "Hallo"}}) == \
        "sende eine Benachrichtigung über „notify.mobile_app_pixel“: „Hallo“"
    assert e.service_call("input_boolean.turn_off", {"target": {"entity_id": ["input_boolean.bbq_alarm_1", "input_boolean.bbq_alarm_2"]}}) == \
        "schalte **Alarm Fühler 1** und **Alarm Fühler 2** aus"
    assert e.service_call("rest_command.garage", {}) == "führe „rest_command.garage“ aus"


def test_nested_actions_choose_if_wait():
    garraum = next(a for a in bbq_automations() if a.key == "1700000000001")
    lines = ex().actions(garraum.config["actions"])
    texts = [f"{d}:{t}" for d, t in lines]
    assert texts[0] == "0:Fallunterscheidung:"
    assert "1:Fall 1, falls gilt: der Auslöser war „zu_heiss“" in texts
    assert "1:sonst" in texts
    assert any(t.startswith("0:falls gilt: **Sonne** ist „below_horizon“") for t in texts)
    assert "2:schalte **Terrassenlicht** ein (Helligkeit 60 %)" in texts
    assert texts[-1].startswith("0:warte bis die Formel wahr ist") and "(höchstens 10 Min.)" in texts[-1]


def test_summary_sentence():
    flur = other_automations()[0]
    summary = ex().summary(flur.config)
    assert summary == (
        "Wenn **Bewegung Flur** zu „on“ wechselt, sofern Sonnenstand: nach Sonnenuntergang und vor Sonnenaufgang, "
        "dann: schalte **Flur Licht** ein (Helligkeit 30 %), warte 2 Min. und schalte **Flur Licht** aus."
    )
    assert ex("en").summary(flur.config).startswith("When **Bewegung Flur** changes to “on”, provided that")


def test_script_sequence_summary_has_no_trigger_part():
    from .mock_data import scripts

    summary = ex().summary(scripts()[0].config)
    assert summary.startswith("Schalte **Alarm Fühler 1**")
    assert "starte den Timer **Ruhezeit Fleisch** (10 Min.)" in summary
