"""Version steht an drei Stellen und muss überall gleich sein."""

from __future__ import annotations

import json
import re
from pathlib import Path

from custom_components.ha_auto_wiki.const import VERSION

ROOT = Path(__file__).parent.parent


def test_version_matches_manifest_and_changelog():
    manifest = json.loads((ROOT / "custom_components" / "ha_auto_wiki" / "manifest.json").read_text(encoding="utf-8"))
    assert re.fullmatch(r"0\.\d+\.\d+", VERSION)
    assert manifest["version"] == VERSION
    first = re.search(r"(?m)^## (\d+\.\d+\.\d+)", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
    assert first and first.group(1) == VERSION
