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
    assert "- wenn **Garraum-Temperatur** unter 90 fällt und das für 5 Min. [Kennung: zu_kalt]" in text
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
    assert "`ruhezeit` (Ruhezeit) – Minuten bis zum Anschneiden" in text


def test_project_page_for_label():
    text = pages()["projects/bbq.md"].text
    assert "BBQ Ruhezeit vorbei" in text
    # Garraum-Wächter hat kein Label, arbeitet aber mit BBQ-Entitäten
    assert "## Zugehörige Automationen" in text.split("BBQ Garraum-Wächter")[0]


def test_english_rendering():
    result = pages("en")
    text = result["automations/1650000000000.md"].text
    assert "## In short" in text
    assert "Restart: if triggered again" in text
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
