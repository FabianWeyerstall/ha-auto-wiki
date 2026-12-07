"""Sicherheit: nichts Geheimes erreicht die Platte (Schwärzen vor dem Schreiben)."""

from __future__ import annotations

from pathlib import Path

import pytest

from custom_components.ha_auto_wiki.const import DOMAIN, GENERATED_MARKER
from custom_components.ha_auto_wiki.redaction import Redactor
from custom_components.ha_auto_wiki.storage import load_secret_values, write_pages

from .test_integration import _setup_entry, ha  # noqa: F401

JWT = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U"
LONG = "A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6Q7r8S9t0U1"

CASES = [
    "password: hunter2xyz",
    'mqtt_password: "hunter2xyz"',
    "api_key: abcd1234efgh",
    "client_secret: abcd1234efgh",
    "passwd = hunter2xyz",
    "token: abcd1234efgh",
    "headers: {Authorization: Bearer abcd1234efgh}",
    "Authorization: Bearer abcd1234efgh",
    "url: https://admin:hunter2xyz@example.com/path",
    "url: https://example.com/path?access_token=hunter2xyz&x=1",
    "rest: http://ha.local/api/webhook/hunter2xyz-hook",
    f"jwt {JWT}",
    f"lang {LONG}",
    "ssid_key: hunter2xyz",
    "wifi:\n  password: hunter2xyz",
    "secret: |\n  hunter2xyz\n  zeile2",
    "{{ states('sensor.x') }} {% set pw = 'hunter2xyz' %}password: hunter2xyz",
    "**Passwort:** hunter2xyz",
    "PASSWORD: hunter2xyz",
]


@pytest.mark.parametrize("case", CASES)
def test_redactor_cases(case: str):
    out = Redactor(set()).redact(case)
    for needle in ("hunter2xyz", "abcd1234efgh", JWT, LONG, "zeile2"):
        assert needle not in out, (case, out)


def test_secret_variants_and_encodings():
    secret = "S3cr3t Pw!&x"
    out = Redactor({secret}).redact(
        "a S3cr3t Pw!&x b S3cr3t%20Pw%21%26x c S3cr3t+Pw%21%26x"
    )
    assert "S3cr3t" not in out


def test_nested_secrets_loaded(tmp_path: Path):
    (tmp_path / "secrets.yaml").write_text(
        "a: topsecret-one\nnested:\n  inner: topsecret-two\nlst:\n  - topsecret-three\n"
        "cert: |\n  -----BEGIN KEY-----\n  MIIEvgIBADANBgkqhkiG9w0BAQEFAASC\n  -----END KEY-----\n",
        encoding="utf-8",
    )
    values = load_secret_values(str(tmp_path))
    assert {"topsecret-one", "topsecret-two", "topsecret-three"} <= values
    assert "MIIEvgIBADANBgkqhkiG9w0BAQEFAASC" in values


def test_write_pages_redacts_last_step_and_old_files(tmp_path: Path):
    ph = ("_Hier Notizen_",)
    red = Redactor({"geheimwort-123"})
    # Seite mit Notiz aus alter Version: enthält Geheimnis
    old = tmp_path / "automations" / "x.md"
    old.parent.mkdir(parents=True)
    old.write_text(f"{GENERATED_MARKER}\n# X\n\n## Notizen\n\nmein geheimwort-123 hier\n", encoding="utf-8")
    orphan = tmp_path / "_verwaist" / "y.md"
    orphan.parent.mkdir(parents=True)
    orphan.write_text(f"{GENERATED_MARKER}\n# Y\n\n## Notizen\n\ngeheimwort-123\n", encoding="utf-8")
    write_pages(str(tmp_path), {"automations/x.md": "# X\n\npassword: hunter2xyz\n\n## Notizen\n\n_Hier Notizen_\n"}, ph, (), red)
    for f in tmp_path.rglob("*.md"):
        t = f.read_text(encoding="utf-8")
        assert "geheimwort-123" not in t and "hunter2xyz" not in t, f


async def test_full_rebuild_leaves_no_secret_on_disk(ha, tmp_path: Path):  # noqa: F811
    (tmp_path / "secrets.yaml").write_text("hook: geheimer-hook-4711\nnested:\n  pw: Zweites-Geheimnis-99\n", encoding="utf-8")
    wiki = tmp_path / "wiki"
    wiki.mkdir()
    # Altlast aus früherer Version: ungeschwärzte, markierte Datei
    legacy = wiki / "alt.md"
    legacy.write_text(f"{GENERATED_MARKER}\n# Alt\n\nZweites-Geheimnis-99 und geheimer-hook-4711\n", encoding="utf-8")
    await _setup_entry(ha)
    await ha.services.async_call(DOMAIN, "rebuild_now", {}, blocking=True)
    files = [p for p in wiki.rglob("*") if p.is_file()]
    assert files
    for f in files:
        t = f.read_text(encoding="utf-8")
        assert "geheimer-hook-4711" not in t, f
        assert "Zweites-Geheimnis-99" not in t, f
