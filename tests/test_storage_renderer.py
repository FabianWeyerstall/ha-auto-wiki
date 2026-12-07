"""Seiten erzeugen, Notizen erhalten, Geheimnisse schwärzen."""

from pathlib import Path

from custom_components.ha_auto_wiki.const import GENERATED_MARKER
from custom_components.ha_auto_wiki.i18n import TEXTS
from custom_components.ha_auto_wiki.renderer_markdown import MarkdownRenderer, slugify
from custom_components.ha_auto_wiki.storage import (
    Redactor,
    load_secret_values,
    merge_notes,
    write_pages,
)

from .mock_data import snapshot

PLACEHOLDERS = tuple(TEXTS[lang]["notes_placeholder"] for lang in TEXTS)


def pages(lang="de"):
    return {p.path: p for p in MarkdownRenderer(snapshot(lang)).render()}


def test_expected_pages_exist():
    result = pages()
    for path in (
        "index.md",
        "automations/index.md",
        "automations/bbq-ziel-erreicht-1.md",
        "automations/1700000000001.md",
        "scripts/bbq-alarm-quittieren.md",
        "dashboards/dashboard-bbq.md",
        "dashboards/lovelace.md",
        "areas/terrasse.md",
        "areas/kueche.md",
        "integrations/esphome.md",
        "projects/bbq.md",
    ):
        assert path in result, path


def test_automation_page_content():
    text = pages()["automations/1700000000001.md"].text
    assert text.startswith("[← Startseite](../index.md)")
    assert "# BBQ Garraum-Wächter" in text
    assert "Warnt, wenn der Garraum zu heiß" in text
    assert "## Kurz gesagt" in text
    assert "- wenn **Garraum-Temperatur** unter 90 fällt und das für 5 Minuten [Kennung: zu_kalt]" in text
    assert "## Eigenheiten" in text
    assert "[BBQ Grill](../dashboards/dashboard-bbq.md)" in text
    assert "| Garraum-Temperatur | `sensor.grill_garraum` | Terrasse | esphome |" in text
    assert "```yaml" in text
    assert text.rstrip().endswith(TEXTS["de"]["notes_placeholder"])


def test_dashboard_page_lists_automations_with_reasons():
    text = pages()["dashboards/dashboard-bbq.md"].text
    assert "[BBQ: Fühler 1 Ziel erreicht](../automations/bbq-ziel-erreicht-1.md) – Label „BBQ“" in text
    assert "[BBQ Garraum-Wächter](../automations/1700000000001.md) – gemeinsame Entitäten:" in text
    assert "[BBQ Alarm quittieren](../scripts/bbq-alarm-quittieren.md)" in text
    assert "Flurlicht" not in text


def test_script_page_shows_fields_and_callers():
    text = pages()["scripts/bbq-alarm-quittieren.md"].text
    assert "## Übergabeparameter" in text
    assert "Ruhezeit – Minuten bis zum Anschneiden (`ruhezeit`)" in text


def test_project_page_for_label():
    text = pages()["projects/bbq.md"].text
    assert "BBQ Ruhezeit vorbei" in text
    # Garraum-Wächter hat kein Label, arbeitet aber mit BBQ-Entitäten
    assert "## Zugehörige Automationen" in text
    assert "BBQ Garraum-Wächter" in text.split("## Zugehörige Automationen")[1]


def test_english_rendering():
    result = pages("en")
    text = result["automations/1650000000000.md"].text
    assert "## In short" in text
    assert "Restarts when triggered again" in text
    assert "## Notes" in text


def test_slugify():
    assert slugify("Küche & Flur") == "kueche-flur"
    assert slugify("1700000000001") == "1700000000001"


def test_merge_notes_keeps_manual_section():
    old = "# Alt\n\n## Notizen\n\nDer Fühler 3 ist defekt, nicht benutzen!\n"
    new = "# Neu\n\nInhalt\n\n## Notizen\n\n" + PLACEHOLDERS[0] + "\n"
    merged = merge_notes(new, old, PLACEHOLDERS[0])
    assert merged.startswith("# Neu")
    assert "Der Fühler 3 ist defekt" in merged
    assert PLACEHOLDERS[0] not in merged


def test_notes_survive_regeneration_and_language_switch(tmp_path: Path):
    de = {p.path: p.text for p in MarkdownRenderer(snapshot("de")).render()}
    write_pages(str(tmp_path), de, PLACEHOLDERS)
    page = tmp_path / "automations" / "1700000000001.md"
    assert page.read_text(encoding="utf-8").startswith(GENERATED_MARKER)
    page.write_text(page.read_text(encoding="utf-8").replace(PLACEHOLDERS[0], "Kohle immer links stapeln."), encoding="utf-8")

    en = {p.path: p.text for p in MarkdownRenderer(snapshot("en")).render()}
    result = write_pages(str(tmp_path), en, PLACEHOLDERS)
    text = page.read_text(encoding="utf-8")
    assert "## In short" in text
    assert "Kohle immer links stapeln." in text
    assert result.unchanged == 0

    again = write_pages(str(tmp_path), en, PLACEHOLDERS)
    assert again.written == 0 and again.unchanged == len(en)


def test_foreign_files_are_never_touched(tmp_path: Path):
    (tmp_path / "automations").mkdir()
    foreign = tmp_path / "automations" / "1700000000001.md"
    foreign.write_text("Meine eigene Datei", encoding="utf-8")
    other = tmp_path / "eigene-notizen.md"
    other.write_text("privat", encoding="utf-8")
    result = write_pages(str(tmp_path), {p.path: p.text for p in MarkdownRenderer(snapshot()).render()}, PLACEHOLDERS)
    assert foreign.read_text(encoding="utf-8") == "Meine eigene Datei"
    assert other.read_text(encoding="utf-8") == "privat"
    assert "automations/1700000000001.md" in result.skipped_foreign


def test_stale_pages_removed_or_kept_when_they_have_notes(tmp_path: Path):
    snap = snapshot()
    write_pages(str(tmp_path), {p.path: p.text for p in MarkdownRenderer(snap).render()}, PLACEHOLDERS)
    with_notes = tmp_path / "automations" / "1650000000002.md"
    with_notes.write_text(with_notes.read_text(encoding="utf-8").replace(PLACEHOLDERS[0], "Wichtig!"), encoding="utf-8")

    snap.automations = [a for a in snap.automations if a.key not in ("1650000000002", "1650000000000")]
    result = write_pages(str(tmp_path), {p.path: p.text for p in MarkdownRenderer(snap).render()}, PLACEHOLDERS)
    assert not (tmp_path / "automations" / "1650000000000.md").exists()
    assert not with_notes.exists()
    assert (tmp_path / "_verwaist" / "automations" / "1650000000002.md").exists()
    assert result.orphaned == ["automations/1650000000002.md"]


def test_secrets_never_reach_the_wiki(tmp_path: Path):
    (tmp_path / "secrets.yaml").write_text(
        "garage_pw: Sommer2026!\nhook: super-geheimer-webhook-123\nport: 8123\nshort: ab\nincl: !include other.yaml\n",
        encoding="utf-8",
    )
    secrets = load_secret_values(str(tmp_path))
    assert secrets == {"Sommer2026!", "super-geheimer-webhook-123", "8123"}
    redactor = Redactor(secrets)
    text = pages()["automations/1650000000003.md"].text
    assert "super-geheimer-webhook-123" in text  # roh in der YAML …
    clean = redactor.redact(text)
    assert "super-geheimer-webhook-123" not in clean
    assert "Sommer2026!" not in clean


def test_sensitive_keys_redacted_even_without_secrets_yaml():
    clean = Redactor(set()).redact(pages()["automations/1650000000003.md"].text)
    assert "Sommer2026!" not in clean
    assert "super-geheimer-webhook-123" not in clean
    assert "password: ***" in clean


# ---- Feedback: Geräte-Aktionen lesbar, gruppiert, Zweck abgeleitet
import re  # noqa: E402

HASH = re.compile(r"\b[0-9a-f]{32}\b")


def test_device_actions_are_resolved_grouped_and_hash_free():
    text = pages()["automations/1700000000099.md"].text
    body = text.split("<details>")[0]
    assert not HASH.search(body), HASH.search(body)
    assert "Geräte-Aktion" not in body
    # Kurz gesagt: gruppiert statt aufgezählt
    assert "1 Stunde nach Sonnenaufgang, dann: öffne **12 Rollläden/Abdeckungen** ganz." in body
    assert "Versatz" not in body
    # Ablauf: eine Zeile mit allen Namen
    assert "- öffne **12 Rollläden/Abdeckungen** ganz: Rollladen Wohnzimmer 0, Rollladen Küche 1," in body


def test_derived_purpose_and_affected_by_room():
    body = pages()["automations/1700000000099.md"].text
    assert "Steuert 12 Rollläden/Abdeckungen." in body
    assert "Sie läuft zeitgesteuert." in body
    assert "Betroffen: Bad, Büro, Küche, Schlafzimmer" in body
    assert "Gehört zum Projekt „Rolladen“." in body
    assert "Automatisch abgeleitet" in body
    assert "## Was wird beeinflusst?" in body
    assert "- **Wohnzimmer:** Rollladen Wohnzimmer 0," in body
    # Entitäten-Tabelle zeigt die aufgelösten Rollläden
    assert "`cover.rollladen_3`" in body


def test_explicit_description_is_kept_and_purpose_added():
    text = pages()["automations/1700000000001.md"].text
    purpose = text.split("## Zweck")[1].split("## Kurz gesagt")[0]
    assert "Warnt, wenn der Garraum zu heiß" in purpose
    assert "Automatisch abgeleitet" not in purpose
    assert "Sie reagiert auf Zustände von Sensoren oder Geräten." in purpose
    assert "wenn **Garraum-Temperatur**" not in purpose  # Auslöser stehen nur unter „Wann läuft sie?“


def test_unresolvable_ids_never_appear_as_hashes():
    from custom_components.ha_auto_wiki.model import ScriptLike

    snap = snapshot()
    snap.automations.append(ScriptLike("automation", "geloescht", "automation.geloescht", {
        "alias": "Gelöschtes Gerät",
        "triggers": [{"trigger": "device", "device_id": "f" * 32, "domain": "binary_sensor", "entity_id": "e" * 32, "type": "motion"}],
        "conditions": [{"condition": "device", "device_id": "f" * 32, "domain": "cover", "entity_id": "e" * 32, "type": "is_open"}],
        "actions": [{"type": "set_position", "device_id": "f" * 32, "entity_id": "e" * 32, "domain": "cover", "position": 40},
                    {"type": "weird_thing", "device_id": "f" * 32, "domain": "foo"}],
    }, "on"))
    body = {p.path: p.text for p in MarkdownRenderer(snap).render()}["automations/geloescht.md"].split("<details>")[0]
    assert not HASH.search(body)
    assert "wenn **eine unbekannte Entität** Bewegung erkennt" in body
    assert "**eine unbekannte Entität** ist offen" in body
    assert "fahre **eine unbekannte Entität** auf 40 % Öffnung" in body
    assert "führe „weird thing“ aus bei **ein unbekanntes Gerät**" in body
    assert "⚠️" not in body


def test_device_trigger_and_actions_english():
    text = pages("en")["automations/1700000000099.md"].text
    assert "1 hour after sunrise, then: open **12 covers/blinds** fully." in text
    assert "Controls 12 covers/blinds." in text
    assert "## What does it affect?" in text


def test_service_calls_on_many_entities_are_grouped():
    from custom_components.ha_auto_wiki.explain import Explainer
    from custom_components.ha_auto_wiki.i18n import Translator

    ex = Explainer(Translator("de"), lambda e: e.split(".")[1].upper())
    steps = [{"action": "light.turn_off", "target": {"entity_id": f"light.l{i}"}} for i in range(5)]
    steps.insert(2, {"action": "light.turn_off", "target": {"entity_id": "light.x"}, "alias": "anders"})
    lines = ex.actions(steps)
    assert [text for _, text in lines] == [
        "schalte **2 Lichter** (L0, L1) aus".replace("**2 Lichter** (L0, L1)", "**L0** und **L1**"),
        "anders: schalte **X** aus",
        "schalte **3 Lichter** (L2, L3, L4) aus".replace("**3 Lichter** (L2, L3, L4)", "**L2**, **L3** und **L4**"),
    ]


# ---- Iteration 3: Erzählung, Muster, Glossar, Zusammenhänge, Systemgeschichte
ENTITY_ID = re.compile(r"\b(?:sensor|binary_sensor|light|switch|cover|climate|input_boolean|input_number|input_select|script|automation|media_player|person|sun|timer|scene)\.[a-z0-9_]+\b")


def prose(text: str) -> str:
    """Seitentext ohne technischen Abschnitt, YAML und Code-Spans."""
    text = text.split("## Technische Details")[0].split("## Technical details")[0]
    text = re.sub(r"\]\([^)]*\)", "]", text)  # Link-Ziele sind Dateipfade
    return re.sub(r"`[^`]*`", "", text)


def test_no_entity_ids_in_prose_on_any_page():
    for path, page in pages().items():
        found = ENTITY_ID.findall(prose(page.text))
        assert not found, f"{path}: {found}"


def test_technical_section_holds_ids():
    text = pages()["automations/1700000000001.md"].text
    tech = text.split("## Technische Details")[1]
    assert "`automation.bbq_garraum_waechter`" in tech and "`sensor.grill_garraum`" in tech and "```yaml" in tech


def test_narrative_flow_for_branching_automation():
    text = pages()["automations/1700000000001.md"].text
    assert "## So läuft es ab" in text
    assert "Sie hat 3 verschiedene Auslöser:" not in text  # steht schon unter „Wann läuft sie?“
    flow = text.split("## So läuft es ab")[1].split("##")[0]
    assert "Sie startet" not in flow and "verschiedene Auslöser" not in flow
    assert "Als Erstes unterscheidet sie die Fälle: falls gilt: der Auslöser war „zu_heiss“, dann sendet sie eine Benachrichtigung an das Handy „pixel“" in text
    assert "in allen anderen Fällen sendet sie eine Benachrichtigung an die Oberfläche von Home Assistant" in text
    assert "Danach prüft sie: falls gilt: **Sonne** ist „unter dem Horizont“, dann schaltet sie **Terrassenlicht** ein" in text
    assert "Zum Schluss wartet sie, bis **Grillthermometer online** ist „an“ (höchstens 10 Minuten)." in text


def test_narrative_english_and_script():
    from custom_components.ha_auto_wiki.explain import Explainer
    from custom_components.ha_auto_wiki.i18n import Translator
    from custom_components.ha_auto_wiki.narrative import Narrator

    snap = snapshot()
    flur = next(a for a in snap.automations if a.key == "1650000000000")
    tr = Translator("en")
    nar = Narrator(Explainer(tr, snap.name), "automation")
    text = " ".join(nar.narrate(flur.config, "automation"))
    assert "It starts when **Bewegung Flur** changes to “on”." in text
    assert "First, it turns on **Flur Licht** (brightness 30 %). Then it waits 2 minutes. Finally, it turns off **Flur Licht**." in text
    # einfache Automation: kein doppelter Abschnitt „So läuft es ab“, nur „Kurz gesagt“ + Listen
    en = pages("en")["automations/1650000000000.md"].text
    assert "## How it plays out" not in en and "## In short" in en and "## What happens then?" in en
    assert "## So läuft es ab" not in pages()["scripts/bbq-alarm-quittieren.md"].text


def test_patterns_are_recognised():
    from custom_components.ha_auto_wiki.patterns import detect

    ents = {e: i.name for e, i in snapshot().entities.items()}
    name = lambda e: ents.get(e, e)  # noqa: E731
    by_key = {a.key: a for a in snapshot().automations}
    assert detect(by_key["bbq_ziel_erreicht_1"].config, "automation", "", [], name, {"media_player"}) == ["threshold_alert"]
    assert detect(by_key["1650000000000"].config, "automation", "Flurlicht", [], name, {"light"}) == ["motion_light_delay"]
    assert detect(by_key["1650000000002"].config, "automation", "", [], name, {"light", "climate"}) == ["schedule"]
    assert detect(by_key["bbq_ruhezeit_ende"].config, "automation", "", [], name, set()) == ["timer_end"]
    assert detect(by_key["1700000000099"].config, "automation", "1. Urlaub Alle Fenster", ["Urlaub"], name, {"cover"}) == ["presence_sim", "cover_sun"] or \
        detect(by_key["1700000000099"].config, "automation", "1. Urlaub Alle Fenster", ["Urlaub"], name, {"cover"})[0] == "presence_sim"
    remote = {"mode": "single", "triggers": [{"trigger": "event", "event_type": "zha_event", "id": "an"}, {"trigger": "event", "event_type": "zha_event", "id": "aus"}],
              "actions": [{"choose": [{"conditions": [{"condition": "trigger", "id": "an"}], "sequence": []}]}]}
    assert detect(remote, "automation", "Taster", [], name, set()) == ["remote"]
    window = {"triggers": [{"trigger": "state", "entity_id": "binary_sensor.fenster_bad", "to": "on"}], "actions": [{"action": "climate.set_hvac_mode", "target": {"entity_id": "climate.wohnzimmer"}, "data": {"hvac_mode": "off"}}]}
    assert detect(window, "automation", "Fenster Heizung", [], name, {"climate"})[0] == "window_heating"
    battery = {"triggers": [{"trigger": "numeric_state", "entity_id": "sensor.tuer_batterie", "below": 15}], "actions": [{"action": "notify.mobile_app_pixel", "data": {"message": "leer"}}]}
    assert detect(battery, "automation", "Batterie", [], name, set())[0] == "battery"


def test_pattern_shown_on_page():
    text = pages()["automations/1650000000000.md"].text
    assert "**Muster: Bewegungslicht mit Nachlauf.**" in text
    assert "beginnt die Wartezeit von vorn" in text


def test_glossary_and_term_links():
    result = pages()
    glossary = result["glossary.md"].text
    for heading in ("## Helfer", "## Modus", "## Trigger-ID", "## Template", "## Szene", "## Label"):
        assert heading in glossary
    page = result["automations/bbq-ziel-erreicht-1.md"].text
    assert "[Modus](../glossary.md#modus)" in page and "[Helfer](../glossary.md#helfer)" in page and "[Template](../glossary.md#template)" in page
    assert "glossary.md" in result["index.md"].text
    assert "## So liest du dieses Wiki" in result["index.md"].text
    assert "## Glossary" not in pages("en")["glossary.md"].text and "## Helper" in pages("en")["glossary.md"].text


def test_connections_section():
    page = pages()["automations/bbq-ziel-erreicht-1.md"].text
    sec = page.split("## Wie hängt es zusammen?")[1].split("## Eigenheiten")[0]
    assert "**Schaut auf:** Grill Fühler 1" in sec
    assert "**Für dich einstellbar:** Alarm Fühler 1 (im Dashboard [BBQ Grill](../dashboards/dashboard-bbq.md))" in sec
    script = pages()["scripts/bbq-alarm-quittieren.md"].text
    assert "## Wie hängt es zusammen?" in script and "**Zu sehen im Dashboard:** [BBQ Grill]" in script
    # Skript wird von der Dashboard-Schaltfläche, aber auch von Automationen aufgerufen
    from custom_components.ha_auto_wiki.model import ScriptLike

    snap = snapshot()
    snap.automations.append(ScriptLike("automation", "ruft", "automation.ruft", {"alias": "Ruft Skript", "triggers": [{"trigger": "homeassistant", "event": "start"}],
                                                                              "actions": [{"action": "script.bbq_alarm_quittieren"}]}, "on"))
    out = {p.path: p.text for p in MarkdownRenderer(snap).render()}
    assert "**Wird gestartet von:** [Ruft Skript](../automations/ruft.md)" in out["scripts/bbq-alarm-quittieren.md"]
    assert "**Startet Skripte:** [BBQ Alarm quittieren](../scripts/bbq-alarm-quittieren.md)" in out["automations/ruft.md"]


def test_system_story_for_project_and_dashboard():
    result = pages()
    for path in ("projects/bbq.md", "dashboards/dashboard-bbq.md"):
        text = result[path].text
        assert "## So funktioniert das System" in text, path
        assert "**Bedienung:** Du bedienst es über das Dashboard [BBQ Grill](../dashboards/dashboard-bbq.md) (Tabs: Grill, Einstellungen)." in text
        assert "**4 gleichartige Automationen** (Alarm bei Schwellwert)" in text
        assert "Tippst du auf „Alarm quittieren“, startet das Skript [BBQ Alarm quittieren]" in text
    story = result["projects/bbq.md"].text
    assert "**Was du einstellen kannst:** Alarm Fühler 1" in story
    assert "**Was gemessen wird:** Garraum-Temperatur, Grill Fühler 1" in story
    assert "[BBQ Garraum-Wächter](../automations/1700000000001.md) (Alarm bei Schwellwert)" in story


def test_message_templates_are_humanised():
    text = pages()["automations/bbq-ziel-erreicht-1.md"].text
    assert "Fühler 1 hat [Grill Fühler 1] °C erreicht!" in text.split("## Technische Details")[0]


def test_unknown_entity_ids_are_summarised_not_listed_as_rows():
    from custom_components.ha_auto_wiki.renderer_markdown import MarkdownRenderer

    from .mock_data import snapshot

    renderer = MarkdownRenderer(snapshot())
    known = next(iter(renderer.s.entities))
    lines = renderer.entity_table({known, "sensor.gibt_es_nicht"})
    text = "\n".join(lines)
    assert "Nicht zuordenbare IDs: 1" in text and "<details>" not in text
    assert not any(line.startswith("|") and "gibt_es_nicht" in line for line in lines)


def test_item_pages_carry_meta_and_unassigned_page_exists():
    from custom_components.ha_auto_wiki.renderer_markdown import MarkdownRenderer

    from .mock_data import snapshot

    pages = {p.path: p for p in MarkdownRenderer(snapshot()).render()}
    metas = [p.meta for p in pages.values() if p.kind == "automation" and p.meta]
    assert metas and all("flow" in m and "labels" in m for m in metas)
    assert any(m["flow"]["then"] for m in metas)
    assert "technical/unassigned.md" in pages and pages["technical/unassigned.md"].kind == "index"
