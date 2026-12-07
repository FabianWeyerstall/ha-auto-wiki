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
    assert text == "wenn **Grill Fühler 1** über **Zieltemperatur Fühler 1** steigt und das für 30 Sekunden"


def test_legacy_platform_syntax_and_trigger_id():
    text = ex().trigger({"platform": "state", "entity_id": ["binary_sensor.bewegung_flur"], "from": "off", "to": "on", "id": "an"})
    assert text == "wenn **Bewegung Flur** von „aus“ zu „an“ wechselt [Kennung: an]"


def test_triggers_english():
    e = ex("en")
    assert e.trigger({"trigger": "sun", "event": "sunset", "offset": "-00:30:00"}) == "30 minutes before sunset"
    assert e.trigger({"trigger": "time", "at": "07:30:00"}) == "at 07:30"
    assert ex().trigger({"trigger": "sun", "event": "sunrise", "offset": "01:00:00"}) == "1 Stunde nach Sonnenaufgang"
    assert ex().trigger({"trigger": "time", "at": "07:30:00"}) == "um 07:30 Uhr"
    assert e.trigger({"trigger": "homeassistant", "event": "start"}) == "when Home Assistant starts"


def test_webhook_id_is_never_shown():
    text = ex().trigger({"trigger": "webhook", "webhook_id": "super-geheimer-webhook-123"})
    assert "super-geheimer" not in text


def test_durations():
    e = ex()
    assert e.duration("00:05:00") == "5 Minuten"
    assert e.duration({"hours": 1, "minutes": 30}) == "1 Stunde 30 Minuten"
    assert e.duration(90) == "1 Minute 30 Sekunden"
    assert ex("en").duration("01:00:05") == "1 hour 5 seconds"


def test_conditions():
    e = ex()
    assert e.condition({"condition": "sun", "after": "sunset", "before": "sunrise"}) == "Sonnenstand: nach Sonnenuntergang und vor Sonnenaufgang"
    assert e.condition({"condition": "time", "weekday": ["sat", "sun"]}) == "es ist Samstag oder Sonntag"
    assert e.condition("{{ now().hour > 6 }}") == "die Formel ist wahr: `{{ now().hour > 6 }}`"
    assert e.condition({"condition": "or", "conditions": [
        {"condition": "state", "entity_id": "person.fabian", "state": "home"},
        {"condition": "trigger", "id": "x"},
    ]}) == "mindestens eins davon: **Fabian** ist „zuhause“; der Auslöser war „x“"


def test_service_calls():
    e = ex()
    assert e.service_call("light.turn_on", {"target": {"entity_id": "light.flur"}, "data": {"brightness_pct": 30}}) == \
        "schalte **Flur Licht** ein (Helligkeit 30 %)"
    assert e.service_call("climate.set_temperature", {"target": {"entity_id": "climate.wohnzimmer"}, "data": {"temperature": 21.5}}) == \
        "stelle **Heizung Wohnzimmer** auf 21.5 °C"
    assert e.service_call("script.bbq_alarm_quittieren", {}) == "starte das Skript **BBQ Alarm quittieren**"
    assert e.service_call("notify.mobile_app_pixel", {"data": {"message": "Hallo"}}) == \
        "sende eine Benachrichtigung an das Handy „pixel“: „Hallo“"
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
    assert any(t.startswith("0:falls gilt: **Sonne** ist „unter dem Horizont“") for t in texts)
    assert "2:schalte **Terrassenlicht** ein (Helligkeit 60 %)" in texts
    assert texts[-1] == "0:warte, bis **Grillthermometer online** ist „an“ (höchstens 10 Minuten)"


def test_summary_sentence():
    flur = other_automations()[0]
    summary = ex().summary(flur.config)
    assert summary == (
        "Wenn **Bewegung Flur** zu „an“ wechselt, sofern Sonnenstand: nach Sonnenuntergang und vor Sonnenaufgang, "
        "dann: schalte **Flur Licht** ein (Helligkeit 30 %), warte 2 Minuten und schalte **Flur Licht** aus."
    )
    assert ex("en").summary(flur.config).startswith("When **Bewegung Flur** changes to “on”, provided that")


def test_script_sequence_summary_has_no_trigger_part():
    from .mock_data import scripts

    summary = ex().summary(scripts()[0].config)
    assert summary.startswith("Schalte **4 Schalter-Helfer** aus")
    assert "starte den Timer **Ruhezeit Fleisch** (10 Minuten)" in summary


# ---- Regression: Jinja-Templates in Dauern/Schwellwerten (Fehler "could not convert string to float")
CYCLE_CONFIG = {
    "id": "zyklus",
    "alias": "Zyklus",
    "mode": "restart",
    "triggers": [
        {"trigger": "state", "entity_id": "binary_sensor.grill_online", "to": "on", "for": {"seconds": "{{ cycle1 | int }}"}},
        {"trigger": "numeric_state", "entity_id": "sensor.grill_garraum", "above": "{{ cycle1 | int }}"},
    ],
    "conditions": [{"condition": "state", "entity_id": "binary_sensor.grill_online", "state": "on", "for": {"minutes": "{{ m }}"}}],
    "actions": [
        {"delay": {"seconds": "{{ cycle1 | int }}"}},
        {"delay": "{{ cycle1 | int }}"},
        {"delay": {"hours": 1, "minutes": "{{ m }}"}},
        {"wait_template": "{{ true }}", "timeout": {"seconds": "{{ cycle1 | int }}"}},
        {"action": "timer.start", "target": {"entity_id": "timer.bbq_ruhezeit"}, "data": {"duration": "{{ cycle1 | int }}"}},
    ],
}


def test_template_durations_are_shown_as_templates_not_converted():
    e = ex()
    assert e.duration({"seconds": "{{ cycle1 | int }}"}) == "`{{ cycle1 | int }}` s"
    assert e.duration("{{ cycle1 | int }}") == "`{{ cycle1 | int }}`"
    assert e.duration({"hours": 1, "minutes": "{{ m }}"}) == "1 h `{{ m }}` min"
    assert e.duration({"hours": 1, "minutes": 30}) == "1 Stunde 30 Minuten"  # normale Werte unverändert
    assert e.trigger(CYCLE_CONFIG["triggers"][0]).endswith("für `{{ cycle1 | int }}` s") or "`{{ cycle1 | int }}` s" in e.trigger(CYCLE_CONFIG["triggers"][0])
    assert "`{{ cycle1 | int }}`" in e.trigger(CYCLE_CONFIG["triggers"][1])
    assert "`{{ cycle1 | int }}`" in e.summary(CYCLE_CONFIG)


def test_full_page_for_automation_with_template_durations():
    from custom_components.ha_auto_wiki.renderer_markdown import MarkdownRenderer
    from custom_components.ha_auto_wiki.model import ScriptLike
    from .mock_data import snapshot

    snap = snapshot()
    snap.automations.append(ScriptLike("automation", "zyklus", "automation.zyklus", CYCLE_CONFIG, "on"))
    pages = {p.path: p.text for p in MarkdownRenderer(snap).render()}
    text = pages["automations/zyklus.md"]
    assert "`{{ cycle1 | int }}`" in text
    assert "⚠️" not in text  # kein Fehlerhinweis nötig


def test_one_broken_automation_never_breaks_the_run(monkeypatch):
    from custom_components.ha_auto_wiki import explain
    from custom_components.ha_auto_wiki.model import ScriptLike
    from custom_components.ha_auto_wiki.renderer_markdown import MarkdownRenderer
    from .mock_data import snapshot

    snap = snapshot()
    snap.automations.append(ScriptLike("automation", "kaputt", "automation.kaputt", {
        "alias": "Kaputt", "triggers": [{"trigger": "state", "entity_id": "light.flur", "to": "on"}],
        "actions": [{"action": "light.turn_on", "target": {"entity_id": "light.flur"}}],
    }, "on"))
    original = explain.Explainer.trigger

    def boom(self, trig):
        if isinstance(trig, dict) and trig.get("entity_id") == "light.flur":
            raise ValueError("kaputt!")
        return original(self, trig)

    monkeypatch.setattr(explain.Explainer, "trigger", boom)
    pages = {p.path: p.text for p in MarkdownRenderer(snap).render()}
    broken = pages["automations/kaputt.md"]
    assert "⚠️" in broken and "kaputt!" in broken
    assert "```yaml" in broken  # Konfiguration bleibt lesbar
    assert "automations/1700000000001.md" in pages  # alle anderen Seiten sind da
    assert "index.md" in pages and "[Kaputt]" in pages["automations/index.md"]


def test_page_level_failure_creates_fallback_page(monkeypatch):
    from custom_components.ha_auto_wiki import renderer_markdown as rm
    from .mock_data import snapshot

    def boom(self, a, dashboards, callers):
        if a.item.key == "1650000000000":
            raise RuntimeError("page boom")
        return real(self, a, dashboards, callers)

    real = rm.MarkdownRenderer.render_item
    monkeypatch.setattr(rm.MarkdownRenderer, "render_item", boom)
    pages = {p.path: p.text for p in rm.MarkdownRenderer(snapshot()).render()}
    assert "page boom" in pages["automations/1650000000000.md"]
    assert "automations/1650000000002.md" in pages


def test_simple_templates_become_sentences():
    e = ex()
    assert e.template_text("{{ is_state('light.flur', 'on') }}") == "**Flur Licht** ist „an“"
    assert e.template_text("{{ states('sensor.grill_garraum') | float(0) > 150 and not is_state('binary_sensor.grill_online','off') }}") == \
        "**Garraum-Temperatur** über 150 liegt und **Grillthermometer online** nicht „aus“ ist"
    assert e.template_text("{{ now().hour > 6 }}") is None
    assert e.trigger({"trigger": "template", "value_template": "{{ is_state('light.flur','on') }}"}) == "wenn wenn **Flur Licht** ist „an“".replace("wenn wenn", "wenn")
    assert e.condition({"condition": "template", "value_template": "{{ states('sensor.grill_garraum') | int < 90 }}"}) == "**Garraum-Temperatur** unter 90 liegt"
