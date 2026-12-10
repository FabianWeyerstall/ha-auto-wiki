"""Texte: beide Sprachen vollständig, keine doppelten und keine ungenutzten Schlüssel."""

import ast
from pathlib import Path
import re

from custom_components.ha_auto_wiki.i18n import TEXTS

PKG = Path(__file__).parent.parent / "custom_components" / "ha_auto_wiki"

# Schlüssel, die im Code zusammengesetzt werden (z. B. t(f"gl_{key}_title")).
DYNAMIC_PREFIXES = (
    "gl_", "pat_", "noun_", "t_sun_", "word_", "dtr_", "c_sun_", "dco_", "c_", "da_", "a_", "sys_part_",
    "ov_topic_", "ov_cat_", "ov_phase_", "ov_num_", "ov_conf_", "mode_", "dur_", "history_", "setup_aud_",
)
INDIRECT = {"states", "weekdays"}  # über Translator.state()/weekday()


def test_languages_have_same_keys():
    assert set(TEXTS["de"]) == set(TEXTS["en"])


def test_no_key_defined_twice():
    for name in ("texts_de.py", "texts_en.py"):
        tree = ast.parse((PKG / name).read_text(encoding="utf-8"))
        keys = [k.value for node in ast.walk(tree) if isinstance(node, ast.Dict) for k in node.keys]
        dupes = {k for k in keys if keys.count(k) > 1}
        assert not dupes, f"{name}: {sorted(dupes)}"


def test_no_unused_keys():
    code = "".join(
        p.read_text(encoding="utf-8") for p in PKG.rglob("*") if p.suffix in (".py", ".js") and not p.name.startswith("texts_")
    )
    unused = [
        k for k in TEXTS["de"]
        if k not in INDIRECT and not k.startswith(DYNAMIC_PREFIXES) and not re.search(rf"[\"']{re.escape(k)}[\"']", code)
    ]
    assert not unused, unused
