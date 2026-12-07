"""Panel-Skript: Markdown-Rendering, Suche und Brotkrumen laufen auch ohne Browser (Node)."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

PANEL = Path(__file__).parent.parent / "custom_components" / "ha_auto_wiki" / "frontend" / "ha-auto-wiki-panel.js"
pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="Node.js nicht installiert")


def _node(code: str):
    out = subprocess.run(["node", "-e", f"const m=require({json.dumps(str(PANEL))});{code}"], capture_output=True, text=True, check=True)
    return out.stdout.strip()


def test_alert_boxes_tables_and_links():
    html = _node(r'''console.log(m.renderMarkdown("> [!WARNING]\n> Achtung <b>\n\n| a | b |\n|---|---|\n| 1 | [x](../a.md) |"))''')
    assert '<ha-alert alert-type="warning">Achtung &lt;b&gt;</ha-alert>' in html
    assert "<table>" in html and 'data-href="../a.md"' in html


def test_search_and_breadcrumbs():
    out = _node(r'''
      const pages=[{path:"index.md",title:"Start",kind:"index",text:""},{path:"automations/index.md",title:"Automationen",kind:"index",text:""},
        {path:"automations/a.md",title:"Flurlicht",kind:"automation",text:"Licht"}];
      console.log(JSON.stringify([m.searchPages(pages,"licht","").map(p=>p.path),
        m.breadcrumbs(pages[2], new Map(pages.map(p=>[p.path,p]))).map(c=>c.path)]))''')
    assert json.loads(out) == [["automations/a.md"], ["index.md", "automations/index.md"]]


def test_every_kind_has_icon_and_ui_text_in_both_languages():
    out = _node(r'''console.log(JSON.stringify([m.KINDS.filter(k=>!m.ICONS[k]||!m.UI.de[k]||!m.UI.en[k]), Object.keys(m.UI.de).filter(k=>!(k in m.UI.en))]))''')
    assert json.loads(out) == [[], []]
