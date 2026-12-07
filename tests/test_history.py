"""Änderungsverlauf: nur inhaltliche Änderungen zählen, kein Inhalt wird gespeichert."""

from __future__ import annotations

from custom_components.ha_auto_wiki import _render_and_redact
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
