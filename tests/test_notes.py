"""Notizen im Panel und per Dienst: Speichern, Erhalt, Schutz."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock

import pytest

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

from custom_components.ha_auto_wiki.websocket import ws_get_data, ws_save_note
from custom_components.ha_auto_wiki.const import DOMAIN, GENERATED_MARKER
from custom_components.ha_auto_wiki.i18n import TEXTS
from custom_components.ha_auto_wiki.storage import NoteError, save_note_file, set_section

from .test_ai import _setup, _settle

PLACEHOLDER = TEXTS["de"]["notes_placeholder"]
VISION = TEXTS["de"]["ov_vision_placeholder"]


def _page(tmp_path: Path, name: str = "a.md", foreign: bool = False) -> Path:
    path = tmp_path / name
    marker = "" if foreign else f"{GENERATED_MARKER}\n"
    path.write_text(f"{marker}# A\n\n## Idee und Vision\n\n{VISION}\n\n## Text\n\nx\n\n## Notizen\n\n{PLACEHOLDER}\n", encoding="utf-8")
    return path


def test_set_section_replaces_and_restores_placeholder():
    text = "# A\n\n## Notizen\n\nalt\n"
    assert set_section(text, "notes", "neu", PLACEHOLDER).endswith("## Notizen\n\nneu\n")
    assert set_section(text, "notes", "  ", PLACEHOLDER).endswith(f"## Notizen\n\n{PLACEHOLDER}\n")
    assert set_section("# A\n", "vision", "x", VISION) is None


def test_save_note_file_replace_append_and_redaction(tmp_path: Path):
    path = _page(tmp_path)
    out = save_note_file(str(tmp_path), "a.md", "notes", "Passwort ist hunter2geheim", "replace", "", PLACEHOLDER, {"hunter2geheim"})
    assert "hunter2geheim" not in out and "***" in out
    assert path.read_text(encoding="utf-8").startswith(GENERATED_MARKER + "\n")
    save_note_file(str(tmp_path), "a.md", "notes", "Zweite Zeile", "append", "✍️ Notiz von Claude (2026-12-07)", PLACEHOLDER, set())
    text = path.read_text(encoding="utf-8")
    assert "***" in text and "_✍️ Notiz von Claude (2026-12-07)_\n\nZweite Zeile" in text
    # Vision getrennt
    out = save_note_file(str(tmp_path), "a.md", "vision", "Wir wollen es ruhig.", "replace", "", VISION, set())
    assert "## Idee und Vision\n\nWir wollen es ruhig.\n\n## Text" in out and "## Notizen" in out


def test_save_note_rejects_tricks(tmp_path: Path):
    _page(tmp_path)
    _page(tmp_path, "fremd.md", foreign=True)
    (tmp_path.parent / "secret.md").write_text(f"{GENERATED_MARKER}\n# S\n", encoding="utf-8")
    for rel in ("../secret.md", "/etc/passwd", "fehlt.md", "fremd.md", "a.md/../../secret.md"):
        with pytest.raises(NoteError):
            save_note_file(str(tmp_path), rel, "notes", "x", "replace", "", PLACEHOLDER, set())
    with pytest.raises(NoteError):
        save_note_file(str(tmp_path), "a.md", "nope", "x", "replace", "", PLACEHOLDER, set())
    with pytest.raises(NoteError):
        save_note_file(str(tmp_path), "a.md", "notes", "x" * 30000, "replace", "", PLACEHOLDER, set())


async def _rebuilt(hass: HomeAssistant, tmp_path: Path):
    entry = await _setup(hass, tmp_path)
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    await _settle(hass)
    return hass.data[DOMAIN][entry.entry_id]


async def test_panel_save_survives_rebuild_and_hides_secrets(hass: HomeAssistant, tmp_path: Path):
    manager = await _rebuilt(hass, tmp_path)
    conn = MagicMock()
    ws_save_note(hass, conn, {"id": 1, "type": "ha_auto_wiki/save_note", "path": "automations/flur.md",
                              "text": "Hier hängt der Bewegungsmelder. Webhook geheimer-hook-4711", "section": "notes"})
    await hass.async_block_till_done(wait_background_tasks=True)
    assert conn.send_result.called, conn.send_error.call_args
    result = conn.send_result.call_args[0][1]["text"]
    assert "Bewegungsmelder" in result and "geheimer-hook-4711" not in result
    target = tmp_path / "wiki" / "automations" / "flur.md"
    assert "Bewegungsmelder" in target.read_text(encoding="utf-8")
    assert "Bewegungsmelder" in next(p for p in manager.pages if p.path == "automations/flur.md").text
    await hass.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    await _settle(hass)
    assert "Bewegungsmelder" in target.read_text(encoding="utf-8")


async def test_panel_save_rejects_unknown_paths(hass: HomeAssistant, tmp_path: Path):
    await _rebuilt(hass, tmp_path)
    for bad in ("../secrets.yaml", "secrets.yaml", "automations/gibt-es-nicht.md"):
        conn = MagicMock()
        ws_save_note(hass, conn, {"id": 2, "type": "ha_auto_wiki/save_note", "path": bad, "text": "x", "section": "notes"})
        await hass.async_block_till_done(wait_background_tasks=True)
        assert conn.send_error.called and not conn.send_result.called
    assert "hook" in (tmp_path / "secrets.yaml").read_text(encoding="utf-8")


async def test_save_note_service_appends_marked_and_keeps_existing(hass: HomeAssistant, tmp_path: Path):
    await _rebuilt(hass, tmp_path)
    conn = MagicMock()
    ws_save_note(hass, conn, {"id": 3, "type": "ha_auto_wiki/save_note", "path": "automations/flur.md", "text": "Meine Notiz", "section": "notes"})
    await hass.async_block_till_done(wait_background_tasks=True)
    await hass.services.async_call(DOMAIN, "save_note", {"path": "automations/flur.md", "text": "Claude meint: sieht gut aus."}, blocking=True)
    text = (tmp_path / "wiki" / "automations" / "flur.md").read_text(encoding="utf-8")
    assert "Meine Notiz" in text and "Claude meint: sieht gut aus." in text and "Notiz von Claude (" in text
    assert "KI-Erklärung" not in text and "KI-generiert" not in text
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call(DOMAIN, "save_note", {"path": "../secrets.yaml", "text": "böse"}, blocking=True)


async def test_vision_on_big_picture_and_placeholders_in_ws_data(hass: HomeAssistant, tmp_path: Path):
    await _rebuilt(hass, tmp_path)
    conn = MagicMock()
    ws_save_note(hass, conn, {"id": 4, "type": "ha_auto_wiki/save_note", "path": "overview/big-picture.md",
                              "text": "Das Haus soll uns Arbeit abnehmen.", "section": "vision"})
    await hass.async_block_till_done(wait_background_tasks=True)
    text = (tmp_path / "wiki" / "overview" / "big-picture.md").read_text(encoding="utf-8")
    assert "## Idee und Vision\n\nDas Haus soll uns Arbeit abnehmen." in text and VISION not in text
    conn = MagicMock()
    ws_get_data(hass, conn, {"id": 5, "type": "ha_auto_wiki/data"})
    data = conn.send_result.call_args[0][1]
    assert PLACEHOLDER in data["placeholders"]["notes"] and VISION in data["placeholders"]["vision"]
    # Das Panel erkennt Abschnitte über diese Überschriften, nicht über eigene Kopien
    assert data["sections"]["notes"] == ["Notizen", "Notes"] and "Technische Details" in data["sections"]["tech"]
