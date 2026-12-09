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


def test_graph_layout_is_finite_and_separates_groups():
    out = _node(r'''
      const nodes=[...Array(12).keys()].map(i=>({id:"n"+i,kind:i%3?"automation":"topic",title:"N"+i}));
      const edges=[...Array(5).keys()].map(i=>({source:"n0",target:"n"+(i+1)})).concat([{source:"n7",target:"n8"}]);
      const pos=m.layoutGraph(nodes,edges,{width:1000,height:700});
      const pts=[...pos.values()];
      const again=m.layoutGraph(nodes,edges,{width:1000,height:700});
      console.log(JSON.stringify({n:pts.length,finite:pts.every(p=>Number.isFinite(p.x)&&Number.isFinite(p.y)),
        same:JSON.stringify([...pos])===JSON.stringify([...again]),
        minDist:Math.min(...pts.flatMap((a,i)=>pts.slice(i+1).map(b=>Math.hypot(a.x-b.x,a.y-b.y))))}))''')
    data = json.loads(out)
    assert data["n"] == 12 and data["finite"] and data["same"] and data["minDist"] > 5


def test_visible_graph_filters_kinds_and_dangling_edges():
    out = _node(r'''
      const g={nodes:[{id:"a",kind:"topic"},{id:"b",kind:"helper"},{id:"c",kind:"device"}],
        edges:[{source:"a",target:"b"},{source:"a",target:"c"}]};
      const v=m.visibleGraph(g,["topic","device"]);
      console.log(JSON.stringify([v.nodes.map(n=>n.id),v.edges.length,[...m.neighborsOf(v.edges,"a")]]))''')
    assert json.loads(out) == [["a", "c"], 1, ["c"]]


def test_tabs_and_graph_texts_in_both_languages():
    out = _node(r'''
      const need=["tab_overview","tab_map","tab_diagram","seg_topics","seg_day","open_page","connected","no_graph","hint",...m.NODE_KINDS.map(k=>"k_"+k)];
      console.log(JSON.stringify(["de","en"].map(l=>need.filter(k=>!m.UI[l][k]))))''')
    assert json.loads(out) == [[], []]


def test_editor_sections_and_placeholders():
    out = _node(r'''
      const t="# A\n\n## Idee und Vision\n\n_Platzhalter_\n\n## Text\n\nx\n\n## Notizen\n\nmeine Notiz\nzweite Zeile\n";
      console.log(JSON.stringify([m.sectionBody(t,"vision"), m.sectionBody(t,"notes"),
        m.editableText(t,"vision",{vision:["_Platzhalter_"]}), m.editableText("# A\n","notes",{}),
        m.sectionBody("## Notes\n\nnote","notes")]))''')
    assert json.loads(out) == ["_Platzhalter_", "meine Notiz\nzweite Zeile", "", None, "note"]


def test_editor_texts_in_both_languages():
    out = _node(r'''
      const need=["edit_notes","edit_vision","save","saving","cancel","save_failed","editor_hint","heading_notes","heading_vision"];
      console.log(JSON.stringify(["de","en"].map(l=>need.filter(k=>!m.UI[l][k]))))''')
    assert json.loads(out) == [[], []]


def test_diagram_stage_has_guaranteed_height_and_fullscreen():
    src = PANEL.read_text(encoding="utf-8")
    assert "min-height:max(500px" in src and 'id="zfull"' in src and "position:absolute; inset:0" in src


def test_tree_toc_decorate_and_local_graph():
    out = _node(r'''
      const pages=[{path:"overview/big-picture.md",title:"Big",kind:"overview",text:""},{path:"projects/bbq.md",title:"BBQ",kind:"project",text:""},
        {path:"automations/a.md",title:"A",kind:"automation",text:"",meta:{state:"on",state_text:"an",labels:["BBQ"],warnings:2,
          flow:{when:["wenn x"],only_if:[],then:["tue y"]}}},{path:"technical/unassigned.md",title:"Nicht zugeordnet",kind:"index",text:""},
        {path:"areas/k.md",title:"Küche",kind:"area",text:""}];
      const graph={nodes:[{id:"topic:l",kind:"topic",title:"BBQ",path:"overview/topics.md"},{id:"automation:a",kind:"automation",title:"A",path:"automations/a.md"}],
        edges:[{source:"topic:l",target:"automation:a",rel:"contains"}]};
      const tree=m.buildTree(pages,graph);
      const html='<h1>A</h1><p>Status: an</p><h2>Kurz gesagt</h2><p>Text</p><h2>Wann läuft sie?</h2><p>x</p><h2>Technische Details</h2><p>t</p>';
      const dec=m.decoratePage(html,pages[2],(k)=>m.UI.de[k]||k);
      console.log(JSON.stringify({topics:tree.topics.map(t=>[t.title,t.path,t.count,t.children.length]),tech:tree.tech.map(t=>t.path),
        toc:m.sectionToc(dec).filter(i=>!i.hidden).map(i=>i.title),chips:(dec.match(/chip-s/g)||[]).length,sum:dec.includes("sumcard"),tiles:dec.includes("flowtiles"),
        folds:(dec.match(/<details class="fold">/g)||[]).length,status:dec.includes("Status: an"),
        lg:m.localGraph(graph,"BBQ").neighbors.length}))''')
    d = json.loads(out)
    assert d["topics"] == [["BBQ", "projects/bbq.md", 1, 1]] and d["tech"] == ["technical/unassigned.md"]
    assert d["chips"] == 3 and d["sum"] and d["tiles"] and d["folds"] == 2 and not d["status"]
    assert d["toc"] == ["Kurz gesagt", "Wann läuft sie?", "Technische Details"] and d["lg"] == 1


def test_topic_expand_never_navigates_to_the_map():
    out = _node(r'''console.log(JSON.stringify([m.isTopicNav("overview/topics.md"), m.isTopicNav("projects/bbq.md"), m.isTopicNav("")]))''')
    assert json.loads(out) == [False, True, False]
    src = PANEL.read_text(encoding="utf-8")
    assert 'data-toggle=' in src and "Aufklappen navigiert nie" in src


def test_diagram_target_and_no_duplicate_tab_entries_in_tree():
    out = _node(r'''
      const pages=[{path:"overview/big-picture.md",title:"Big",kind:"overview"},{path:"overview/topics.md",title:"Themen",kind:"overview"},
        {path:"overview/day.md",title:"Tag",kind:"overview"},{path:"projects/bbq.md",title:"BBQ",kind:"project"},{path:"dashboards/d.md",title:"Grill",kind:"dashboard"}];
      const tree=m.buildTree(pages,{nodes:[],edges:[]});
      console.log(JSON.stringify([tree.home.map(h=>h.path),
        m.nodeTarget({kind:"topic",title:"BBQ",path:"overview/topics.md"},pages),
        m.nodeTarget({kind:"topic",title:"Ohne Seite",path:"overview/topics.md"},pages),
        m.nodeTarget({kind:"dashboard",title:"Grill"},pages), m.nodeTarget({kind:"device",title:"x"},pages)]))''')
    assert json.loads(out) == [["overview/big-picture.md"], "projects/bbq.md", "overview/topics.md#ohne-seite", "dashboards/d.md", None]


def test_sections_can_be_hidden_and_link_lists_become_chips_and_tiles():
    out = _node(r'''
      const html='<h1>A</h1><h2>Zweck</h2><p>x</p><h2>Eigenheiten</h2><p>y</p>';
      const dec=m.decoratePage(html,{meta:{}},(k)=>k,["eigenheiten"]);
      const md=m.renderMarkdown("- [A](a.md)\n- [B](b.md)\n\n- [C](c.md) – Text\n- [D](d.md)\n\n- einfach\n- text");
      console.log(JSON.stringify({toc:m.sectionToc(dec),hid:dec.includes('data-sec="eigenheiten" data-title="Eigenheiten" hidden'),
        chips:(md.match(/class="lchips"/g)||[]).length,tiles:(md.match(/class="ltile"/g)||[]).length,plain:md.includes("<ul>")}))''')
    d = json.loads(out)
    assert d["toc"] == [{"id": "zweck", "title": "Zweck", "hidden": False}, {"id": "eigenheiten", "title": "Eigenheiten", "hidden": True}]
    assert d["hid"] and d["chips"] == 1 and d["tiles"] == 2 and d["plain"]


def test_section_order_helpers_and_per_kind_prefs():
    out = _node(r'''
      const prefs={hidden:["a"],kinds:{automation:{hidden:["b"],order:["c"]}},groups:{},last:""};
      console.log(JSON.stringify([m.applyOrder(["a","b","c"],["c","x"]),m.moveSection(["a","b","c"],"c",-1),m.moveSection(["a","b"],"a",-1),
        m.moveBefore(["a","b","c"],"c","a"),
        m.decoratePage('<h1>T</h1><h2>Eins</h2><p>1</p><h2>Zwei</h2><p>2</p>',{meta:{}},(k)=>k,[],["zwei"]).match(/data-sec="([^"]+)"/g)]))''')
    assert json.loads(out) == [["c", "a", "b"], ["a", "c", "b"], ["a", "b"], ["c", "a", "b"], ['data-sec="zwei"', 'data-sec="eins"']]


def test_preview_renders_markdown_and_wikilinks():
    html = _node(r'''console.log(m.previewHtml("## Titel\n\nSiehe [[Flurlicht|Licht]] und <b>x</b>"))''')
    assert "<h2" in html and "<strong>Licht</strong>" in html and "<b>x</b>" not in html


def test_format_toolbar_applies_markdown():
    out = _node(r'''const f=m.applyFormat;
      console.log(JSON.stringify([f("Hallo Welt",6,10,"bold"), f("**Welt**",0,8,"bold"), f("a",1,1,"italic"),
        f("Eins\nZwei",0,8,"h"), f("## Eins",0,7,"h"), f("x\ny",0,3,"list"), f("- x\n- y",0,7,"list"),
        f("Text",0,4,"note"), f("> [!NOTE]\n> Text",0,16,"note"), f("Seite",0,5,"link"), f("ab",1,1,"nix")]))''')
    r = json.loads(out)
    assert r[0] == {"text": "Hallo **Welt**", "start": 8, "end": 12}
    assert r[1]["text"] == "Welt"
    assert r[2]["text"] == "a*kursiv*"
    assert r[3]["text"] == "## Eins\n## Zwei" and r[4]["text"] == "Eins"
    assert r[5]["text"] == "- x\n- y" and r[6]["text"] == "x\ny"
    assert r[7]["text"] == "> [!NOTE]\n> Text" and r[8]["text"] == "Text"
    assert r[9]["text"] == "[Seite](https://)" and r[9]["start"] == 8
    assert r[10]["text"] == "ab"


def test_simple_mode_hides_technical_sections():
    out = _node(r'''console.log(JSON.stringify([m.effectiveHidden(["notizen"], true, ["x"]), m.effectiveHidden(["notizen"], false, ["x"])]))''')
    simple, full = json.loads(out)
    assert "technische-details" in simple and "eigenheiten" in simple and "notizen" in simple and "x" in simple
    assert full == ["notizen"]


def test_confidence_dots_are_css_shapes_not_text():
    out = _node(r'''console.log(m.renderMarkdown("- ● [Pool](a.md) – 9 Automationen\n- ◐ [Heizung](b.md) – 1\n\nText (●) (◐) (○)"))''')
    assert "●" not in out and "◐" not in out and "○" not in out
    assert out.count('class="cdot cd-high"') == 2 and 'cd-medium' in out and 'cd-low' in out
    assert 'class="ltile"><div class="lthead"><span class="cdot cd-high"' in out


def test_setup_wizard_has_steps_and_texts_in_both_languages():
    out = _node(r'''console.log(JSON.stringify([m.setupSteps([{},{}],[1]), m.setupSteps([],[]), Object.keys(m.UI.de).filter(k=>k.startsWith("setup_")&&!m.UI.en[k])]))''')
    assert json.loads(out) == [["who", "idea", "em:0", "em:1", "labels", "summary"], ["who", "idea", "summary"], []]


def test_sidebar_group_with_current_page_can_be_collapsed():
    out = _node(r'''console.log(JSON.stringify([m.resolveOpen(undefined,false,true), m.resolveOpen(undefined,false,false), m.resolveOpen(false,false,true), m.resolveOpen(true,false,false), m.resolveOpen(false,true,true)]))''')
    # Standard greift nur ohne Eintrag; ein gespeichertes "zu" gilt auch fuer den Bereich der aktuellen Seite; nur reveal erzwingt "auf"
    assert json.loads(out) == [True, False, False, True, True]
    src = PANEL.read_text(encoding="utf-8")
    assert "hasCurrent ||" not in src and "|| curKids(tp)" not in src


def test_sidebar_state_is_persisted_and_not_forced_after_reload():
    src = PANEL.read_text(encoding="utf-8")
    assert "_open_topics" not in src  # Zustand liegt in den gespeicherten Einstellungen (localStorage)
    assert "this._revealed = this._current" in src
    out = _node(r'''console.log(JSON.stringify(Object.keys(m).includes("resolveOpen")))''')
    assert json.loads(out) is True


def test_ai_flow_hides_tiles_and_folds_automatic_text():
    out = _node(r'''
      const html='<h1>A</h1><h2>Worum geht es?</h2><p>x</p><h2>Automatisch erzeugte Beschreibung</h2><h3>Kurz gesagt</h3><p>y</p><h2>Technische Details</h2><p>t</p>';
      const meta={flow:{when:["a"],then:["b"]},ai_flow:true};
      const dec=m.decoratePage(html,{meta},(k)=>m.UI.de[k]||k);
      const plain=m.decoratePage(html,{meta:{flow:meta.flow}},(k)=>m.UI.de[k]||k);
      console.log(JSON.stringify({tiles:dec.includes("flowtiles"),tilesPlain:plain.includes("flowtiles"),folds:(dec.match(/<details class="fold">/g)||[]).length}))''')
    d = json.loads(out)
    assert not d["tiles"] and d["tilesPlain"] and d["folds"] == 2
