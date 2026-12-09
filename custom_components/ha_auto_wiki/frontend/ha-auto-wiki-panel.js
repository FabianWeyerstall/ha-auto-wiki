// Auto Wiki – Seitenleisten-Panel im Look & Feel von Home Assistant.
// Kein Build-Schritt: eine Web Component, die HAs eigene Elemente (ha-card, ha-icon, ha-icon-button,
// ha-menu-button, ha-alert, ha-textfield) nutzt, sobald sie im Frontend geladen sind, und sonst
// mit HA-Theme-Variablen gestylte Standard-Elemente verwendet. Keine eigenen Farben.

const UI = {
  de: {
    title: "Wiki",
    search: "Wiki durchsuchen",
    all: "Alle",
    home: "Start",
    automation: "Automationen",
    script: "Skripte",
    dashboard: "Dashboards",
    area: "Bereiche",
    integration: "Integrationen",
    project: "Projekte",
    index: "Übersichten",
    overview: "Zusammenhänge",
    glossary: "Glossar",
    custom: "Eigene Seiten", k_page: "Eigene Seite",
    export: "Wiki als ZIP exportieren", setup_title: "Einrichtungsassistent", setup_intro2: "Am Ende siehst du, was schon ausgefüllt ist und was noch fehlt.", setup_em_title: "Notfallseite", setup_em_hint: "Kurz und in eigenen Worten. Leer lassen, wenn du es nicht weißt. Keine Passwörter eintragen.", setup_lbl_title: "Themen zuordnen", setup_lbl_hint: "Diese Automationen haben noch kein Label. Mit einem Label (Thema) landen sie im Wiki an der richtigen Stelle. Der Vorschlag ist schon eingetragen, leer lassen heißt: nichts ändern. Das Label wird beim Speichern in Home Assistant gesetzt.", setup_progress: "Stand", setup_p_vision: "Idee und Vision", setup_p_em: "Notfallseite: {a} von {b} Abschnitten ausgefüllt", setup_p_notes: "{n} Automationen oder Skripte haben noch keine eigene Notiz, zum Beispiel:", setup_p_notes_ok: "Alle Automationen und Skripte haben eine Notiz.", setup_p_lbl: "Labels setzen: {n}", setup_yes: "ausgefüllt", setup_no: "noch leer", setup_open_em: "Notfallseite öffnen", setup_lbl_failed: "Label konnte nicht gesetzt werden: {t}", setup_step: "Schritt {n} von {m}", setup_next: "Weiter", setup_back: "Zurück", setup_finish: "Fertig, speichern", setup_summary: "Zusammenfassung", setup_summary_hint: "So wird es gespeichert. Mit „Zurück“ kannst du noch etwas ändern.", setup_empty: "(leer gelassen)", setup_change: "Einrichtung ändern", setup_done_msg: "Die Einrichtung ist gespeichert. Du findest sie unter „Idee und Vision“ und auf der Seite „Wenn etwas nicht geht“. Wenn du sie erneut speicherst, wird der alte Text ersetzt.", setup_c_idea: "Idee", setup_c_who: "Für wen", setup_c_helper: "Hilfe bei Problemen", setup_intro: "Ein paar kurze Fragen, damit das Wiki auch später jemand versteht. Du kannst alles später ändern.", setup_q_who: "Wer soll das Wiki später verstehen können?", setup_q_names: "Wer genau? (optional, z. B. Namen)", setup_q_idea: "Wozu ist das System da? (optional, in eigenen Worten)", setup_q_helper: "Wer hilft bei Problemen? (Name und Telefonnummer, optional)", setup_labels_hint: "Tipp: Am meisten hilft es später, wenn Automationen und Geräte in Home Assistant Labels und Bereiche haben. Siehe unten „So bleibt das Wiki verständlich“.", setup_save: "Speichern", setup_later: "Später",
    setup_aud_family: "Meine Familie", setup_aud_survivors: "Hinterbliebene, falls mir etwas passiert", setup_aud_successor: "Wer das Haus später übernimmt", setup_aud_me: "Ich selbst, in einem Jahr", redacted_note: "{n} Stelle(n) wurden als mögliches Geheimnis (Passwort, Token …) durch *** ersetzt. Bitte prüfen, ob dabei ein normaler Text getroffen wurde.", mode_simple: "Einfache Ansicht (Technik ausgeblendet)", mode_all: "Alle Details sichtbar", backup_last: "Letzte Kopie außerhalb von HA", backup_failed: "Kopie außerhalb von HA fehlgeschlagen (Details im Log)", backup_none: "Kopie außerhalb von HA noch nicht erstellt", gl_more: "Im Glossar nachlesen", note_check_title: "Notiz prüfen?", note_check_text: "Diese Seite hat sich am {ts} geändert, nach deiner letzten Notiz. Stimmt die Notiz noch?", note_check_ok: "Notiz passt noch", fmt_label: "Formatierung", fmt_h: "Überschrift", fmt_bold: "Fett", fmt_italic: "Kursiv", fmt_list: "Liste", fmt_link: "Link", fmt_note: "Hinweis", cp_preview: "Vorschau", cp_new: "Neue Seite", cp_edit: "Seite bearbeiten", cp_hint: "Für Wissen, das nirgends automatisch erfasst wird: Eigenheiten, Zugangswege, Anleitungen. Schreibe in Markdown. Verweise auf andere Wiki-Seiten schreibst du als [[Titel]]. Passwörter bitte nicht eintragen, sie werden beim Speichern geschwärzt, soweit erkennbar.",
    cp_title_label: "Titel", cp_category: "Kategorie (optional)", cp_labels: "Themen-Labels, durch Komma getrennt (optional)", cp_text: "Text (Markdown)",
    cp_save: "Speichern", cp_cancel: "Abbrechen", cp_delete: "Seite löschen", cp_delete_confirm: "Wirklich löschen? Das lässt sich nicht rückgängig machen.",
    cp_title_missing: "Bitte einen Titel eingeben.", cp_none: "Noch keine eigenen Seiten.",
    view_kind_hint: "Gilt für alle Seiten dieses Typs. Mit ‹ › ordnest du die Abschnitte um, du kannst sie auch ziehen.", move_left: "Nach vorne", move_right: "Nach hinten",
    rebuild: "Neu erzeugen",
    rebuilding: "Wird erzeugt …",
    empty: "Noch keine Seiten. Das Wiki wird kurz nach dem Start erzeugt.",
    no_results: "Keine Treffer.",
    results: "Treffer",
    generated: "Stand", auto_hint: "Das Wiki wird bei jedem Neustart von Home Assistant und nach jeder Änderung an Automationen, Skripten, Dashboards oder Geräten automatisch neu erstellt. Deine Notizen, „Idee und Vision“, die Notfallseite und eigene Seiten bleiben dabei erhalten.",
    error: "Fehler beim letzten Lauf",
    back: "Zurück", menu: "Menü", setup_saved: "Gespeichert.",
    open_ha: "In Home Assistant öffnen",
    pages: "Seiten",
    tab_overview: "Übersicht",
    tab_map: "Landkarte",
    tab_diagram: "Diagramm",
    seg_topics: "Themen",
    seg_day: "Tagesablauf",
    k_topic: "Thema",
    k_automation: "Automation",
    k_script: "Skript",
    k_dashboard: "Dashboard",
    k_device: "Gerät",
    k_helper: "Helfer",
    k_area: "Bereich",
    zoom_in: "Vergrößern",
    zoom_out: "Verkleinern",
    fit: "Alles zeigen",
    fullscreen: "Vollbild",
    tree_home: "Zuhause", tree_topics: "Themen", tree_more: "Weitere Seiten", tree_tech: "Technik",
    on_page: "Auf dieser Seite", chip_on: "an", chip_off: "aus", chip_last: "zuletzt", quirks_title: "Eigenheiten", chip_warn: "Eigenheiten", chip_warn_tip: "Besonderheiten dieser Automation, z. B. Modus, Wartezeiten oder Dinge, die man leicht übersieht. Details im Abschnitt „Eigenheiten“.",
    flow_title: "Auf einen Blick", flow_when: "Wenn", flow_if: "Und nur wenn", flow_then: "Dann",
    local_graph: "Verbindungen", pages_menu: "Seiten", short_label: "Kurz gesagt",
    find_node: "Im Diagramm suchen",
    open_page: "Wiki-Seite öffnen",
    connected: "Verbunden mit",
    no_graph: "Noch kein Diagramm. Es entsteht mit dem nächsten Erzeugen des Wikis.",
    hint: "Ziehen verschiebt, Mausrad zoomt, Klick auf einen Knoten zeigt seine Verbindungen.",
    all_pages: "Alle Seiten",
    edit_notes: "Notizen bearbeiten",
    view_btn: "Ansicht anpassen", view_hint: "Abschnitte ein- oder ausblenden. Gilt für alle Seiten und bleibt gespeichert.", view_reset: "Alles zeigen",
    grp_expand: "Aufklappen", sec_head: "Kopf",
    unl_title: "Ohne Label: direkt in Home Assistant labeln",
    unl_intro: "Diese Automationen und Skripte haben kein Label. Das Label wird in Home Assistant selbst gespeichert, dort stimmt es dann auch.",
    unl_apply: "Setzen",
    unl_apply_all: "Alle Vorschläge übernehmen", unl_select_all: "Alle auswählen", unl_bulk_ph: "Label für Auswahl", unl_bulk_apply: "Auswahl labeln", unl_bulk_need: "Bitte Einträge auswählen und ein Label eintragen.",
    unl_placeholder: "Label wählen oder neu tippen",
    unl_done: "Label gesetzt",
    unl_open_ha: "In Home Assistant öffnen",
    unl_no_unique: "Nicht möglich",
    unl_sug_new: "neues Label",
    unl_sug_basis_entities: "Vorschlag, weil überwiegend Geräte dieses Themas beobachtet werden",
    unl_sug_basis_device_kind: "Vorschlag nach gesteuerter Geräteart",
    edit_vision: "Idee und Vision bearbeiten",
    save: "Speichern",
    saving: "Wird gespeichert …",
    cancel: "Abbrechen",
    save_failed: "Speichern fehlgeschlagen",
    editor_hint: "Markdown ist möglich. Geheimnisse (Passwörter, Tokens) werden beim Speichern automatisch geschwärzt. Der Text bleibt beim Neu-Erzeugen des Wikis erhalten.",
    heading_notes: "Notizen",
    heading_vision: "Idee und Vision",
  },
  en: {
    title: "Wiki",
    search: "Search wiki",
    all: "All",
    home: "Home",
    automation: "Automations",
    script: "Scripts",
    dashboard: "Dashboards",
    area: "Areas",
    integration: "Integrations",
    project: "Projects",
    index: "Overviews",
    overview: "How it fits together",
    glossary: "Glossary",
    custom: "Custom pages", k_page: "Custom page",
    export: "Export wiki as ZIP", setup_title: "Setup assistant", setup_intro2: "At the end you will see what is filled in and what is still missing.", setup_em_title: "Emergency page", setup_em_hint: "Short, in your own words. Leave empty if you do not know. Do not enter passwords.", setup_lbl_title: "Assign topics", setup_lbl_hint: "These automations have no label yet. With a label (topic) they end up in the right place in the wiki. The suggestion is prefilled; leave empty to change nothing. The label is set in Home Assistant when you save.", setup_progress: "Status", setup_p_vision: "Idea and vision", setup_p_em: "Emergency page: {a} of {b} sections filled in", setup_p_notes: "{n} automations or scripts have no note of their own yet, for example:", setup_p_notes_ok: "All automations and scripts have a note.", setup_p_lbl: "Labels to set: {n}", setup_yes: "filled in", setup_no: "still empty", setup_open_em: "Open emergency page", setup_lbl_failed: "Could not set label: {t}", setup_step: "Step {n} of {m}", setup_next: "Next", setup_back: "Back", setup_finish: "Done, save", setup_summary: "Summary", setup_summary_hint: "This is what will be saved. Use \"Back\" to change something.", setup_empty: "(left empty)", setup_change: "Change setup", setup_done_msg: "Setup is saved. You can find it under \"Idea and vision\" and on the page \"When something stops working\". Saving again replaces the old text.", setup_c_idea: "Idea", setup_c_who: "For whom", setup_c_helper: "Help when something goes wrong", setup_intro: "A few short questions so that someone can still understand the wiki later. You can change everything afterwards.", setup_q_who: "Who should be able to understand this wiki later?", setup_q_names: "Who exactly? (optional, e.g. names)", setup_q_idea: "What is the system for? (optional, in your own words)", setup_q_helper: "Who helps when something goes wrong? (name and phone number, optional)", setup_labels_hint: "Tip: it helps most if automations and devices in Home Assistant have labels and areas. See \"How to keep the wiki understandable\" below.", setup_save: "Save", setup_later: "Later",
    setup_aud_family: "My family", setup_aud_survivors: "My survivors, in case something happens to me", setup_aud_successor: "Whoever takes over the house later", setup_aud_me: "Myself, a year from now", redacted_note: "{n} place(s) were replaced by *** as a possible secret (password, token …). Please check whether normal text was affected.", mode_simple: "Simple view (technical parts hidden)", mode_all: "All details visible", backup_last: "Last copy outside HA", backup_failed: "Copy outside HA failed (see log)", backup_none: "Copy outside HA not created yet", gl_more: "Read more in the glossary", note_check_title: "Check your note?", note_check_text: "This page changed on {ts}, after your last note. Is the note still correct?", note_check_ok: "Note is still correct", fmt_label: "Formatting", fmt_h: "Heading", fmt_bold: "Bold", fmt_italic: "Italic", fmt_list: "List", fmt_link: "Link", fmt_note: "Callout", cp_preview: "Preview", cp_new: "New page", cp_edit: "Edit page", cp_hint: "For knowledge that is not captured automatically: quirks, access routes, how-tos. Write Markdown. Link to other wiki pages with [[Title]]. Please do not enter passwords; they are redacted on save where recognisable.",
    cp_title_label: "Title", cp_category: "Category (optional)", cp_labels: "Topic labels, comma separated (optional)", cp_text: "Text (Markdown)",
    cp_save: "Save", cp_cancel: "Cancel", cp_delete: "Delete page", cp_delete_confirm: "Really delete? This cannot be undone.",
    cp_title_missing: "Please enter a title.", cp_none: "No custom pages yet.",
    view_kind_hint: "Applies to all pages of this type. Use ‹ › to reorder sections, or drag them.", move_left: "Move forward", move_right: "Move back",
    rebuild: "Rebuild",
    rebuilding: "Rebuilding …",
    empty: "No pages yet. The wiki is generated shortly after startup.",
    no_results: "No results.",
    results: "results",
    generated: "As of", auto_hint: "The wiki is rebuilt automatically on every Home Assistant restart and after every change to automations, scripts, dashboards or devices. Your notes, \"Idea and vision\", the emergency page and custom pages are kept.",
    error: "Error in last run",
    back: "Back", menu: "Menu", setup_saved: "Saved.",
    open_ha: "Open in Home Assistant",
    pages: "pages",
    tab_overview: "Overview",
    tab_map: "Map",
    tab_diagram: "Diagram",
    seg_topics: "Topics",
    seg_day: "Daily routine",
    k_topic: "Topic",
    k_automation: "Automation",
    k_script: "Script",
    k_dashboard: "Dashboard",
    k_device: "Device",
    k_helper: "Helper",
    k_area: "Area",
    zoom_in: "Zoom in",
    zoom_out: "Zoom out",
    fit: "Show all",
    fullscreen: "Fullscreen",
    tree_home: "Home", tree_topics: "Topics", tree_more: "More pages", tree_tech: "Technical",
    on_page: "On this page", chip_on: "on", chip_off: "off", chip_last: "last", quirks_title: "Quirks", chip_warn: "quirks", chip_warn_tip: "Peculiarities of this automation, e.g. mode, delays or things that are easy to overlook. Details in the \"Quirks\" section.",
    flow_title: "At a glance", flow_when: "When", flow_if: "Only if", flow_then: "Then",
    local_graph: "Connections", pages_menu: "Pages", short_label: "In short",
    find_node: "Search in diagram",
    open_page: "Open wiki page",
    connected: "Connected to",
    no_graph: "No diagram yet. It appears with the next wiki rebuild.",
    hint: "Drag to move, mouse wheel to zoom, click a node to see its connections.",
    all_pages: "All pages",
    edit_notes: "Edit notes",
    view_btn: "Customize view", view_hint: "Show or hide sections. Applies to all pages and is remembered.", view_reset: "Show all",
    grp_expand: "Expand", sec_head: "Header",
    unl_title: "Without a label: label directly in Home Assistant",
    unl_intro: "These automations and scripts have no label. The label is stored in Home Assistant itself, so it is right there too.",
    unl_apply: "Set",
    unl_apply_all: "Apply all suggestions", unl_select_all: "Select all", unl_bulk_ph: "Label for selection", unl_bulk_apply: "Label selection", unl_bulk_need: "Select entries and enter a label.",
    unl_placeholder: "Pick a label or type a new one",
    unl_done: "Label set",
    unl_open_ha: "Open in Home Assistant",
    unl_no_unique: "Not possible",
    unl_sug_new: "new label",
    unl_sug_basis_entities: "Suggestion: mostly watches devices of this topic",
    unl_sug_basis_device_kind: "Suggestion based on the kind of device it controls",
    edit_vision: "Edit idea and vision",
    save: "Save",
    saving: "Saving …",
    cancel: "Cancel",
    save_failed: "Saving failed",
    editor_hint: "Markdown is supported. Secrets (passwords, tokens) are redacted automatically when saving. The text is kept when the wiki is regenerated.",
    heading_notes: "Notes",
    heading_vision: "Idea and vision",
  },
};

const KINDS = ["overview", "automation", "script", "dashboard", "project", "area", "integration", "glossary", "custom", "index"];

// Dieselben mdi-Icons wie in Home Assistant.
const ICONS = {
  automation: "mdi:robot",
  script: "mdi:script-text",
  dashboard: "mdi:view-dashboard",
  project: "mdi:folder-star",
  area: "mdi:sofa",
  integration: "mdi:puzzle",
  glossary: "mdi:book-alphabet",
  custom: "mdi:note-edit",
  index: "mdi:format-list-bulleted",
  overview: "mdi:sitemap",
  home: "mdi:book-open-page-variant",
};

const ALERTS = { NOTE: "info", TIP: "success", IMPORTANT: "info", WARNING: "warning", CAUTION: "error" };

function esc(text) {
  return String(text)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function inline(text) {
  // text ist bereits HTML-escaped
  const codes = [];
  text = text.replace(/`([^`]+)`/g, (_, c) => {
    codes.push(c);
    return `\u0000${codes.length - 1}\u0000`;
  });
  text = text
    .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (_, label, href) => `<a href="#" data-href="${href}">${label}</a>`)
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/(^|[\s(])_([^_]+)_(?=$|[\s).,:;])/g, "$1<em>$2</em>");
  text = text.replace(/[●◐○]/g, (c) => dot(c));
  return text.replace(/\u0000(\d+)\u0000/g, (_, i) => `<code>${codes[Number(i)]}</code>`);
}

// Sicherheits-Punkte (●/◐/○) als CSS statt Unicode: iOS zeigt die Zeichen je nach Schrift als Emoji oder gar nicht.
const DOTS = { "●": "high", "◐": "medium", "○": "low" };
function dot(c) {
  return DOTS[c] ? `<span class="cdot cd-${DOTS[c]}" aria-hidden="true"></span>` : "";
}

// Kleiner Markdown-Renderer für genau das, was der Generator erzeugt (inkl. „> [!NOTE]“-Hinweisboxen).
// Liste, die nur aus Verweisen besteht („- [Titel](Ziel)“, optional „ – Text“): als Chips oder Kacheln statt Fließtext.
const LINK_ITEM = /^- (?:([●◐○]) )?(\[[^\]]+\]\([^)]+\))(?: [–—] (.+))?$/;

const PREFS_KEY = "ha_auto_wiki_prefs";
function loadPrefs() {
  try {
    const p = JSON.parse(localStorage.getItem(PREFS_KEY) || "{}");
    return { simple: p.simple !== false, hidden: Array.isArray(p.hidden) ? p.hidden : [], kinds: p.kinds && typeof p.kinds === "object" ? p.kinds : {}, groups: p.groups && typeof p.groups === "object" ? p.groups : {}, topics: p.topics && typeof p.topics === "object" ? p.topics : {}, last: typeof p.last === "string" ? p.last : "" };
  } catch (e) {
    return { simple: true, hidden: [], kinds: {}, groups: {}, topics: {}, last: "" };
  }
}

// „Einfach“-Ansicht: Technik für Fachleute bleibt ausgeblendet (nur Zweck, Ablauf, Zusammenhänge, Notfall).
const TECH_SECTIONS = ["technische-details", "technical-details", "eigenheiten", "quirks", "beteiligte-entitaeten", "entities-involved", "verbindungen", "connections"];
function effectiveHidden(hidden, simple, extra) {
  return simple ? [...new Set([...(hidden || []), ...TECH_SECTIONS, ...(extra || [])])] : hidden || [];
}

// Einstellungen je Seitentyp (Abschnitte ausblenden, Reihenfolge); alte globale Liste dient als Vorgabe.
function kindPrefs(prefs, kind) {
  const k = (prefs.kinds && prefs.kinds[kind]) || {};
  return { hidden: Array.isArray(k.hidden) ? k.hidden : prefs.hidden || [], order: Array.isArray(k.order) ? k.order : [] };
}

function renderMarkdown(md) {
  const lines = md.split("\n");
  const out = [];
  let i = 0;
  let listDepth = -1;
  const closeLists = (to) => {
    while (listDepth > to) {
      out.push("</li></ul>");
      listDepth--;
    }
  };
  while (i < lines.length) {
    const raw = lines[i];
    if (raw.startsWith("<!--")) {
      i++;
      continue;
    }
    if (raw.startsWith("```")) {
      closeLists(-1);
      const buf = [];
      i++;
      while (i < lines.length && !lines[i].startsWith("```")) buf.push(lines[i++]);
      i++;
      out.push(`<pre><code>${esc(buf.join("\n"))}</code></pre>`);
      continue;
    }
    if (raw.startsWith(">")) {
      closeLists(-1);
      const buf = [];
      while (i < lines.length && lines[i].startsWith(">")) buf.push(lines[i++].replace(/^>\s?/, ""));
      const kind = buf[0].match(/^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*$/i);
      const type = kind ? ALERTS[kind[1].toUpperCase()] : "info";
      const body = (kind ? buf.slice(1) : buf).filter((l) => l.trim()).map((l) => inline(esc(l))).join("<br>");
      out.push(`<div class="alert" data-type="${type}"><ha-alert alert-type="${type}">${body}</ha-alert></div>`);
      continue;
    }
    const details = raw.match(/^<details><summary>(.*)<\/summary>$/);
    if (details) {
      closeLists(-1);
      out.push(`<details><summary>${esc(details[1])}</summary>`);
      i++;
      continue;
    }
    if (raw.trim() === "</details>") {
      closeLists(-1);
      out.push("</details>");
      i++;
      continue;
    }
    if (raw.startsWith("|")) {
      closeLists(-1);
      const rows = [];
      while (i < lines.length && lines[i].startsWith("|")) rows.push(lines[i++]);
      const cells = (r) => r.replace(/^\||\|$/g, "").split(/(?<!\\)\|/).map((c) => inline(esc(c.trim().replace(/\\\|/g, "|"))));
      let html = '<div class="table-wrap"><table><thead><tr>' + cells(rows[0]).map((c) => `<th>${c}</th>`).join("") + "</tr></thead><tbody>";
      for (const r of rows.slice(2)) html += "<tr>" + cells(r).map((c) => `<td>${c}</td>`).join("") + "</tr>";
      out.push(html + "</tbody></table></div>");
      continue;
    }
    const heading = raw.match(/^(#{1,4}) (.*)$/);
    if (heading) {
      closeLists(-1);
      const level = heading[1].length;
      out.push(`<h${level}>${inline(esc(heading[2]))}</h${level}>`);
      i++;
      continue;
    }
    if (LINK_ITEM.test(raw)) {
      const group = [];
      let j = i;
      while (j < lines.length && LINK_ITEM.test(lines[j])) group.push(lines[j++].match(LINK_ITEM));
      const tooLong = group.some((m) => (m[3] || "").length > 220);
      if (group.length >= 2 && !tooLong) {
        closeLists(-1);
        const withText = group.some((m) => m[3]);
        out.push(
          withText
            ? `<div class="ltiles">${group.map((m) => `<div class="ltile"><div class="lthead">${dot(m[1])}${inline(esc(m[2]))}</div>${m[3] ? `<span>${inline(esc(m[3]))}</span>` : ""}</div>`).join("")}</div>`
            : `<div class="lchips">${group.map((m) => `<span class="lchip">${dot(m[1])}${inline(esc(m[2]))}</span>`).join("")}</div>`
        );
        i = j;
        continue;
      }
    }
    const item = raw.match(/^(\s*)- (.*)$/);
    if (item) {
      const depth = Math.floor(item[1].length / 2);
      if (depth > listDepth) {
        while (listDepth < depth) {
          out.push("<ul><li>");
          listDepth++;
        }
      } else {
        closeLists(depth);
        out.push("</li><li>");
      }
      out.push(inline(esc(item[2])));
      i++;
      continue;
    }
    closeLists(-1);
    if (raw.trim()) out.push(`<p>${inline(esc(raw))}</p>`);
    i++;
  }
  closeLists(-1);
  return out.join("\n");
}

function slug(text) {
  return String(text)
    .toLowerCase()
    .replace(/ä/g, "ae").replace(/ö/g, "oe").replace(/ü/g, "ue").replace(/ß/g, "ss")
    .normalize("NFKD").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
}

function resolvePath(from, href) {
  const hash = href.includes("#") ? "#" + href.split("#")[1] : "";
  href = href.split("#")[0];
  if (/^[a-z]+:/i.test(href)) return null;
  const parts = from.split("/").slice(0, -1);
  for (const seg of href.split("/")) {
    if (seg === "..") parts.pop();
    else if (seg && seg !== ".") parts.push(seg);
  }
  return parts.join("/") + hash;
}

// Brotkrumen: Übersicht › Typ › Seite
const HOME_PAGE = "overview/big-picture.md";

// Schritte des Einrichtungsassistenten: Zielgruppe, Idee, je ein Abschnitt der Notfallseite, Labels (falls nötig), Zusammenfassung.
function setupSteps(emergency, unlabeled) {
  const steps = ["who", "idea"];
  (emergency || []).forEach((_, i) => steps.push("em:" + i));
  if ((unlabeled || []).length) steps.push("labels");
  steps.push("summary");
  return steps;
}
const UNASSIGNED_PAGE = "technical/unassigned.md";

// Seitenbaum: Zuhause, Themen (aus dem Graphen), weitere Seiten, Technik.
function buildTree(pages, graph) {
  const byPath = new Map(pages.map((p) => [p.path, p]));
  const nodes = (graph && graph.nodes) || [];
  const edges = (graph && graph.edges) || [];
  const nodeById = new Map(nodes.map((n) => [n.id, n]));
  const projectByTitle = new Map(pages.filter((p) => p.kind === "project").map((p) => [p.title, p.path]));
  // Themen-Landkarte und Tagesablauf stehen im Reiter „Landkarte“, nicht doppelt im Baum.
  const home = pages.filter((p) => p.kind === "overview" && p.path === HOME_PAGE).map((p) => ({ path: p.path, title: p.title, kind: p.kind }));
  const topics = nodes
    .filter((n) => n.kind === "topic")
    .sort((a, b) => String(a.title).localeCompare(String(b.title)))
    .map((n) => {
      const kids = edges
        .filter((e) => e.source === n.id && e.rel === "contains")
        .map((e) => nodeById.get(e.target))
        .filter((c) => c && c.path && byPath.has(c.path))
        .map((c) => ({ path: c.path, title: c.title, kind: c.kind }));
      kids.sort((a, b) => a.title.localeCompare(b.title));
      return { id: n.id, path: projectByTitle.get(n.title) || n.path, title: n.title, kind: "topic", count: kids.length, children: kids };
    });
  const used = new Set([...home.map((h) => h.path), ...topics.flatMap((t) => [t.path, ...t.children.map((c) => c.path)])]);
  const more = ["area", "integration", "dashboard", "glossary"]
    .map((kind) => ({ kind, items: pages.filter((p) => p.kind === kind).map((p) => ({ path: p.path, title: p.title, kind })).sort((a, b) => a.title.localeCompare(b.title)) }))
    .filter((g) => g.items.length);
  const custom = pages.filter((p) => p.kind === "custom").map((p) => ({ path: p.path, title: p.title, kind: "custom", category: (p.meta && p.meta.category) || "" })).sort((a, b) => a.title.localeCompare(b.title));
  const tech = pages.filter((p) => p.kind === "index" && p.path !== "index.md" && p.path !== "custom/index.md").map((p) => ({ path: p.path, title: p.title, kind: p.kind }));
  return { home, topics, more, tech, custom, used };
}

// Ziel von „Wiki-Seite öffnen“ im Diagramm: Thema → eigene Themenseite (sonst dessen Abschnitt in der Landkarte),
// Dashboard/Bereich → Seite mit gleichem Titel, Automation/Skript → ihre Seite.
function nodeTarget(node, pages) {
  const byPath = new Map(pages.map((p) => [p.path, p]));
  const sameTitle = (kind) => pages.find((p) => p.kind === kind && p.title === node.title);
  if (node.kind === "topic") return (sameTitle("project") || {}).path || `overview/topics.md#${slug(node.title)}`;
  if (node.kind === "dashboard") return (sameTitle("dashboard") || {}).path || null;
  if (node.kind === "area") return (sameTitle("area") || {}).path || null;
  return node.path && byPath.has(node.path) ? node.path : null;
}

// Nur echte Themenseiten sind ein Navigationsziel; die Landkarte ist es nicht.
// Auf- oder zugeklappt? Der Bereich der aktuellen Seite klappt nur beim Seitenwechsel von selbst auf (reveal);
// danach gilt allein, was der Nutzer eingestellt hat, sonst liesse er sich nie einklappen.
function resolveOpen(explicit, reveal, def) {
  if (reveal) return true;
  return explicit === undefined ? !!def : !!explicit;
}

function isTopicNav(path) {
  return !!path && path !== "overview/topics.md" && path !== "overview/day.md";
}

// Jeder Abschnitt (Überschrift, Kurzfassung, eingeklappter Teil) wird zu <section class="sec"> mit Kennung,
// damit man ihn ausblenden kann. Alles vor dem ersten Abschnitt (Titel, Chips) bleibt immer sichtbar.
// Reihenfolge der Abschnitte: gespeicherte Kennungen zuerst, der Rest in Originalreihenfolge.
function applyOrder(ids, order) {
  const known = (order || []).filter((x) => ids.includes(x));
  return [...known, ...ids.filter((x) => !known.includes(x))];
}
function moveSection(ids, id, delta) {
  const arr = [...ids];
  const i = arr.indexOf(id);
  const j = i + delta;
  if (i < 0 || j < 0 || j >= arr.length) return arr;
  [arr[i], arr[j]] = [arr[j], arr[i]];
  return arr;
}
function moveBefore(ids, from, to) {
  if (from === to || !ids.includes(from) || !ids.includes(to)) return [...ids];
  const arr = ids.filter((x) => x !== from);
  arr.splice(arr.indexOf(to), 0, from);
  return arr;
}

function wrapSections(html, hidden, order) {
  const hide = new Set(hidden || []);
  const parts = html.split(/(?=<h2>|<div class="sumcard">|<details class="fold">)/);
  const strip = (x) => x.replace(/<[^>]+>/g, "").trim();
  let out = parts[0].startsWith("<h2>") || parts[0].startsWith('<div class="sumcard">') || parts[0].startsWith('<details class="fold">') ? "" : parts[0];
  const rest = out === "" ? parts : parts.slice(1);
  const merged = [];
  for (const part of rest) {
    // Ablauf-Kacheln gehören zur Kurzfassung davor
    if (!part) continue;
    merged.push(part);
  }
  const meta = merged.map((part) => {
    const h = part.match(/^<h2>([\s\S]*?)<\/h2>/);
    const f = part.match(/^<details class="fold"><summary>([\s\S]*?)<\/summary>/);
    const title = h ? strip(h[1]) : f ? strip(f[1]) : strip((part.match(/<b>([\s\S]*?)<\/b>/) || [, ""])[1]);
    return { part, title, id: slug(title) };
  });
  const rank = applyOrder(meta.map((m) => m.id), order);
  const sorted = rank.map((id) => meta.find((m) => m.id === id));
  merged.length = 0;
  for (const m of sorted) merged.push(m.part);
  for (const part of merged) {
    let title = "";
    let id = "";
    const h = part.match(/^<h2>([\s\S]*?)<\/h2>/);
    const f = part.match(/^<details class="fold"><summary>([\s\S]*?)<\/summary>/);
    if (h) title = strip(h[1]);
    else if (f) title = strip(f[1]);
    else if (part.startsWith('<div class="sumcard">')) title = strip((part.match(/<b>([\s\S]*?)<\/b>/) || [, ""])[1]);
    id = slug(title);
    out += `<section class="sec" data-sec="${esc(id)}" data-title="${esc(title)}"${hide.has(id) ? " hidden" : ""}>${part}</section>`;
  }
  return out;
}

function sectionToc(html) {
  const out = [];
  const re = /<section class="sec" data-sec="([^"]*)" data-title="([^"]*)"( hidden(?:="")?)?>/g;
  let m;
  while ((m = re.exec(html))) out.push({ id: m[1], title: m[2].replace(/&amp;/g, "&").replace(/&quot;/g, '"'), hidden: !!m[3] });
  return out;
}

// Seitenkopf-Chips, Kurzfassung als Karte, Ablauf-Kacheln, Technik eingeklappt.
function decoratePage(html, page, t, hidden = [], order = []) {
  const meta = (page && page.meta) || {};
  let out = html;
  const chips = [];
  if (meta.state) chips.push(`<span class="chip-s ${meta.state === "on" ? "ok" : "off"}">● ${esc(meta.state_text || (meta.state === "on" ? t("chip_on") : t("chip_off")))}</span>`);
  if (meta.last_triggered) chips.push(`<span class="chip-s">${esc(t("chip_last"))}: ${esc(meta.last_triggered)}</span>`);
  for (const l of meta.labels || []) chips.push(`<span class="chip-s">🏷 ${esc(l)}</span>`);
  if (meta.warnings) chips.push(`<a class="chip-s warn" data-anchor="${slug(t("quirks_title"))}" title="${esc(t("chip_warn_tip"))}">⚠ ${meta.warnings} ${esc(t("chip_warn"))}</a>`);
  const flow = meta.flow;
  let tiles = "";
  if (flow && (flow.then || []).length && !meta.ai_flow) {
    const tile = (label, items) => (items.length ? `<div class="tile"><b>${esc(label)}</b><ul>${items.slice(0, 4).map((i) => `<li>${inline(esc(i))}</li>`).join("")}</ul></div>` : "");
    const parts = [tile(t("flow_when"), flow.when || []), tile(t("flow_if"), flow.only_if || []), tile(t("flow_then"), flow.then || [])].filter(Boolean);
    tiles = `<div class="flowtiles" aria-label="${esc(t("flow_title"))}">${parts.join('<span class="arrow">→</span>')}</div>`;
  }
  out = out.replace(/(<h2>(?:Kurz gesagt|In short)<\/h2>)([\s\S]*?)(?=<h2>|$)/, (_m, _h, body) => `<div class="sumcard"><b>${esc(t("short_label"))}</b>${body}</div>${tiles}`);
  if (tiles && !out.includes("flowtiles")) out = out.replace(/(<h2>)/, `${tiles}$1`);
  out = out.replace(/<h2>(Wann läuft sie\?|When does it run\?|Was passiert dann\?|What happens then\?|Automatisch erzeugte Beschreibung|Automatic description|Technische Details|Technical details)<\/h2>([\s\S]*?)(?=<h2>|$)/g,
    (_m, title, body) => `<details class="fold"><summary>${esc(title)}</summary>${body}</details>`);
  if (chips.length) {
    out = out.replace(/<p>(?:Status|State)\b[^<]*<\/p>/, "").replace(/<p><strong>(?:Labels?)\b[\s\S]*?<\/p>/, "");
    out = out.replace(/<\/h1>/, `</h1><div class="chiprow">${chips.join("")}</div>`);
  }
  return wrapSections(out, hidden, order);
}

// Nachbarn eines Themas für den kleinen lokalen Graphen.
function localGraph(graph, title) {
  const nodes = (graph && graph.nodes) || [];
  const center = nodes.find((n) => n.kind === "topic" && n.title === title);
  if (!center) return null;
  const ids = new Set();
  for (const e of graph.edges || []) {
    if (e.source === center.id) ids.add(e.target);
    else if (e.target === center.id) ids.add(e.source);
  }
  const byId = new Map(nodes.map((n) => [n.id, n]));
  const neighbors = [...ids].map((i) => byId.get(i)).filter(Boolean).slice(0, 18);
  return { center, neighbors };
}

function breadcrumbs(page, byPath) {
  const crumbs = [];
  const home = byPath.has(HOME_PAGE) ? HOME_PAGE : "index.md";
  if (!page || page.path === home) return crumbs;
  crumbs.push({ path: home, kind: "home" });
  const folder = page.path.split("/")[0];
  const sectionIndex = `${folder}/index.md`;
  if (page.path.includes("/") && page.path !== sectionIndex && byPath.has(sectionIndex)) {
    crumbs.push({ path: sectionIndex, title: byPath.get(sectionIndex).title });
  }
  return crumbs;
}

function searchPages(pages, query, kind) {
  const terms = query.trim().toLowerCase().split(/\s+/).filter(Boolean);
  let list = pages.filter((p) => p.kind !== "home");
  if (kind) list = list.filter((p) => p.kind === kind);
  if (!terms.length) return list.filter((p) => p.kind !== "index" || kind === "index");
  const scored = [];
  for (const p of list) {
    const title = p.title.toLowerCase();
    const text = p.text.toLowerCase();
    if (!terms.every((t) => title.includes(t) || text.includes(t))) continue;
    const score = terms.reduce((s, t) => s + (title.includes(t) ? 10 : 0) + (text.split(t).length - 1), 0);
    scored.push([score, p]);
  }
  scored.sort((a, b) => b[0] - a[0] || a[1].title.localeCompare(b[1].title));
  return scored.map((s) => s[1]);
}


// ---------------------------------------------------------------- Notizen bearbeiten
const SECTION_HEADINGS = { notes: ["Notizen", "Notes"], vision: ["Idee und Vision", "Idea and vision"] };

// Inhalt eines vom Besitzer pflegbaren Abschnitts: „Notizen“ bis zum Ende, „Idee und Vision“ bis zur nächsten Überschrift.
function sectionBody(text, section) {
  for (const heading of SECTION_HEADINGS[section] || []) {
    const m = new RegExp(`^## ${heading}[ \\t]*$`, "m").exec(text);
    if (!m) continue;
    const rest = text.slice(m.index + m[0].length);
    if (section === "notes") return rest.trim();
    const next = /^## /m.exec(rest);
    return (next ? rest.slice(0, next.index) : rest).trim();
  }
  return null;
}

// Platzhalter („Hier eigene Notizen …“) soll im Editor nicht als Text erscheinen.
function editableText(text, section, placeholders) {
  const body = sectionBody(text, section);
  if (body === null) return null;
  const list = (placeholders && placeholders[section]) || [];
  return list.some((p) => p.trim() === body) ? "" : body;
}

// ---------------------------------------------------------------- Diagramm
const NODE_KINDS = ["topic", "automation", "script", "dashboard", "device", "helper", "area", "page"];
const DEFAULT_KINDS = ["topic", "automation", "script", "dashboard", "device", "page"];
const NODE_SIZE = { topic: 16, automation: 7, script: 8, dashboard: 10, device: 8, helper: 6, area: 9, page: 8 };
const NODE_COLOR = {
  topic: "var(--primary-color)",
  automation: "var(--info-color, #039be5)",
  script: "var(--warning-color, #ffa600)",
  dashboard: "var(--success-color, #43a047)",
  device: "var(--secondary-text-color)",
  helper: "var(--disabled-text-color, #9e9e9e)",
  area: "var(--state-icon-color, #44739e)",
  page: "var(--accent-color, #ff9800)",
};

function visibleGraph(graph, kinds) {
  const on = new Set(kinds);
  const nodes = (graph?.nodes || []).filter((n) => on.has(n.kind));
  const ids = new Set(nodes.map((n) => n.id));
  const edges = (graph?.edges || []).filter((e) => ids.has(e.source) && ids.has(e.target));
  return { nodes, edges };
}

function neighborsOf(edges, id) {
  const out = new Set();
  for (const e of edges) {
    if (e.source === id) out.add(e.target);
    else if (e.target === id) out.add(e.source);
  }
  return out;
}

// Kräftebasiertes Layout (Fruchterman-Reingold), deterministisch, ohne Abhängigkeiten.
function layoutForces(nodes, edges, opts = {}) {
  const width = opts.width || 1000;
  const height = opts.height || 700;
  const iterations = opts.iterations || 250;
  const n = nodes.length;
  const pos = new Map();
  if (!n) return pos;
  let seed = 12345;
  const rnd = () => ((seed = (seed * 1664525 + 1013904223) % 4294967296) / 4294967296);
  const area = width * height;
  const k = Math.sqrt(area / Math.max(n, 1)) * 0.9;
  const px = new Float64Array(n);
  const py = new Float64Array(n);
  const index = new Map(nodes.map((node, i) => [node.id, i]));
  nodes.forEach((node, i) => {
    // Themen in die Mitte, der Rest ringsum
    const r = node.kind === "topic" ? 0.15 : 0.45;
    const a = rnd() * Math.PI * 2;
    px[i] = width / 2 + Math.cos(a) * width * r * (0.5 + rnd());
    py[i] = height / 2 + Math.sin(a) * height * r * (0.5 + rnd());
  });
  const links = edges.map((e) => [index.get(e.source), index.get(e.target)]).filter(([a, b]) => a !== undefined && b !== undefined);
  let temp = width / 8;
  const dx = new Float64Array(n);
  const dy = new Float64Array(n);
  for (let it = 0; it < iterations; it++) {
    dx.fill(0);
    dy.fill(0);
    for (let i = 0; i < n; i++) {
      for (let j = i + 1; j < n; j++) {
        let vx = px[i] - px[j];
        let vy = py[i] - py[j];
        let d2 = vx * vx + vy * vy;
        if (d2 < 0.01) {
          vx = rnd() - 0.5;
          vy = rnd() - 0.5;
          d2 = 0.25;
        }
        const d = Math.sqrt(d2);
        const f = (k * k) / d / d; // Abstoßung
        dx[i] += vx * f;
        dy[i] += vy * f;
        dx[j] -= vx * f;
        dy[j] -= vy * f;
      }
    }
    for (const [a, b] of links) {
      const vx = px[a] - px[b];
      const vy = py[a] - py[b];
      const d = Math.sqrt(vx * vx + vy * vy) || 0.01;
      const f = d / k; // Anziehung
      dx[a] -= vx * f;
      dy[a] -= vy * f;
      dx[b] += vx * f;
      dy[b] += vy * f;
    }
    for (let i = 0; i < n; i++) {
      // leichte Schwerkraft zur Mitte hält getrennte Inseln beisammen
      dx[i] += (width / 2 - px[i]) * 0.05;
      dy[i] += (height / 2 - py[i]) * 0.05;
      const d = Math.sqrt(dx[i] * dx[i] + dy[i] * dy[i]) || 0.01;
      const m = Math.min(d, temp);
      px[i] += (dx[i] / d) * m;
      py[i] += (dy[i] / d) * m;
      px[i] = Math.min(width * 1.5, Math.max(-width * 0.5, px[i]));
      py[i] = Math.min(height * 1.5, Math.max(-height * 0.5, py[i]));
    }
    temp *= 0.985;
  }
  nodes.forEach((node, i) => pos.set(node.id, { x: px[i], y: py[i] }));
  return pos;
}

// Jede zusammenhängende Gruppe wird für sich berechnet und dann zeilenweise nebeneinandergelegt.
function layoutGraph(nodes, edges, opts = {}) {
  const parent = new Map(nodes.map((n) => [n.id, n.id]));
  const find = (x) => {
    while (parent.get(x) !== x) {
      parent.set(x, parent.get(parent.get(x)));
      x = parent.get(x);
    }
    return x;
  };
  for (const e of edges) if (parent.has(e.source) && parent.has(e.target)) parent.set(find(e.source), find(e.target));
  const groups = new Map();
  for (const n of nodes) {
    const r = find(n.id);
    if (!groups.has(r)) groups.set(r, []);
    groups.get(r).push(n);
  }
  const parts = [...groups.values()].sort((a, b) => b.length - a.length);
  const result = new Map();
  const rowWidth = opts.width || 1000;
  let x0 = 0;
  let y0 = 0;
  let rowH = 0;
  for (const part of parts) {
    const side = Math.max(120, Math.sqrt(part.length) * 95);
    const w = part.length === 1 ? 60 : side * 1.25;
    const h = part.length === 1 ? 60 : side;
    const ids = new Set(part.map((n) => n.id));
    const pos = part.length === 1
      ? new Map([[part[0].id, { x: w / 2, y: h / 2 }]])
      : layoutForces(part, edges.filter((e) => ids.has(e.source) && ids.has(e.target)), { width: w, height: h, iterations: opts.iterations });
    if (x0 > 0 && x0 + w > rowWidth) {
      x0 = 0;
      y0 += rowH + 60;
      rowH = 0;
    }
    for (const [id, p] of pos) result.set(id, { x: x0 + p.x, y: y0 + p.y });
    x0 += w + 60;
    rowH = Math.max(rowH, h);
  }
  return result;
}

function nodeShape(kind, x, y, r) {
  if (kind === "device" || kind === "helper") return `M${x} ${y - r * 1.3}L${x + r * 1.3} ${y}L${x} ${y + r * 1.3}L${x - r * 1.3} ${y}Z`;
  if (kind === "area") return `M${x} ${y - r * 1.2}L${x + r * 1.1} ${y + r * 0.8}L${x - r * 1.1} ${y + r * 0.8}Z`;
  if (kind === "script" || kind === "dashboard") {
    const q = r * 0.95;
    return `M${x - q} ${y - q}H${x + q}V${y + q}H${x - q}Z`;
  }
  return `M${x - r} ${y}a${r} ${r} 0 1 0 ${r * 2} 0a${r} ${r} 0 1 0 ${-r * 2} 0`;
}

const STYLE = `
  :host { display:block; height:100%; min-height:100vh; min-height:100dvh; background:var(--primary-background-color); color:var(--primary-text-color);
          font-family:var(--ha-font-family-body, var(--paper-font-body1_-_font-family, Roboto, sans-serif)); }
  * { box-sizing:border-box; }
  .toolbar { display:flex; align-items:center; gap:4px; height:var(--header-height, 56px); padding:0 8px 0 4px;
             background:var(--app-header-background-color, var(--primary-color)); color:var(--app-header-text-color, var(--text-primary-color, #fff));
             box-shadow:var(--mdc-top-app-bar-fixed-box-shadow, 0 2px 4px rgba(0,0,0,.14)); position:relative; z-index:2; }
  .toolbar .title { font-size:var(--ha-font-size-xl, 20px); font-weight:var(--ha-font-weight-normal, 400); flex:1; margin-left:4px;
                    white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
  .tbtn { display:inline-flex; align-items:center; justify-content:center; width:48px; height:48px; flex:none; padding:0; border:none; border-radius:50%; background:transparent; color:inherit; cursor:pointer; }
  .tbtn[hidden] { display:none; }
  .tbtn:active { background:rgba(127,127,127,.25); }
  button, .btn, .chip, .tab { touch-action:manipulation; -webkit-tap-highlight-color:transparent; }
  .body { display:flex; height:calc(100% - var(--header-height, 56px)); }
  .nav { width:340px; min-width:260px; display:flex; flex-direction:column; gap:8px; padding:8px; overflow:auto; }
  .content { flex:1; overflow:auto; padding:8px 8px 48px; }
  .content .inner { max-width:1000px; margin:0 auto; }
  :host([narrow]) .body { flex-direction:column; }
  :host([narrow]) .body[data-view="page"] .nav { flex:none; overflow:visible; padding:8px 8px 0; min-width:0; }
  :host([narrow]) .body[data-view="page"] .nav > :not(.navtop) { display:none; }
  :host([narrow]) .toc { display:none; }
  .navtop { display:flex; align-items:center; gap:4px; }
  .navtop .searchwrap { flex:1; min-width:0; }
  .navbtn { display:none; width:44px; height:44px; border:none; border-radius:50%; background:transparent; color:var(--primary-text-color); cursor:pointer; flex:none; }
  :host([narrow]) .navbtn { display:inline-flex; align-items:center; justify-content:center; }
  .body.treemode .chips, .body.treemode .count { display:none; }
  .toc { width:220px; flex:none; padding:16px 8px; overflow:auto; font-size:13px; }
  .toc h4, .tree h4 { margin:12px 8px 6px; color:var(--secondary-text-color); text-transform:uppercase; font-size:11px; letter-spacing:.8px; font-weight:500; }
  .toc a { display:block; padding:5px 12px; border-left:2px solid var(--divider-color); color:var(--secondary-text-color); text-decoration:none; cursor:pointer; }
  .toc a:hover, .toc a.on { color:var(--primary-color); border-left-color:var(--primary-color); }
  @media (max-width:1100px) { .toc { display:none; } }
  .tocsel { margin:0 0 8px; } .tocsel select { width:100%; height:40px; border-radius:8px; border:1px solid var(--divider-color); background:var(--card-background-color); color:var(--primary-text-color); padding:0 8px; font:inherit; }
  .tree { list-style:none; margin:0; padding:0; font-size:14px; }
  .tree li { margin:0; }
  .tree .catlabel { margin:6px 12px 2px; font-size:11px; text-transform:uppercase; letter-spacing:.6px; color:var(--secondary-text-color); }
  .tree .row.newpage { color:var(--primary-color); font-weight:500; }
  .tree .grp { margin:2px 0 6px; list-style:none; }
  .tree .gbody { list-style:none; margin:0; padding:0; }
  .tree .gbody[hidden] { display:none; }
  .tree .ghead { display:flex; align-items:center; gap:10px; width:100%; min-height:40px; padding:6px 10px; border:none; border-radius:10px; background:transparent; color:var(--primary-text-color); font:inherit; font-size:14px; cursor:pointer; text-align:left; }
  .tree .ghead b { flex:1; font-weight:600; letter-spacing:.2px; }
  .tree .ghead ha-icon { --mdc-icon-size:20px; color:var(--secondary-text-color); }
  .tree .ghead:hover { background:var(--secondary-background-color); }
  .tree .grp.cur > .ghead { color:var(--primary-color); box-shadow:inset 3px 0 0 var(--primary-color); background:color-mix(in srgb, var(--primary-color) 8%, transparent); }
  .tree .grp.cur > .ghead ha-icon { color:var(--primary-color); }
  .tree .row.active { font-weight:600; box-shadow:inset 3px 0 0 var(--primary-color); }
  .viewbar { margin:0 0 8px; padding:10px 14px; border-radius:12px; background:var(--card-background-color); border:1px solid var(--divider-color); }
  .viewbar p { margin:0 0 8px; font-size:13px; color:var(--secondary-text-color); }
  .vlist { display:flex; flex-wrap:wrap; gap:8px; align-items:center; }
  .vitem { display:inline-flex; align-items:center; gap:2px; cursor:grab; }
  .vgrip { cursor:grab; touch-action:none; padding:0 6px; color:var(--secondary-text-color); font-size:16px; line-height:28px; user-select:none; }
  .vmove { width:24px; height:28px; border:none; background:transparent; color:var(--secondary-text-color); cursor:pointer; font-size:16px; }
  .vmove:hover { color:var(--primary-color); }
  .pe-l { display:block; margin:10px 0; font-size:13px; color:var(--secondary-text-color); }
  .pe-in { display:block; width:100%; height:40px; margin-top:4px; padding:0 10px; border:1px solid var(--divider-color); border-radius:8px; background:var(--card-background-color); color:var(--primary-text-color); font:inherit; font-size:15px; }
  .pagecard { position:relative; }
  .gl { border-bottom:1px dotted var(--primary-color); cursor:help; }
  #glpop { position:absolute; z-index:5; max-width:300px; padding:10px 14px; background:var(--card-background-color); border:1px solid var(--divider-color); border-radius:10px; box-shadow:0 4px 16px rgba(0,0,0,.2); font-size:14px; }
  #glpop p { margin:4px 0 6px; }
  .setup { padding:8px 20px 16px; margin-bottom:12px; }
  .fmtbar { display:flex; flex-wrap:wrap; gap:6px; margin:8px 0 4px; }
  .fmtbtn { display:inline-flex; align-items:center; gap:6px; min-height:44px; padding:0 12px; border:1px solid var(--divider-color); border-radius:8px; background:var(--card-background-color); color:var(--primary-text-color); font:inherit; font-size:14px; cursor:pointer; }
  .fmtbtn:hover { background:var(--secondary-background-color); }
  .fmtbtn ha-icon { --mdc-icon-size:20px; }
  @media (max-width:600px) { .fmtbtn span { display:none; } .fmtbtn { min-width:44px; justify-content:center; padding:0 10px; } }
  .pe-preview { min-height:120px; padding:8px 14px; border:1px dashed var(--divider-color); border-radius:8px; margin-top:4px; }
  .pageeditor textarea.note { width:100%; margin-top:4px; }
  .btn.danger { color:var(--error-color, #db4437); border-color:var(--error-color, #db4437); }
  .vchip { border:1px solid var(--divider-color); border-radius:16px; padding:4px 12px; background:var(--card-background-color); color:var(--primary-text-color); font:inherit; font-size:13px; cursor:pointer; }
  .vchip[aria-pressed="true"] { background:color-mix(in srgb, var(--primary-color) 16%, transparent); border-color:var(--primary-color); color:var(--primary-color); }
  .vchip.reset { border-style:dashed; }
  .btn[aria-pressed="true"] { background:color-mix(in srgb, var(--primary-color) 14%, transparent); }
  section.sec[hidden] { display:none; }
  .lchips { display:flex; flex-wrap:wrap; gap:8px; margin:8px 0 12px; }
  .lchip { display:inline-flex; align-items:center; border:1px solid var(--divider-color); border-radius:16px; padding:4px 12px; background:var(--secondary-background-color); }
  .lchip a { text-decoration:none; }
  .lchip:hover { border-color:var(--primary-color); }
  .lchip:has(a), .ltile:has(a) { cursor:pointer; }
  .ltiles { display:grid; grid-template-columns:repeat(auto-fill, minmax(220px, 1fr)); gap:8px; margin:8px 0 12px; }
  .ltile { display:flex; flex-direction:column; gap:4px; padding:10px 14px; border-radius:12px; background:var(--secondary-background-color); border:1px solid transparent; min-width:0; }
  .ltile:hover { border-color:var(--primary-color); }
  .ltile a { font-weight:500; text-decoration:none; }
  .ltile span { font-size:13px; color:var(--secondary-text-color); }
  .tree .row { display:flex; align-items:center; gap:6px; min-height:36px; padding:4px 10px; border-radius:8px; cursor:pointer; }
  .tree .row:hover { background:var(--secondary-background-color); }
  .tree .row.active { background:color-mix(in srgb, var(--primary-color) 14%, transparent); color:var(--primary-color); font-weight:500; }
  .tree .caret { border:none; background:transparent; padding:0; width:24px; height:24px; display:inline-flex; align-items:center; justify-content:center; cursor:pointer; color:inherit; flex:none; border-radius:50%; }
  .tree .gbody > li > .row { padding-left:14px; }
  .tree .row ha-icon { --mdc-icon-size:18px; color:var(--secondary-text-color); flex:none; }
  .tree .row .grow { flex:1; min-width:0; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
  .tree .row .cnt { font-size:12px; color:var(--secondary-text-color); }
  .tree .sub { list-style:none; margin:0 0 0 20px; padding:0; border-left:1px solid var(--divider-color); }
  .tree .sub .row { color:var(--secondary-text-color); font-size:13px; }
  .tree .sub .row.active { color:var(--primary-color); }
  .chiprow { display:flex; flex-wrap:wrap; gap:8px; margin:4px 0 12px; }
  a.chip-s { cursor:pointer; text-decoration:none; color:inherit; }
  .chip-s { border:1px solid var(--divider-color); border-radius:16px; padding:3px 12px; font-size:12px; background:var(--card-background-color); }
  .chip-s.ok { background:color-mix(in srgb, var(--success-color, #43a047) 16%, transparent); border-color:var(--success-color, #43a047); }
  .chip-s.warn { background:color-mix(in srgb, var(--warning-color, #ffa600) 18%, transparent); border-color:var(--warning-color, #ffa600); }
  .sumcard { background:color-mix(in srgb, var(--primary-color) 12%, var(--card-background-color)); border-radius:12px; padding:12px 18px; margin:12px 0; }
  .sumcard b { display:block; margin-bottom:4px; }
  .sumcard p { margin:4px 0; }
  .flowtiles { display:flex; flex-wrap:wrap; align-items:stretch; gap:8px; margin:12px 0; }
  .flowtiles .tile { flex:1 1 180px; background:var(--secondary-background-color); border-radius:12px; padding:10px 14px; min-width:0; }
  .flowtiles .tile b { display:block; font-size:12px; text-transform:uppercase; letter-spacing:.6px; color:var(--secondary-text-color); margin-bottom:4px; }
  .flowtiles .tile ul { margin:0; padding-left:16px; } .flowtiles .tile li { margin:2px 0; }
  .flowtiles .arrow { align-self:center; color:var(--secondary-text-color); }
  :host([narrow]) .flowtiles { flex-direction:column; } :host([narrow]) .flowtiles .arrow { transform:rotate(90deg); align-self:center; }
  article details.fold > summary { cursor:pointer; font-weight:500; font-size:1.1em; }
  .lgraph { margin-top:16px; } .lgraph svg { width:100%; height:240px; display:block; }
  .lgraph .ln { stroke:var(--divider-color); } .lgraph circle { cursor:pointer; stroke:var(--card-background-color); stroke-width:1.5; }
  .lgraph text { font-size:11px; fill:var(--primary-text-color); pointer-events:none; }
  :host([narrow]) .content { flex:1; min-height:0; }
  :host([narrow]) .body[data-view="list"] .nav { flex:1; min-height:0; }
  :host([narrow]) .body[data-view="list"] .content { display:none; }
  :host([narrow]) .nav { width:100%; }
  .searchbox { display:block; width:100%; }
  input.search { width:100%; height:56px; padding:20px 16px 4px 48px; border:none; border-bottom:1px solid var(--divider-color);
                 border-radius:var(--ha-border-radius-sm, 4px) var(--ha-border-radius-sm, 4px) 0 0; font:inherit; font-size:16px;
                 background:var(--input-fill-color, var(--secondary-background-color)); color:var(--primary-text-color); outline:none; }
  input.search:focus { border-bottom:2px solid var(--primary-color); }
  .searchwrap { position:relative; }
  .navtop .searchwrap { position:relative; }
  .searchwrap ha-icon { position:absolute; left:16px; top:16px; color:var(--secondary-text-color); --mdc-icon-size:24px; }
  .searchwrap label { position:absolute; left:48px; top:6px; font-size:12px; color:var(--secondary-text-color); pointer-events:none; }
  .chips { display:flex; flex-wrap:wrap; gap:8px; }
  .chip { display:inline-flex; align-items:center; gap:6px; height:32px; padding:0 12px; border-radius:16px; cursor:pointer;
          border:1px solid var(--divider-color); background:transparent; color:var(--primary-text-color); font:inherit; font-size:14px; }
  .chip ha-icon { --mdc-icon-size:18px; color:var(--secondary-text-color); }
  .chip[aria-pressed="true"] { background:var(--primary-color); color:var(--text-primary-color, #fff); border-color:var(--primary-color); }
  .chip[aria-pressed="true"] ha-icon { color:inherit; }
  .count { font-size:12px; color:var(--secondary-text-color); padding:0 4px; }
  ha-card { display:block; }
  .list { list-style:none; margin:0; padding:0; }
  .list li { display:flex; align-items:center; gap:16px; min-height:56px; padding:8px 16px; cursor:pointer;
             border-bottom:1px solid var(--divider-color); }
  .list li:last-child { border-bottom:none; }
  .list li:hover { background:var(--secondary-background-color); }
  .list li.active { background:var(--primary-color); color:var(--text-primary-color, #fff); }
  .list li.active .secondary, .list li.active ha-icon { color:inherit; }
  .list li ha-icon { color:var(--secondary-text-color); flex:none; }
  .list .text { display:flex; flex-direction:column; min-width:0; }
  .list .primary { overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
  .list .secondary { font-size:12px; color:var(--secondary-text-color); }
  .crumbs { display:flex; flex-wrap:wrap; align-items:center; gap:4px; padding:8px 4px; font-size:14px; color:var(--secondary-text-color); }
  .crumbs a { color:var(--primary-color); cursor:pointer; text-decoration:none; display:inline-flex; align-items:center; gap:2px; }
  .crumbs ha-icon { --mdc-icon-size:18px; }
  .pagecard { padding:8px 24px 24px; }
  .unl[hidden] { display:none; }
  .unl h2 { margin:8px 0; font-size:var(--ha-font-size-xl, 20px); font-weight:var(--ha-font-weight-normal, 400); }
  .unl-bulk { display:flex; flex-wrap:wrap; align-items:center; gap:8px 12px; margin:8px 0; }
  .unl-list { list-style:none; margin:0; padding:0; }
  .unl-list li { display:flex; flex-wrap:wrap; align-items:center; gap:8px 12px; padding:10px 0; border-top:1px solid var(--divider-color); }
  .unl-list li.done { opacity:.6; }
  .unl-name { flex:1 1 240px; display:flex; flex-direction:column; min-width:0; }
  .unl-hint { font-size:12px; color:var(--secondary-text-color); }
  .unl-in { flex:0 1 220px; height:36px; padding:0 10px; border:1px solid var(--divider-color); border-radius:8px; background:var(--card-background-color); color:var(--primary-text-color); font:inherit; }
  .unl-ha { font-size:13px; color:var(--primary-color); }
  .unl-msg { flex-basis:100%; font-size:12px; color:var(--secondary-text-color); }
  .actions { display:flex; flex-wrap:wrap; gap:8px; margin:8px 0; }
  .btn { display:inline-flex; align-items:center; gap:8px; height:36px; padding:0 16px; border-radius:var(--ha-border-radius-pill, 18px);
         border:1px solid var(--divider-color); background:transparent; color:var(--primary-color); font:inherit; font-weight:500; cursor:pointer; }
  .btn ha-icon { --mdc-icon-size:18px; }
  .btn[disabled] { opacity:.5; cursor:default; }
  .meta { font-size:12px; color:var(--secondary-text-color); padding:8px 4px; }
  .meta .autohint { margin-top:4px; }
  .banner { margin:8px 0; }
  article { line-height:1.55; font-size:var(--ha-font-size-m, 14px); }
  article h1 { font-size:var(--ha-font-size-3xl, 28px); font-weight:400; margin:16px 0 8px; }
  article h2 { font-size:var(--ha-font-size-xl, 20px); font-weight:500; margin:28px 0 8px; padding-bottom:4px; border-bottom:1px solid var(--divider-color); }
  article h3, article h4 { font-weight:500; margin:20px 0 4px; }
  article a { color:var(--primary-color); }
  article code { font-family:var(--ha-font-family-code, monospace); background:var(--secondary-background-color); padding:1px 4px; border-radius:4px; font-size:90%; }
  article pre { background:var(--secondary-background-color); padding:12px; overflow:auto; border-radius:var(--ha-border-radius-sm, 4px); }
  article pre code { background:none; padding:0; }
  article .table-wrap { overflow-x:auto; }
  article table { border-collapse:collapse; width:100%; font-size:14px; }
  article th, article td { border-bottom:1px solid var(--divider-color); padding:8px; text-align:left; vertical-align:top; }
  article th { font-weight:500; color:var(--secondary-text-color); }
  article details { margin-top:16px; border:1px solid var(--divider-color); border-radius:var(--ha-border-radius-sm, 4px); padding:8px 12px; }
  article summary { cursor:pointer; font-weight:500; }
  article .alert { margin:12px 0; }
  article .alert:not(:has(ha-alert:defined)) { border-left:4px solid var(--info-color, var(--primary-color)); padding:8px 12px;
      background:var(--secondary-background-color); border-radius:4px; }
  article .alert[data-type="warning"]:not(:has(ha-alert:defined)) { border-color:var(--warning-color); }
  article .alert[data-type="error"]:not(:has(ha-alert:defined)) { border-color:var(--error-color); }
  article .alert[data-type="success"]:not(:has(ha-alert:defined)) { border-color:var(--success-color); }
  .empty { padding:24px; text-align:center; color:var(--secondary-text-color); }
  .header { background:var(--app-header-background-color, var(--primary-color)); color:var(--app-header-text-color, var(--text-primary-color, #fff));
            box-shadow:var(--mdc-top-app-bar-fixed-box-shadow, 0 2px 4px rgba(0,0,0,.14)); position:relative; z-index:2; }
  .header .toolbar { box-shadow:none; background:transparent; }
  .tabs { display:flex; height:48px; padding:0 8px; overflow-x:auto; }
  .tab { flex:1; max-width:240px; min-width:96px; background:transparent; border:none; border-bottom:2px solid transparent; color:inherit; opacity:.75;
         font:inherit; font-weight:500; font-size:14px; letter-spacing:.5px; text-transform:uppercase; cursor:pointer; display:flex; align-items:center;
         justify-content:center; gap:8px; }
  .tab[aria-selected="true"] { opacity:1; border-bottom-color:var(--app-header-selection-bg-color, currentColor); }
  .tab ha-icon { --mdc-icon-size:20px; }
  .body[hidden], .pane[hidden] { display:none; }
  .pane { height:calc(100% - var(--header-height, 56px) - 48px); }
  .body { height:100%; }
  .seg { display:flex; gap:8px; padding:8px 4px; }
  .mapview { height:100%; overflow:auto; padding:8px; }
  .mapview .inner { max-width:1000px; margin:0 auto; }
  .diagram { display:flex; flex-direction:column; height:100%; }
  .dtools { display:flex; flex-wrap:wrap; gap:8px; align-items:center; padding:8px; }
  .dtools .searchwrap { flex:1; min-width:200px; max-width:360px; }
  .dstage { position:relative; flex:1; min-height:max(500px, calc(100vh - var(--header-height, 56px) - 200px)); margin:0 8px 8px; }
  .dstage ha-card { position:absolute; inset:0; overflow:hidden; }
  .dstage:fullscreen, .dstage.fs { background:var(--primary-background-color); margin:0; padding:8px; min-height:0; }
  .dstage.fs { position:fixed; inset:0; z-index:100; }
  svg.graph { position:absolute; inset:0; width:100%; height:100%; display:block; touch-action:none; cursor:grab; background:var(--card-background-color); }
  svg.graph.panning { cursor:grabbing; }
  .gnode { cursor:pointer; stroke:var(--card-background-color); stroke-width:1.5; }
  .gnode.dim, .gedge.dim, .glabel.dim { opacity:.15; }
  .gedge { stroke:var(--divider-color); stroke-width:1; fill:none; }
  .gedge.hot { stroke:var(--primary-color); stroke-width:2; opacity:1; }
  .glabel { font-size:11px; fill:var(--primary-text-color); pointer-events:none; paint-order:stroke; stroke:var(--card-background-color); stroke-width:3px; }
  .glabel.topic { font-size:13px; font-weight:500; }
  .zoom { position:absolute; right:12px; top:12px; display:flex; flex-direction:column; gap:4px; }
  .zoom button { width:36px; height:36px; border-radius:50%; border:1px solid var(--divider-color); background:var(--card-background-color); color:var(--primary-text-color); cursor:pointer; }
  .dinfo { position:absolute; left:12px; bottom:12px; max-width:min(360px, calc(100% - 24px)); padding:12px 16px; border-radius:var(--ha-card-border-radius, 12px);
           background:var(--card-background-color); border:1px solid var(--divider-color); box-shadow:0 2px 8px rgba(0,0,0,.2); }
  .dinfo h3 { margin:0 0 4px; font-size:16px; font-weight:500; }
  .dinfo .kind { font-size:12px; color:var(--secondary-text-color); }
  .dinfo ul { margin:6px 0 8px; padding-left:18px; max-height:140px; overflow:auto; font-size:13px; }
  :host([narrow]) .dinfo ul { max-height:70px; }
  :host([narrow]) .dinfo { padding:8px 12px; }
  .editor h2 { margin-top:8px; border:none; }
  .editor .hint { font-size:13px; color:var(--secondary-text-color); margin:0 0 12px; }
  .editor ha-textarea, textarea.note { width:100%; display:block; }
  textarea.note { min-height:260px; padding:12px; font:inherit; font-family:var(--ha-font-family-code, monospace); line-height:1.5;
                  background:var(--input-fill-color, var(--secondary-background-color)); color:var(--primary-text-color);
                  border:1px solid var(--divider-color); border-radius:var(--ha-border-radius-sm, 4px); resize:vertical; }
  textarea.note:focus { outline:2px solid var(--primary-color); }
  .btn.primary { background:var(--primary-color); color:var(--text-primary-color, #fff); border-color:var(--primary-color); }
  .dhint { font-size:12px; color:var(--secondary-text-color); padding:0 12px 8px; }
  .gk .chip[aria-pressed="true"] { background:var(--secondary-background-color); color:var(--primary-text-color); border-color:var(--primary-color); }
  .cdot { display:inline-block; width:.7em; height:.7em; border-radius:50%; border:2px solid var(--primary-color); box-sizing:border-box; vertical-align:baseline; margin:0 .2em; flex:none; }
  .cdot.cd-high { background:var(--primary-color); }
  .cdot.cd-medium { background:linear-gradient(90deg, var(--primary-color) 50%, transparent 50%); }
  .cdot.cd-low { background:transparent; }
  .ltile .cdot { margin:0 .5em 0 0; }
  .lthead { display:flex; align-items:center; }
  .legend-dot { width:10px; height:10px; display:inline-block; border-radius:50%; }
`;

const Base = typeof HTMLElement !== "undefined" ? HTMLElement : class {};

// Fachwörter: erste Fundstelle je Begriff im Fließtext wird antippbar (Erklärung aus dem Glossar).
function glossaryWords(terms) {
  const out = [];
  for (const t of terms || []) for (const w of t.words || []) if (w.length > 2) out.push({ word: w, key: t.key, text: t.text });
  return out.sort((a, b) => b.word.length - a.word.length);
}
function glossaryPattern(word) {
  const esc2 = word.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  return new RegExp("(?<![\\p{L}\\p{N}-])(" + esc2 + "\\p{L}{0,3})(?![\\p{L}\\p{N}-])", "iu");
}
const GL_SKIP = "A,CODE,PRE,H1,H2,H3,H4,H5,H6,SUMMARY,BUTTON,SCRIPT,STYLE,HA-ALERT,SELECT,TEXTAREA,INPUT,.gl,.chips,.flow";
function glossarize(root, terms) {
  const words = glossaryWords(terms);
  if (!root || !words.length) return 0;
  const used = new Set();
  const doc = root.ownerDocument;
  const skip = GL_SKIP.split(",");
  const walker = doc.createTreeWalker(root, 4 /* SHOW_TEXT */, {
    acceptNode(n) {
      for (let el = n.parentElement; el && el !== root; el = el.parentElement) {
        if (skip.some((sel) => (sel.startsWith(".") ? el.classList.contains(sel.slice(1)) : el.tagName === sel))) return 2;
      }
      return 1;
    },
  });
  const nodes = [];
  while (walker.nextNode()) nodes.push(walker.currentNode);
  let count = 0;
  for (const node of nodes) {
    let text = node.nodeValue;
    const frag = doc.createDocumentFragment();
    let changed = false;
    for (;;) {
      let best = null;
      for (const w of words) {
        if (used.has(w.key)) continue;
        const m = glossaryPattern(w.word).exec(text);
        if (m && (!best || m.index < best.m.index)) best = { m, w };
      }
      if (!best) break;
      const { m, w } = best;
      used.add(w.key);
      frag.appendChild(doc.createTextNode(text.slice(0, m.index)));
      const span = doc.createElement("span");
      span.className = "gl";
      span.tabIndex = 0;
      span.dataset.gl = w.key;
      span.textContent = m[1];
      frag.appendChild(span);
      text = text.slice(m.index + m[1].length);
      changed = true;
      count++;
    }
    if (changed) {
      frag.appendChild(doc.createTextNode(text));
      node.parentNode.replaceChild(frag, node);
    }
  }
  return count;
}

// Formatierungsleiste: setzt Markdown um die Auswahl im Textfeld. Reine Funktion, damit sie testbar bleibt.
// Zeilen-Formate (Überschrift, Liste, Hinweis) wirken auf alle berührten Zeilen und werden beim zweiten Tippen entfernt.
function applyFormat(text, start, end, kind) {
  text = String(text);
  start = Math.max(0, Math.min(start, text.length));
  end = Math.max(start, Math.min(end, text.length));
  const wrap = (mark, placeholder) => {
    const sel = text.slice(start, end);
    if (sel.length >= 2 * mark.length && sel.startsWith(mark) && sel.endsWith(mark)) {
      const inner = sel.slice(mark.length, sel.length - mark.length);
      return { text: text.slice(0, start) + inner + text.slice(end), start, end: start + inner.length };
    }
    const body = sel || placeholder;
    return { text: text.slice(0, start) + mark + body + mark + text.slice(end), start: start + mark.length, end: start + mark.length + body.length };
  };
  if (kind === "bold") return wrap("**", "fett");
  if (kind === "italic") return wrap("*", "kursiv");
  if (kind === "link") {
    const sel = text.slice(start, end) || "Text";
    const head = text.slice(0, start) + "[" + sel + "](";
    return { text: head + "https://)" + text.slice(end), start: head.length, end: head.length + 8 };
  }
  const prefixes = { h: "## ", list: "- " };
  if (kind !== "note" && !prefixes[kind]) return { text, start, end };
  const ls = text.lastIndexOf("\n", start - 1) + 1;
  let le = text.indexOf("\n", end);
  if (le < 0) le = text.length;
  const lines = text.slice(ls, le).split("\n");
  let out;
  if (kind === "note") {
    if (/^> \[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*$/i.test(lines[0])) out = lines.slice(1).map((l) => l.replace(/^> ?/, ""));
    else out = ["> [!NOTE]", ...lines.map((l) => "> " + l)];
  } else {
    const re = kind === "h" ? /^#{1,6} / : /^[-*] /;
    const all = lines.every((l) => !l.trim() || re.test(l));
    out = lines.map((l) => (!l.trim() ? l : all ? l.replace(re, "") : prefixes[kind] + l.replace(re, "")));
  }
  const block = out.join("\n");
  return { text: text.slice(0, ls) + block + text.slice(le), start: ls, end: ls + block.length };
}

function previewHtml(text) {
  return renderMarkdown(String(text).replace(/\[\[([^\]|]+)(?:\|([^\]]+))?\]\]/g, (m, a, b) => "**" + (b || a) + "**"));
}

class HaAutoWikiPanel extends Base {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._prefs = loadPrefs();
    this._pages = [];
    this._byPath = new Map();
    this._current = HOME_PAGE;
    this._mapPage = "overview/topics.md";
    this._query = "";
    this._kind = "";
    this._view = "page";
    this._tab = "overview";
    this._built = false;
    this._kinds = new Set(DEFAULT_KINDS);
    this._sel = null;
    this._vp = { x: 0, y: 0, k: 1 };
    this._graph = { nodes: [], edges: [] };
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) {
      this._build();
      this._load();
    } else {
      this._syncProps();
    }
  }

  set panel(panel) {
    this._panel = panel;
  }

  set narrow(narrow) {
    this._narrow = !!narrow;
    this.toggleAttribute("narrow", this._narrow);
    this._syncProps();
    if (this._built) this._updateToolbar();
  }

  get lang() {
    const fromHass = (this._hass?.language || this._panel?.config?.language || "en").slice(0, 2);
    return UI[fromHass] ? fromHass : "en";
  }

  t(key) {
    return (UI[this.lang] || UI.en)[key] || key;
  }

  $(sel) {
    return this.shadowRoot.querySelector(sel);
  }

  _syncProps() {}

  _icon(name) {
    return `<ha-icon icon="${name}"></ha-icon>`;
  }

  // Lesezugang: Nicht-Admins sehen das Wiki, ändern aber nichts (der Server prüft es zusätzlich).
  _canEdit() {
    return !this._data || this._data.is_admin !== false;
  }

  // ------------------------------------------------------------ Laden
  async _load() {
    try {
      this._data = await this._hass.callWS({ type: "ha_auto_wiki/data" });
    } catch (err) {
      this._data = { pages: [], error: String(err?.message || err) };
    }
    this._pages = this._data.pages || [];
    this._byPath = new Map(this._pages.map((p) => [p.path, p]));
    this._graph = this._data.graph || { nodes: [], edges: [] };
    if (!this._byPath.has(this._current)) this._current = this._byPath.has(HOME_PAGE) ? HOME_PAGE : "index.md";
    if (!location.hash && this._prefs.last && this._byPath.has(this._prefs.last) && !this._restored) {
      this._current = this._prefs.last; // zuletzt gelesene Seite merken
    }
    this._restored = true;
    this._revealed = this._current; // nach Neuladen (z. B. iPhone: App verlassen und zurück) nichts erzwingen
    const fromHash = decodeURIComponent((location.hash || "").replace(/^#page=/, ""));
    if (fromHash && this._byPath.has(fromHash)) this._route(fromHash);
    this._renderChips();
    this._renderList();
    this._renderPage();
    this._renderMap();
    this._relayout = true;
    if (this._tab === "diagram") this._renderDiagram();
    this._updateToolbar();
    for (const id of ["#export", "#rebuild"]) {
      const b = this.$(id);
      if (b) b.style.display = this._canEdit() ? "" : "none";
    }
  }

  async _export() {
    const btn = this.$("#export");
    if (btn) btn.disabled = true;
    try {
      const r = await this._hass.callWS({ type: "ha_auto_wiki/export" });
      const bin = atob(r.data);
      const bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      const url = URL.createObjectURL(new Blob([bytes], { type: "application/zip" }));
      const a = document.createElement("a");
      a.href = url;
      a.download = r.filename;
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 5000);
      this.$("#banner").innerHTML = "";
    } catch (err) {
      this.$("#banner").innerHTML = `<ha-alert alert-type="error" title="${esc(this.t("export"))}">${esc(String(err?.message || err?.code || err))}</ha-alert>`;
    } finally {
      if (btn) btn.disabled = false;
    }
  }

  async _rebuild() {
    const btn = this.$("#rebuild");
    if (btn) btn.disabled = true;
    try {
      await this._hass.callService("ha_auto_wiki", "rebuild_now", {});
    } finally {
      await this._load();
      if (btn) btn.disabled = false;
    }
  }

  _navigateHA(path) {
    history.pushState(null, "", path);
    window.dispatchEvent(new CustomEvent("location-changed", { bubbles: true, composed: true }));
  }

  // ------------------------------------------------------------ Aufbau
  _build() {
    if (this._built) return;
    const root = this.shadowRoot;
    root.innerHTML = `
      <style>${STYLE}</style>
      <div class="header">
        <div class="toolbar">
          <button class="tbtn" id="menu" type="button" aria-label="${esc(this.t("menu"))}" title="${esc(this.t("menu"))}">${this._icon("mdi:menu")}</button>
          <button class="tbtn" id="back" type="button" aria-label="${esc(this.t("back"))}" hidden>${this._icon("mdi:arrow-left")}</button>
          <div class="title" id="title"></div>
          <button class="tbtn" id="export" type="button" aria-label="${esc(this.t("export"))}" title="${esc(this.t("export"))}">${this._icon("mdi:download")}</button>
          <button class="tbtn" id="rebuild" type="button" aria-label="${esc(this.t("rebuild"))}" title="${esc(this.t("rebuild"))}">${this._icon("mdi:refresh")}</button>
        </div>
        <div class="tabs" role="tablist" id="tabs"></div>
      </div>
      <div class="pane" id="pane-overview">
        <div class="body" id="body" data-view="page">
          <div class="nav">
            <div class="navtop"><button class="navbtn" id="navbtn" aria-label="" title=""><ha-icon icon="mdi:menu"></ha-icon></button>
            <div class="searchwrap">
              ${this._icon("mdi:magnify")}
              <label for="search" id="search-label"></label>
              <input class="search" id="search" type="search" autocomplete="off" value="${esc(this._query)}">
            </div></div>
            <div class="chips" id="chips"></div>
            <div class="count" id="count"></div>
            <ha-card><ul class="list" id="list"></ul></ha-card>
          </div>
          <div class="content">
            <div class="inner">
              <div class="crumbs" id="crumbs"></div>
              <div class="tocsel" id="tocsel" hidden></div>
              <div class="viewbar" id="viewbar" hidden></div>
              <div class="banner" id="banner"></div>
              <ha-card class="pagecard"><div class="actions" id="actions"></div><article id="page"></article><div id="glpop" hidden role="dialog"></div></ha-card>
              <div class="meta" id="meta"></div>
            </div>
          </div>
          <aside class="toc" id="toc" aria-label=""></aside>
        </div>
      </div>
      <div class="pane" id="pane-map" hidden>
        <div class="mapview"><div class="inner">
          <div class="seg chips" id="seg"></div>
          <ha-card class="pagecard"><div class="actions" id="map-actions"></div><article id="map-article"></article></ha-card>
          <ha-card class="pagecard unl" id="unl" hidden></ha-card>
        </div></div>
      </div>
      <div class="pane" id="pane-diagram" hidden>
        <div class="diagram">
          <div class="dtools">
            <div class="searchwrap">
              ${this._icon("mdi:magnify")}
              <label for="gsearch" id="gsearch-label"></label>
              <input class="search" id="gsearch" type="search" autocomplete="off">
            </div>
            <div class="chips gk" id="gkinds"></div>
          </div>
          <div class="dhint" id="dhint"></div>
          <div class="dstage" id="dstage">
            <ha-card><svg class="graph" id="graph"></svg></ha-card>
            <div class="zoom">
              <button id="zfull" title="" aria-label="Fullscreen">⛶</button><button id="zin" title="" aria-label="+">+</button><button id="zout" title="" aria-label="-">−</button><button id="zfit" title="">⤢</button>
            </div>
            <div class="dinfo" id="dinfo" hidden></div>
          </div>
        </div>
      </div>`;
    this._built = true;
    this._syncProps();
    this._renderLabels();
    const on = (sel, ev, fn) => this.$(sel).addEventListener(ev, fn);
    on("#search", "input", (e) => {
      this._query = e.target.value;
      this._view = "list";
      this._renderList();
      this._updateToolbar();
    });
    on("#search", "focus", () => {
      if (this._narrow && this._view !== "list") {
        this._view = "list";
        this._updateToolbar();
      }
    });
    // Eigener Menü-Knopf statt <ha-menu-button>: sendet dasselbe Ereignis, funktioniert aber immer (auch wenn HA das Element nicht anzeigt).
    on("#menu", "click", () => this.dispatchEvent(new CustomEvent("hass-toggle-menu", { bubbles: true, composed: true })));
    on("#rebuild", "click", () => this._rebuild());
    on("#export", "click", () => this._export());
    on("#banner", "input", (e) => {
      const st = this._setup;
      if (!st) return;
      const map = { "su-aud": "audience", "su-who": "who", "su-idea": "idea" };
      if (map[e.target.id]) st[map[e.target.id]] = e.target.value;
      else if (e.target.dataset.em != null) st.em[e.target.dataset.em] = e.target.value;
      else if (e.target.dataset.lbl != null) st.labels[e.target.dataset.lbl] = e.target.value;
    });
    on("#banner", "click", (e) => {
      const b = e.target.closest("[data-su]");
      if (!b) return;
      e.preventDefault();
      const st = this._setup;
      if (b.dataset.su === "next" && st) st.step = Math.min(this._setupStepList().length - 1, (st.step || 0) + 1);
      else if (b.dataset.su === "back" && st) st.step = Math.max(0, (st.step || 0) - 1);
      else if (b.dataset.su === "cancel") {
        this._setupOpen = false;
        this._setup = null;
      } else if (b.dataset.su === "open") {
        this._setupOpen = false;
        this._setup = null;
        return this._open(b.dataset.path);
      } else return this._setupSubmit(b.dataset.su === "skip");
      this._renderPage();
    });
    on("#banner", "click", async (e) => {
      const b = e.target.closest("[data-noteok]");
      if (!b) return;
      b.disabled = true;
      try {
        await this._hass.callWS({ type: "ha_auto_wiki/note_ok", path: b.dataset.noteok });
        const pg = this._byPath.get(b.dataset.noteok);
        if (pg && pg.meta) delete pg.meta.note_check;
        this._renderPage();
      } catch (err) {
        b.disabled = false;
      }
    });
    on("#page", "click", (e) => {
      const a = e.target.closest("a.chip-s[data-anchor]");
      if (a) this._scrollTo("#page", a.dataset.anchor);
    });
    on("#page", "click", (e) => {
      if (e.target.closest("[data-fmt]")) this._format(e.target.closest("[data-fmt]"));
      else if (e.target.closest("[data-pe-preview]")) this._togglePreview(e.target.closest("[data-pe-preview]"));
      else if (e.target.closest("[data-pe-save]")) this._savePage();
      else if (e.target.closest("[data-pe-cancel]")) {
        this._pageEdit = null;
        this._renderPage();
      } else if (e.target.closest("[data-pe-delete]")) this._deletePage();
    });
    on("#page", "input", (e) => this._pageEditInput(e.target));
    on("#page", "click", (e) => {
      const g = e.target.closest("span.gl");
      if (g) this._showGlossary(g);
      else if (!e.target.closest("#glpop")) this._hideGlossaryPop();
    });
    on("#page", "keydown", (e) => {
      const g = e.target.closest && e.target.closest("span.gl");
      if (g && (e.key === "Enter" || e.key === " ")) {
        e.preventDefault();
        this._showGlossary(g);
      }
    });
    on("#viewbar", "click", (e) => {
      const page = this._byPath.get(this._current);
      if (!page) return;
      const kp = kindPrefs(this._prefs, page.kind);
      const mv = e.target.closest("button.vmove");
      if (mv) {
        const id = mv.closest(".vitem").dataset.sec;
        this._setKindPrefs(page.kind, { order: moveSection(applyOrder(this._viewIds || [], kp.order), id, Number(mv.dataset.move)) });
        return;
      }
      const chip = e.target.closest("button.vchip");
      if (!chip) return;
      if (chip.dataset.reset !== undefined) {
        this._setKindPrefs(page.kind, { hidden: [], order: [] });
        return;
      }
      const id = chip.dataset.sec;
      this._setKindPrefs(page.kind, { hidden: kp.hidden.includes(id) ? kp.hidden.filter((x) => x !== id) : [...kp.hidden, id] });
    });
    // Touch/Stift: Ziehen am Griff (HTML5-Drag&Drop funktioniert auf Touch-Geräten nicht)
    on("#viewbar", "pointerdown", (e) => {
      const g = e.target.closest(".vgrip");
      if (!g || e.pointerType === "mouse") return;
      this._touchSec = g.closest(".vitem").dataset.sec;
      g.setPointerCapture?.(e.pointerId);
    });
    on("#viewbar", "pointerup", (e) => {
      const id = this._touchSec;
      this._touchSec = null;
      const page = this._byPath.get(this._current);
      if (!id || !page) return;
      const over = this.shadowRoot.elementFromPoint(e.clientX, e.clientY)?.closest?.(".vitem");
      if (!over || over.dataset.sec === id) return;
      const kp = kindPrefs(this._prefs, page.kind);
      this._setKindPrefs(page.kind, { order: moveBefore(applyOrder(this._viewIds || [], kp.order), id, over.dataset.sec) });
    });
    on("#viewbar", "dragstart", (e) => {
      const it = e.target.closest(".vitem");
      if (it) {
        this._dragSec = it.dataset.sec;
        e.dataTransfer?.setData("text/plain", it.dataset.sec);
      }
    });
    on("#viewbar", "dragover", (e) => {
      if (e.target.closest(".vitem")) e.preventDefault();
    });
    on("#viewbar", "drop", (e) => {
      const it = e.target.closest(".vitem");
      const page = this._byPath.get(this._current);
      if (!it || !page || !this._dragSec) return;
      e.preventDefault();
      const kp = kindPrefs(this._prefs, page.kind);
      this._setKindPrefs(page.kind, { order: moveBefore(applyOrder(this._viewIds || [], kp.order), this._dragSec, it.dataset.sec) });
      this._dragSec = null;
    });
    on("#actions", "click", (e) => {
      const pe = e.target.closest("[data-pageedit]");
      if (pe) {
        this._editPage(pe.dataset.pageedit);
        return;
      }
      if (e.target.closest("[data-simpletoggle]")) {
        this._prefs.simple = !this._prefs.simple;
        this._savePrefs();
        this._renderPage();
        return;
      }
      if (e.target.closest("[data-setupopen]")) {
        this._setupOpen = true;
        this._renderPage();
        return;
      }
      if (e.target.closest("[data-viewtoggle]")) {
        this._viewOpen = !this._viewOpen;
        this._renderPage();
      }
    });
    on("#toc", "click", (e) => {
      const a = e.target.closest("a[data-anchor]");
      if (a) this._scrollTo("#page", a.dataset.anchor);
    });
    on("#tocsel", "change", (e) => {
      if (e.target.value) this._scrollTo("#page", e.target.value);
      e.target.value = "";
    });
    on("#navbtn", "click", () => {
      this._view = this._view === "list" ? "page" : "list";
      this._updateToolbar();
    });
    this._keyHandler = (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k" && this.isConnected && !this.hidden) {
        e.preventDefault();
        if (this._tab !== "overview") this._setTab("overview");
        this.$("#search").focus();
        this.$("#search").select();
      }
    };
    window.addEventListener("keydown", this._keyHandler);
    on("#back", "click", () => {
      this._view = this._view === "page" ? "list" : "page";
      this._updateToolbar();
    });
    on("#title", "click", () => this._open(HOME_PAGE));
    on("#page", "click", (e) => this._onLink(e, this._current));
    on("#map-article", "click", (e) => this._onLink(e, this._mapPage));
    on("#crumbs", "click", (e) => {
      const a = e.target.closest("a[data-path]");
      if (a) this._open(a.dataset.path);
    });
    for (const sel of ["#actions", "#map-actions"]) {
      on(sel, "click", (e) => {
        const b = e.target.closest("[data-ha]");
        if (b) this._navigateHA(b.dataset.ha);
        const edit = e.target.closest("[data-edit]");
        if (edit) this._startEdit(edit.dataset.path, edit.dataset.edit);
      });
    }
    for (const sel of ["#page", "#map-article"]) {
      on(sel, "click", (e) => {
        if (e.target.closest("[data-save]")) this._saveEdit();
        if (e.target.closest("[data-cancel]")) this._cancelEdit();
      });
    }
    on("#tabs", "click", (e) => {
      const b = e.target.closest("[data-tab]");
      if (b) this._setTab(b.dataset.tab);
    });
    on("#seg", "click", (e) => {
      const b = e.target.closest("[data-page]");
      if (b) {
        if (this._edit && this._edit.path !== b.dataset.page) this._edit = null;
        this._mapPage = b.dataset.page;
        this._renderMap();
      }
    });
    this._wireDiagram();
    this._updateToolbar();
  }

  _renderLabels() {
    this.$("#search-label").textContent = this.t("search") + " (Strg+K)";
    this.$("#navbtn").title = this.t("pages_menu");
    this.$("#navbtn").setAttribute("aria-label", this.t("pages_menu"));
    this.$("#gsearch-label").textContent = this.t("find_node");
    this.$("#dhint").textContent = this.t("hint");
    this.$("#zin").title = this.t("zoom_in");
    this.$("#zout").title = this.t("zoom_out");
    this.$("#zfit").title = this.t("fit");
    this.$("#zfull").title = this.t("fullscreen");
    this.$("#tabs").innerHTML = [
      ["overview", "mdi:book-open-page-variant"],
      ["map", "mdi:sitemap"],
      ["diagram", "mdi:graph-outline"],
    ]
      .map(([k, icon]) => `<button class="tab" role="tab" data-tab="${k}" aria-selected="${this._tab === k}">${this._icon(icon)}<span>${esc(this.t("tab_" + k))}</span></button>`)
      .join("");
  }

  _setTab(tab) {
    this._tab = tab;
    for (const k of ["overview", "map", "diagram"]) this.$(`#pane-${k}`).hidden = k !== tab;
    this.shadowRoot.querySelectorAll(".tab").forEach((b) => b.setAttribute("aria-selected", String(b.dataset.tab === tab)));
    if (tab === "diagram") this._renderDiagram();
    this._updateToolbar();
  }

  _updateToolbar() {
    const page = this._byPath.get(this._current);
    const showBack = this._narrow && this._tab === "overview" && this._view === "page" && page && page.path !== HOME_PAGE;
    this.$("#menu").hidden = !!showBack;
    this.$("#back").hidden = !showBack;
    this.$("#title").textContent = showBack ? page.title : this.t("title");
    this.$("#body").dataset.view = this._view;
  }

  // ------------------------------------------------------------ Navigation
  _route(path) {
    const [p] = String(path).split("#");
    if (p === "overview/topics.md" || p === "overview/day.md") {
      this._mapPage = p;
      this._setTab("map");
      this._renderMap();
    } else {
      this._setTab("overview");
      this._open(path);
    }
  }

  _open(rawPath) {
    const [path, anchor] = String(rawPath).split("#");
    if (path === "overview/topics.md" || path === "overview/day.md") {
      this._mapPage = path;
      this._setTab("map");
      this._renderMap();
      if (anchor) this._scrollTo("#map-article", anchor);
      return;
    }
    if (!this._byPath.has(path)) return;
    if (this._edit && this._edit.path !== path) this._edit = null;
    if (this._pageEdit && !this._pageEdit.busy) this._pageEdit = null;
    this._current = path;
    this._prefs.last = path;
    this._savePrefs();
    this._view = "page";
    if (this._tab !== "overview") this._setTab("overview");
    history.replaceState(null, "", `#page=${encodeURIComponent(path)}`);
    this._renderPage();
    this._renderList();
    this._updateToolbar();
    this.$(".content").scrollTop = 0;
    if (anchor) this._scrollTo("#page", anchor);
  }

  _scrollTo(sel, anchor) {
    const target = [...this.shadowRoot.querySelectorAll(`${sel} h2, ${sel} summary`)].find((h) => slug(h.textContent) === anchor);
    if (target) {
      const det = target.closest("details");
      if (det) det.open = true;
      target.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }

  disconnectedCallback() {
    if (this._keyHandler) window.removeEventListener("keydown", this._keyHandler);
  }

  _onLink(e, from) {
    // Landkarte: die ganze Kachel bzw. Bubble ist klickbar, nicht nur der Name darin.
    const card = !e.target.closest("a") && e.target.closest(".lchip, .ltile");
    const a = card ? card.querySelector("a[data-href]") : e.target.closest("a[data-href]");
    if (!a) return;
    e.preventDefault();
    const href = a.dataset.href;
    if (href.startsWith("/")) {
      this._navigateHA(href); // echte Home-Assistant-Seite
      return;
    }
    const target = resolvePath(from, href);
    if (target) this._open(target);
    else if (/^(https?:|mailto:)/i.test(href)) window.open(href, "_blank", "noopener");
  }

  // ------------------------------------------------------------ Übersicht
  _articleHtml(page) {
    if (page && this._edit && this._edit.path === page.path) return this._editorHtml(page);
    return page ? renderMarkdown(page.text.replace(/^\[←[^\n]*\n+/, "")) : `<p class="empty">${esc(this.t("empty"))}</p>`;
  }

  // ---- Notizen bearbeiten (nur Admins sehen das Panel; der Server prüft es zusätzlich)
  _actionButtons(page) {
    if (!page) return "";
    const out = [];
    const edit = this._canEdit();
    if (page.link && edit) out.push(`<button class="btn" data-ha="${esc(page.link)}">${this._icon("mdi:open-in-new")}${esc(this.t("open_ha"))}</button>`);
    const ph = this._data?.placeholders;
    for (const section of edit ? ["vision", "notes"] : []) {
      if (editableText(page.text, section, ph) === null) continue;
      out.push(`<button class="btn" data-edit="${section}" data-path="${esc(page.path)}">${this._icon("mdi:pencil")}${esc(this.t("edit_" + section))}</button>`);
    }
    if (page.path === HOME_PAGE && edit) out.push(`<button class="btn" data-setupopen>${this._icon("mdi:wizard-hat")}${esc(this.t(this._data && this._data.setup === "done" ? "setup_change" : "setup_title"))}</button>`);
    if (page.kind === "custom" && page.meta && edit) out.push(`<button class="btn" data-pageedit="${esc(page.path)}">${this._icon("mdi:pencil")}${esc(this.t("cp_edit"))}</button>`);
    if (page.kind !== "index" && page.kind !== "overview") out.push(`<button class="btn" data-simpletoggle aria-pressed="${!!this._prefs.simple}">${this._icon(this._prefs.simple ? "mdi:eye-off-outline" : "mdi:eye-outline")}${esc(this.t(this._prefs.simple ? "mode_simple" : "mode_all"))}</button>`);
    if (page.kind !== "index" || page.path !== "index.md") out.push(`<button class="btn" data-viewtoggle aria-pressed="${!!this._viewOpen}">${this._icon("mdi:tune")}${esc(this.t("view_btn"))}</button>`);
    return out.join("");
  }

  _editorHtml(page) {
    const { section, text, error, busy } = this._edit;
    const field = `<textarea id="note" class="note" rows="12" aria-label="${esc(this.t("heading_" + section))}"></textarea>`;
    return `<div class="editor"><h2>${esc(this.t("heading_" + section))}</h2>
      <p class="hint">${esc(this.t("editor_hint"))}</p>
      ${error ? `<ha-alert alert-type="error" title="${esc(this.t("save_failed"))}">${esc(error)}</ha-alert>` : ""}
      ${this._toolbarHtml("note")}
      ${field}
      <div class="actions"><button class="btn primary" data-save ${busy ? "disabled" : ""}>${esc(this.t(busy ? "saving" : "save"))}</button>
      <button class="btn" data-cancel ${busy ? "disabled" : ""}>${esc(this.t("cancel"))}</button></div></div>`;
  }

  _toolbarHtml(target) {
    const items = [["h", "mdi:format-header-2", "fmt_h"], ["bold", "mdi:format-bold", "fmt_bold"], ["italic", "mdi:format-italic", "fmt_italic"], ["list", "mdi:format-list-bulleted", "fmt_list"], ["link", "mdi:link-variant", "fmt_link"], ["note", "mdi:information-outline", "fmt_note"]];
    return `<div class="fmtbar" role="toolbar" aria-label="${esc(this.t("fmt_label"))}" data-fmt-for="${target}">${items.map(([k, ic, tk]) => `<button type="button" class="fmtbtn" data-fmt="${k}" title="${esc(this.t(tk))}" aria-label="${esc(this.t(tk))}">${this._icon(ic)}<span>${esc(this.t(tk))}</span></button>`).join("")}</div>`;
  }

  _format(btn) {
    const bar = btn.closest("[data-fmt-for]");
    const ta = bar && this.shadowRoot.querySelector("#" + bar.dataset.fmtFor);
    if (!ta) return;
    const r = applyFormat(ta.value, ta.selectionStart, ta.selectionEnd, btn.dataset.fmt);
    ta.value = r.text;
    ta.focus();
    ta.setSelectionRange(r.start, r.end);
    ta.dispatchEvent(new Event("input", { bubbles: true }));
  }

  _fillEditor() {
    const el = this.shadowRoot.querySelector("#note");
    if (el && this._edit && !this._edit.filled) {
      el.value = this._edit.text;
      this._edit.filled = true;
      el.focus?.();
    }
  }

  _startEdit(path, section) {
    const page = this._byPath.get(path);
    if (!page) return;
    const text = editableText(page.text, section, this._data?.placeholders);
    if (text === null) return;
    this._edit = { path, section, text, filled: false };
    this._renderPage();
    this._renderMap();
    this._fillEditor();
  }

  _cancelEdit() {
    this._edit = null;
    this._renderPage();
    this._renderMap();
  }

  async _saveEdit() {
    const el = this.shadowRoot.querySelector("#note");
    if (!this._edit || !el) return;
    const { path, section } = this._edit;
    this._edit.text = el.value;
    this._edit.busy = true;
    this._edit.error = null;
    this._edit.filled = false;
    this._renderPage();
    this._renderMap();
    this._fillEditor();
    try {
      const result = await this._hass.callWS({ type: "ha_auto_wiki/save_note", path, section, text: this._edit.text });
      const page = this._byPath.get(path);
      if (page) page.text = result.text;
      this._edit = null;
      this._flash = result.redacted ? this.t("redacted_note").replace("{n}", result.redacted) : "";
    } catch (err) {
      this._edit.busy = false;
      this._edit.error = String(err?.message || err?.code || err);
      this._edit.filled = false;
    }
    this._renderPage();
    this._renderMap();
    this._fillEditor();
  }

  _renderChips() {
    const chips = this.$("#chips");
    const kinds = ["", ...KINDS.filter((k) => !this._pages.length || this._pages.some((p) => p.kind === k))];
    chips.innerHTML = kinds
      .map((k) => `<button class="chip" data-kind="${k}" aria-pressed="${this._kind === k}">${k ? this._icon(ICONS[k]) : ""}${esc(this.t(k || "all"))}</button>`)
      .join("");
    chips.querySelectorAll(".chip").forEach((chip) =>
      chip.addEventListener("click", () => {
        this._kind = chip.dataset.kind;
        this._renderChips();
        this._renderList();
      })
    );
  }

  // ---- Eigene Seiten: anlegen, bearbeiten, löschen
  _newPage() {
    this._edit = null;
    this._pageEdit = { mode: "new", path: "", title: "", category: "", labels: "", text: "", busy: false, error: null, confirm: false, filled: false };
    this._openEditorView();
  }

  _editPage(path) {
    const page = this._byPath.get(path);
    if (!page || page.kind !== "custom" || !page.meta) return;
    this._edit = null;
    this._pageEdit = {
      mode: "edit", path, title: page.meta.title || page.title, category: page.meta.category || "", labels: (page.meta.labels || []).join(", "),
      text: page.meta.body || "", busy: false, error: null, confirm: false, filled: false,
    };
    this._openEditorView();
  }

  _openEditorView() {
    if (this._tab !== "overview") this._setTab("overview");
    this._view = "page";
    this._renderPage();
    this._updateToolbar();
  }

  _pageEditorHtml() {
    const e = this._pageEdit;
    const cats = [...new Set(this._pages.filter((p) => p.kind === "custom" && p.meta && p.meta.category).map((p) => p.meta.category))];
    const labels = (this._data && this._data.labels) || [];
    return `<div class="editor pageeditor"><h2>${esc(this.t(e.mode === "new" ? "cp_new" : "cp_edit"))}</h2>
      <p class="hint">${esc(this.t("cp_hint"))}</p>
      ${e.error ? `<ha-alert alert-type="error" title="${esc(this.t("save_failed"))}">${esc(e.error)}</ha-alert>` : ""}
      <label class="pe-l">${esc(this.t("cp_title_label"))}<input id="pe-title" class="pe-in" maxlength="120" autocomplete="off"></label>
      <label class="pe-l">${esc(this.t("cp_category"))}<input id="pe-cat" class="pe-in" maxlength="60" list="pe-cats" autocomplete="off"></label>
      <datalist id="pe-cats">${cats.map((c) => `<option value="${esc(c)}"></option>`).join("")}</datalist>
      <label class="pe-l">${esc(this.t("cp_labels"))}<input id="pe-labels" class="pe-in" list="pe-lbls" autocomplete="off"></label>
      <datalist id="pe-lbls">${labels.map((c) => `<option value="${esc(c)}"></option>`).join("")}</datalist>
      ${this._toolbarHtml("pe-text")}
      <label class="pe-l">${esc(this.t("cp_text"))}<textarea id="pe-text" class="note" rows="16"></textarea></label>
      <div id="pe-preview" class="pe-preview article" hidden></div>
      <div class="actions">
        <button class="btn" data-pe-preview aria-pressed="false">${this._icon("mdi:eye")}${esc(this.t("cp_preview"))}</button>
        <button class="btn primary" data-pe-save ${e.busy ? "disabled" : ""}>${esc(this.t(e.busy ? "saving" : "cp_save"))}</button>
        <button class="btn" data-pe-cancel ${e.busy ? "disabled" : ""}>${esc(this.t("cp_cancel"))}</button>
        ${e.mode === "edit" ? `<button class="btn danger" data-pe-delete ${e.busy ? "disabled" : ""}>${esc(this.t(e.confirm ? "cp_delete_confirm" : "cp_delete"))}</button>` : ""}
      </div></div>`;
  }

  _fillPageEditor() {
    const e = this._pageEdit;
    if (!e || e.filled) return;
    const set = (id, v) => {
      const el = this.shadowRoot.querySelector(id);
      if (el) el.value = v;
    };
    set("#pe-title", e.title);
    set("#pe-cat", e.category);
    set("#pe-labels", e.labels);
    set("#pe-text", e.text);
    e.filled = true;
    if (e.mode === "new") this.shadowRoot.querySelector("#pe-title")?.focus?.();
  }

  _togglePreview(btn) {
    const e = this._pageEdit;
    const box = this.$("#pe-preview");
    const ta = this.$("#pe-text");
    if (!e || !box || !ta) return;
    const on = box.hidden;
    box.hidden = !on;
    ta.parentElement.hidden = on;
    btn.setAttribute("aria-pressed", String(on));
    if (on) box.innerHTML = previewHtml(e.text || "");
  }

  _pageEditInput(target) {
    const e = this._pageEdit;
    if (!e) return;
    const map = { "pe-title": "title", "pe-cat": "category", "pe-labels": "labels", "pe-text": "text" };
    if (map[target.id]) e[map[target.id]] = target.value;
  }

  async _savePage() {
    const e = this._pageEdit;
    if (!e || e.busy) return;
    if (!e.title.trim()) {
      e.error = this.t("cp_title_missing");
      e.filled = false;
      this._renderPage();
      return;
    }
    e.busy = true;
    e.error = null;
    e.filled = false;
    this._renderPage();
    const labels = e.labels.split(",").map((x) => x.trim()).filter(Boolean);
    try {
      const base = { category: e.category.trim(), labels, text: e.text, title: e.title.trim() };
      const res = await this._hass.callWS(e.mode === "new" ? { type: "ha_auto_wiki/page_create", ...base } : { type: "ha_auto_wiki/page_update", path: e.path, ...base });
      this._pageEdit = null;
      this._flash = res.redacted ? this.t("redacted_note").replace("{n}", res.redacted) : "";
      await this._load();
      this._open(res.path);
    } catch (err) {
      e.busy = false;
      e.error = String(err?.message || err?.code || err);
      e.filled = false;
      this._renderPage();
    }
  }

  async _deletePage() {
    const e = this._pageEdit;
    if (!e || e.busy || e.mode !== "edit") return;
    if (!e.confirm) {
      e.confirm = true;
      e.filled = false;
      this._renderPage();
      return;
    }
    e.busy = true;
    e.filled = false;
    this._renderPage();
    try {
      await this._hass.callWS({ type: "ha_auto_wiki/page_delete", path: e.path });
      this._pageEdit = null;
      this._current = HOME_PAGE;
      await this._load();
      this._open(this._byPath.has("custom/index.md") ? "custom/index.md" : HOME_PAGE);
    } catch (err) {
      e.busy = false;
      e.confirm = false;
      e.error = String(err?.message || err?.code || err);
      e.filled = false;
      this._renderPage();
    }
  }

  _savePrefs() {
    try {
      localStorage.setItem(PREFS_KEY, JSON.stringify(this._prefs));
    } catch (e) {
      /* privater Modus: Einstellungen bleiben nur für diese Sitzung */
    }
  }

  _renderViewbar(page, items) {
    const bar = this.$("#viewbar");
    if (!this._viewOpen || !page || items.length === 0) {
      bar.hidden = true;
      return;
    }
    const kp = kindPrefs(this._prefs, page.kind);
    const movable = items.filter((x) => x.id !== "verbindungen" && x.id !== "connections");
    bar.hidden = false;
    bar.innerHTML = `<p>${esc(this.t("view_hint"))} ${esc(this.t("view_kind_hint"))}</p><div class="vlist">${movable
      .map(
        (x) => `<span class="vitem" draggable="true" data-sec="${esc(x.id)}">
          <span class="vgrip" aria-hidden="true">⠿</span>
          <button class="vmove" data-move="-1" title="${esc(this.t("move_left"))}" aria-label="${esc(this.t("move_left"))}">‹</button>
          <button class="vchip" data-sec="${esc(x.id)}" aria-pressed="${!kp.hidden.includes(x.id)}">${esc(x.title)}</button>
          <button class="vmove" data-move="1" title="${esc(this.t("move_right"))}" aria-label="${esc(this.t("move_right"))}">›</button></span>`
      )
      .join("")}<button class="vchip reset" data-reset>${esc(this.t("view_reset"))}</button></div>`;
    this._viewIds = movable.map((x) => x.id);
  }

  _setKindPrefs(kind, patch) {
    const cur = kindPrefs(this._prefs, kind);
    this._prefs.kinds = { ...this._prefs.kinds, [kind]: { ...cur, ...patch } };
    this._savePrefs();
    this._renderPage();
  }

  _renderTree() {
    const list = this.$("#list");
    const tree = buildTree(this._pages, this._graph);
    const cur = this._current;
    const reveal = this._revealed !== cur; // erst beim Seitenwechsel aufklappen
    this._revealed = cur;
    this._prefs.topics = this._prefs.topics || {};
    let changed = false;
    const curKids = (tp) => tp.children.some((c) => c.path === cur) || tp.path === cur;
    const row = (it, extra = "") => `<li><div class="row ${it.path === cur ? "active" : ""}" data-path="${esc(it.path)}" ${it.path === cur ? 'aria-current="page"' : ""}>${extra}<span class="grow">${esc(it.title)}</span></div></li>`;
    const iconFor = (kind) => this._icon(ICONS[kind] || "mdi:file-document");
    // Oberpunkt: Icon, fett; der Bereich, in dem man gerade ist, ist farbig markiert, auch wenn er eingeklappt ist.
    const group = (id, icon, title, body, hasCurrent, openDefault) => {
      const open = resolveOpen(this._prefs.groups[id], reveal && hasCurrent, openDefault);
      if (reveal && hasCurrent && this._prefs.groups[id] !== true) { this._prefs.groups[id] = true; changed = true; }
      return `<li class="grp ${hasCurrent ? "cur" : ""}"><button class="ghead" data-group="${esc(id)}" aria-expanded="${open}">${this._icon(icon)}<b>${esc(title)}</b>${this._icon(open ? "mdi:chevron-up" : "mdi:chevron-down")}</button><ul class="gbody" ${open ? "" : "hidden"}>${body}</ul></li>`;
    };
    let homeBody = tree.home.map((it) => row(it, iconFor("overview"))).join("");
    if (this._byPath.has("index.md")) homeBody += row({ path: "index.md", title: this.t("all_pages") }, iconFor("index"));
    let html = group("home", "mdi:home", this.t("tree_home"), homeBody, tree.home.some((h) => h.path === cur) || cur === "index.md", true);
    if (tree.topics.length) {
      let body = "";
      for (const tp of tree.topics) {
        if (reveal && curKids(tp) && this._prefs.topics[tp.id] !== true) { this._prefs.topics[tp.id] = true; changed = true; }
        const open = this._prefs.topics[tp.id] === true;
        // Ohne eigene Themenseite führt der Pfad nur zur Landkarte: dann klappt die ganze Zeile nur auf und zu.
        const nav = isTopicNav(tp.path);
        body += `<li><div class="row ${tp.path === cur ? "active" : ""}" ${nav ? `data-path="${esc(tp.path)}"` : ""} data-topic="${esc(tp.id)}"><button class="caret" data-toggle="${esc(tp.id)}" aria-label="${esc(tp.title)}" aria-expanded="${open}">${this._icon(open ? "mdi:chevron-down" : "mdi:chevron-right")}</button><span class="grow">${esc(tp.title)}</span><span class="cnt">${tp.count}</span></div>`;
        if (open && tp.children.length) body += `<ul class="sub">${tp.children.map((c) => row(c)).join("")}</ul>`;
        body += "</li>";
      }
      html += group("topics", ICONS.project, this.t("tree_topics"), body, tree.topics.some(curKids), true);
    }
    {
      let body = this._canEdit() ? `<li><div class="row newpage" data-newpage>${this._icon("mdi:plus")}<span class="grow">${esc(this.t("cp_new"))}</span></div></li>` : "";
      let lastCat = null;
      for (const it of tree.custom) {
        if (it.category !== lastCat && it.category) body += `<li class="catlabel">${esc(it.category)}</li>`;
        lastCat = it.category;
        body += row(it, iconFor("custom"));
      }
      html += group("custom", ICONS.custom, this.t("custom"), body, tree.custom.some((it) => it.path === cur), tree.custom.length > 0);
    }
    for (const g of tree.more) {
      html += group(g.kind, ICONS[g.kind], this.t(g.kind), g.items.map((it) => row(it)).join(""), g.items.some((it) => it.path === cur), false);
    }
    if (tree.tech.length) html += group("tech", "mdi:wrench", this.t("tree_tech"), tree.tech.map((it) => row(it, iconFor("index"))).join(""), tree.tech.some((it) => it.path === cur), false);
    list.className = "tree";
    list.innerHTML = html;
    if (changed) this._savePrefs();
    const toggle = (id) => {
      this._prefs.topics[id] = this._prefs.topics[id] !== true;
      this._savePrefs();
      this._renderTree();
    };
    list.querySelector("[data-newpage]")?.addEventListener("click", () => this._newPage());
    list.querySelectorAll(".ghead").forEach((el) =>
      el.addEventListener("click", () => {
        const id = el.dataset.group;
        const open = el.getAttribute("aria-expanded") === "true";
        this._prefs.groups[id] = !open;
        this._savePrefs();
        this._renderTree();
      })
    );
    list.querySelectorAll(".row").forEach((el) =>
      el.addEventListener("click", (e) => {
        const id = el.dataset.topic;
        if (id && (e.target.closest(".caret") || !el.dataset.path)) {
          toggle(id); // Aufklappen navigiert nie
          return;
        }
        if (id) { this._prefs.topics[id] = true; this._savePrefs(); }
        if (el.dataset.path) this._open(el.dataset.path);
      })
    );
  }

  _renderList() {
    const list = this.$("#list");
    const treeMode = !this._query && !this._kind && this._pages.length > 0;
    this.$("#body").classList.toggle("treemode", treeMode);
    if (treeMode) {
      this._renderTree();
      return;
    }
    list.className = "list";
    const pages = searchPages(this._pages, this._query, this._kind);
    this.$("#count").textContent = `${pages.length} ${this.t("results")}`;
    list.innerHTML = pages.length
      ? pages
          .slice(0, 500)
          .map(
            (p) => `<li data-path="${esc(p.path)}" class="${p.path === this._current ? "active" : ""}">${this._icon(ICONS[p.kind] || "mdi:file-document")}
              <span class="text"><span class="primary">${esc(p.title)}</span><span class="secondary">${esc(this.t(p.kind))}</span></span></li>`
          )
          .join("")
      : `<li class="empty">${esc(this._pages.length ? this.t("no_results") : this.t("empty"))}</li>`;
    list.querySelectorAll("li[data-path]").forEach((li) => li.addEventListener("click", () => this._open(li.dataset.path)));
  }

  _renderPage() {
    const page = this._byPath.get(this._current) || this._byPath.get(HOME_PAGE) || this._byPath.get("index.md");
    if (this._pageEdit) {
      this.$("#page").innerHTML = this._pageEditorHtml();
      this.$("#actions").style.display = "none";
      this._renderToc([]);
      this._renderViewbar(null, []);
      this._fillPageEditor();
      return;
    }
    const editing = this._edit && page && this._edit.path === page.path;
    const rawHtml = this._articleHtml(page);
    const kp = page ? kindPrefs(this._prefs, page.kind) : { hidden: [], order: [] };
    const html = editing ? rawHtml : decoratePage(rawHtml, page, (k) => this.t(k), effectiveHidden(kp.hidden, this._prefs.simple, [slug(this.t("local_graph"))]), kp.order);
    this.$("#page").innerHTML = html;
    this._renderLocalGraph(page);
    if (!editing && page && page.kind !== "glossary") glossarize(this.$("#page"), this._glossaryTerms());
    this._hideGlossaryPop();
    const secs = editing ? [] : sectionToc(this.$("#page").innerHTML);
    this._renderToc(secs.filter((x) => !x.hidden));
    this._renderViewbar(page, secs);
    const crumbs = breadcrumbs(page, this._byPath);
    const allPages = page && page.path === HOME_PAGE && this._byPath.has("index.md");
    this.$("#crumbs").innerHTML =
      crumbs.map((c) => `<a data-path="${esc(c.path)}">${c.kind === "home" ? this._icon(ICONS.home) + esc(this.t("tab_overview")) : esc(c.title)}</a>`).join(" <span>›</span> ") +
      (allPages ? `<a data-path="index.md">${this._icon(ICONS.index)}${esc(this.t("all_pages"))}</a>` : "");
    const buttons = this._actionButtons(page);
    const box = this.$("#actions");
    box.innerHTML = this._edit && page && this._edit.path === page.path ? "" : buttons;
    box.style.display = box.innerHTML ? "flex" : "none";
    const d = this._data || {};
    const chk = this._canEdit() && page && page.meta && page.meta.note_check;
    const flash = this._flash;
    this._flash = "";
    const showSetup = this._canEdit() && page && page.path === HOME_PAGE && (this._setupOpen || !d.setup);
    this.$("#banner").innerHTML =
      (flash ? `<ha-alert alert-type="${(flash === this.t("setup_saved") || flash === this.t("setup_done_msg")) ? "success" : "warning"}">${esc(flash)}</ha-alert>` : "") +
      (showSetup ? this._setupHtml() : "") +
      (d.error ? `<ha-alert alert-type="error" title="${esc(this.t("error"))}">${esc(d.error)}</ha-alert>` : "") +
      (chk
        ? `<ha-alert alert-type="warning" title="${esc(this.t("note_check_title"))}">${esc(this.t("note_check_text").replace("{ts}", chk))}
            <div class="actions"><button class="btn" data-noteok="${esc(page.path)}">${esc(this.t("note_check_ok"))}</button></div></ha-alert>`
        : "");
    const bits = [];
    if (d.generated_at) bits.push(`${this.t("generated")}: ${d.generated_at}`);
    if (d.version) bits.push(`Auto Wiki v${d.version}`);
    if (d.backup && d.backup.enabled) bits.push(d.backup.error ? `⚠ ${this.t("backup_failed")}` : d.backup.ts ? `${this.t("backup_last")}: ${String(d.backup.ts).slice(0, 10)}` : this.t("backup_none"));
    const meta = this.$("#meta");
    meta.textContent = bits.join(" · ");
    const hint = document.createElement("div");
    hint.className = "autohint";
    hint.textContent = this.t("auto_hint");
    meta.appendChild(hint);
  }

  _setupStepList() {
    const ss = (this._data && this._data.setup_state) || {};
    return setupSteps(ss.emergency, this._data && this._data.unlabeled);
  }

  _setupHtml() {
    const ss = (this._data && this._data.setup_state) || {};
    const prev = ss.answers || {};
    const emList = ss.emergency || [];
    const unl = (this._data && this._data.unlabeled) || [];
    if (!this._setup) {
      const em = {};
      emList.forEach((s) => (em[s.heading] = s.answer || ""));
      const labels = {};
      unl.forEach((u) => (labels[u.entity_id] = u.suggestion || ""));
      this._setup = { step: 0, audience: prev.audience || "family", who: prev.who || "", idea: prev.idea || "", em, labels };
    }
    const st = this._setup;
    const steps = this._setupStepList();
    const step = Math.min(st.step || 0, steps.length - 1);
    const kind = steps[step];
    const aud = (k) => this.t("setup_aud_" + k);
    let body;
    if (kind === "who") {
      const opts = ["family", "survivors", "successor", "me"]
        .map((k) => `<option value="${k}" ${st.audience === k ? "selected" : ""}>${esc(aud(k))}</option>`)
        .join("");
      body = `<p>${esc(this.t("setup_intro"))} ${esc(this.t("setup_intro2"))}</p>
        <label class="pe-l">${esc(this.t("setup_q_who"))}<select id="su-aud" class="pe-in">${opts}</select></label>
        <label class="pe-l">${esc(this.t("setup_q_names"))}<input id="su-who" class="pe-in" maxlength="200" value="${esc(st.who)}"></label>`;
    } else if (kind === "idea") {
      body = `<label class="pe-l">${esc(this.t("setup_q_idea"))}<textarea id="su-idea" class="note" rows="5" maxlength="2000">${esc(st.idea)}</textarea></label>`;
    } else if (kind.startsWith("em:")) {
      const sec = emList[Number(kind.slice(3))];
      body = `<h3>${esc(this.t("setup_em_title"))}: ${esc(sec.heading)}</h3>
        <label class="pe-l">${esc(sec.question)}<textarea data-em="${esc(sec.heading)}" class="note" rows="4" maxlength="2000">${esc(st.em[sec.heading] || "")}</textarea></label>
        <p class="hint">${esc(this.t("setup_em_hint"))}</p>`;
    } else if (kind === "labels") {
      const labels = ((this._data && this._data.labels) || []).map((l) => `<option value="${esc(l)}"></option>`).join("");
      body = `<h3>${esc(this.t("setup_lbl_title"))}</h3><p class="hint">${esc(this.t("setup_lbl_hint"))}</p>
        <datalist id="su-labels">${labels}</datalist><ul class="unl-list">${unl
          .map((u) => `<li><div class="unl-name">${esc(u.title)}</div>
            <input class="unl-in" list="su-labels" data-lbl="${esc(u.entity_id)}" value="${esc(st.labels[u.entity_id] || "")}" placeholder="${esc(this.t("unl_placeholder"))}" aria-label="${esc(u.title)}"></li>`)
          .join("")}</ul>`;
    } else {
      const empty = esc(this.t("setup_empty"));
      const row = (k, v) => `<li><b>${esc(k)}:</b> ${v ? esc(v) : empty}</li>`;
      const p = ss.progress || {};
      const emFilled = emList.filter((s) => (st.em[s.heading] || "").trim()).length;
      const lblCount = unl.filter((u) => (st.labels[u.entity_id] || "").trim()).length;
      const examples = (p.notes_examples || []).map((n) => `<li><a href="#" data-su="open" data-path="${esc(n.path)}">${esc(n.title)}</a></li>`).join("");
      body = `<h3>${esc(this.t("setup_summary"))}</h3><p class="hint">${esc(this.t("setup_summary_hint"))}</p><ul>
        ${row(this.t("setup_c_who"), aud(st.audience) + (st.who ? ` (${st.who})` : ""))}${row(this.t("setup_c_idea"), st.idea)}
        ${emList.map((s) => row(s.heading, st.em[s.heading])).join("")}</ul>
        <h3>${esc(this.t("setup_progress"))}</h3><ul>
        <li>${esc(this.t("setup_p_vision"))}: ${esc(this.t(st.idea.trim() || p.vision ? "setup_yes" : "setup_no"))}</li>
        ${emList.length ? `<li>${esc(this.t("setup_p_em").replace("{a}", emFilled).replace("{b}", emList.length))}</li>` : ""}
        ${unl.length ? `<li>${esc(this.t("setup_p_lbl").replace("{n}", lblCount))}</li>` : ""}
        <li>${p.notes_missing ? esc(this.t("setup_p_notes").replace("{n}", p.notes_missing)) + `<ul>${examples}</ul>` : esc(this.t("setup_p_notes_ok"))}</li></ul>`;
    }
    const last = step === steps.length - 1;
    const dis = st.busy ? "disabled" : "";
    return `<ha-card class="setup"><h2>${esc(this.t("setup_title"))}</h2>
      <p class="hint">${esc(this.t("setup_step").replace("{n}", step + 1).replace("{m}", steps.length))}</p>
      ${st.error ? `<ha-alert alert-type="error">${esc(st.error)}</ha-alert>` : ""}${body}
      <div class="actions">
      ${step > 0 ? `<button class="btn" data-su="back" ${dis}>${esc(this.t("setup_back"))}</button>` : ""}
      ${last ? `<button class="btn primary" data-su="save" ${dis}>${esc(this.t(st.busy ? "saving" : "setup_finish"))}</button>` : `<button class="btn primary" data-su="next" ${dis}>${esc(this.t("setup_next"))}</button>`}
      <button class="btn" data-su="${this._data && this._data.setup ? "cancel" : "skip"}" ${dis}>${esc(this.t("setup_later"))}</button></div></ha-card>`;
  }

  async _setupSubmit(skip) {
    const st = this._setup;
    if (!st || st.busy) return;
    st.busy = true;
    st.error = "";
    this._renderPage();
    try {
      await this._hass.callWS({ type: "ha_auto_wiki/setup", skip, audience: st.audience, who: st.who, idea: st.idea, emergency: skip ? {} : st.em });
      const failed = [];
      if (!skip) {
        const known = new Set((this._data && this._data.labels) || []);
        for (const u of (this._data && this._data.unlabeled) || []) {
          const label = (st.labels[u.entity_id] || "").trim();
          if (!label) continue;
          try {
            await this._hass.callWS({ type: "ha_auto_wiki/set_label", entity_id: u.entity_id, label, create: !known.has(label) });
            known.add(label);
          } catch (err) {
            failed.push(u.title);
          }
        }
      }
      this._setupOpen = false;
      this._setup = null;
      this._flash = skip ? this.t("setup_saved") : failed.length ? this.t("setup_lbl_failed").replace("{t}", failed.join(", ")) : this.t("setup_done_msg");
      await this._load();
    } catch (err) {
      st.busy = false;
      st.error = String(err?.message || err?.code || err);
      this._renderPage();
    }
  }

  _glossaryTerms() {
    const g = this._byPath && this._byPath.get("glossary.md");
    return (g && g.meta && g.meta.terms) || [];
  }

  _hideGlossaryPop() {
    const pop = this.$("#glpop");
    if (pop) pop.hidden = true;
  }

  _showGlossary(span) {
    const pop = this.$("#glpop");
    const term = this._glossaryTerms().find((x) => x.key === span.dataset.gl);
    if (!pop || !term) return;
    if (!pop.hidden && pop.dataset.key === term.key) {
      pop.hidden = true;
      return;
    }
    pop.dataset.key = term.key;
    pop.innerHTML = `<strong>${esc(span.textContent)}</strong><p>${esc(term.text)}</p><a href="#" data-href="glossary.md">${esc(this.t("gl_more"))}</a>`;
    pop.hidden = false;
    const host = this.$(".pagecard").getBoundingClientRect();
    const r = span.getBoundingClientRect();
    pop.style.top = `${Math.round(r.bottom - host.top + 6)}px`;
    pop.style.left = `${Math.max(0, Math.min(Math.round(r.left - host.left), host.width - 300))}px`;
  }

  _renderToc(items) {
    const toc = this.$("#toc");
    toc.setAttribute("aria-label", this.t("on_page"));
    const sel = this.$("#tocsel");
    if (items.length < 2) {
      toc.innerHTML = "";
      sel.hidden = true;
      return;
    }
    toc.innerHTML = `<h4>${esc(this.t("on_page"))}</h4>` + items.map((i) => `<a data-anchor="${esc(i.id)}">${esc(i.title)}</a>`).join("");
    sel.hidden = !this._narrow;
    sel.innerHTML = `<select aria-label="${esc(this.t("on_page"))}"><option value="">${esc(this.t("on_page"))}</option>${items.map((i) => `<option value="${esc(i.id)}">${esc(i.title)}</option>`).join("")}</select>`;
  }

  _renderLocalGraph(page) {
    this.$("#page").querySelector('section.sec[data-sec="verbindungen"], section.sec[data-sec="connections"]')?.remove();
    if (!page || page.kind !== "project") return;
    const g = localGraph(this._graph, page.title);
    if (!g || !g.neighbors.length) return;
    const W = 520, H = 240, cx = W / 2, cy = H / 2, R = 92;
    const n = g.neighbors.length;
    const color = (k) => NODE_COLOR[k] || "var(--primary-color)";
    const pts = g.neighbors.map((nb, i) => {
      const a = (i / n) * Math.PI * 2 - Math.PI / 2;
      return { nb, x: cx + Math.cos(a) * R * 1.6, y: cy + Math.sin(a) * R };
    });
    const svg = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(this.t("local_graph"))}">` +
      pts.map((p) => `<line class="ln" x1="${cx}" y1="${cy}" x2="${p.x.toFixed(1)}" y2="${p.y.toFixed(1)}"/>`).join("") +
      pts.map((p) => `<circle data-path="${esc(p.nb.path || "")}" cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="8" fill="${color(p.nb.kind)}"><title>${esc(p.nb.title)}</title></circle><text x="${p.x.toFixed(1)}" y="${(p.y + 20).toFixed(1)}" text-anchor="middle">${esc(String(p.nb.title).slice(0, 22))}</text>`).join("") +
      `<circle cx="${cx}" cy="${cy}" r="14" fill="var(--primary-color)"/><text x="${cx}" y="${cy - 20}" text-anchor="middle" style="font-weight:500">${esc(g.center.title)}</text></svg>`;
    const card = document.createElement("section");
    card.className = "sec";
    card.dataset.sec = slug(this.t("local_graph"));
    card.dataset.title = this.t("local_graph");
    card.hidden = effectiveHidden(kindPrefs(this._prefs, page.kind).hidden, this._prefs.simple, [card.dataset.sec]).includes(card.dataset.sec);
    const inner = document.createElement("div");
    inner.className = "lgraph";
    inner.innerHTML = `<h2>${esc(this.t("local_graph"))}</h2>${svg}`;
    card.appendChild(inner);
    card.addEventListener("click", (e) => {
      const c = e.target.closest("circle[data-path]");
      if (c && c.dataset.path && this._byPath.has(c.dataset.path.split("#")[0])) this._open(c.dataset.path);
    });
    const article = this.$("#page");
    const tech = article.querySelector(':scope > section.sec[data-sec="technische-details"], :scope > section.sec[data-sec="technical-details"]');
    article.insertBefore(card, tech || null);
  }

  // ------------------------------------------------------------ Landkarte
  _renderMap() {
    const options = [["overview/topics.md", "seg_topics"], ["overview/day.md", "seg_day"]].filter(([p]) => this._byPath.has(p));
    this.$("#seg").innerHTML = options
      .map(([p, k]) => `<button class="chip" data-page="${p}" aria-pressed="${this._mapPage === p}">${esc(this.t(k))}</button>`)
      .join("");
    const mapPage = this._byPath.get(this._mapPage);
    this.$("#map-article").innerHTML = this._articleHtml(mapPage);
    const mbox = this.$("#map-actions");
    mbox.innerHTML = this._edit && mapPage && this._edit.path === mapPage.path ? "" : this._actionButtons(mapPage);
    mbox.style.display = mbox.innerHTML ? "flex" : "none";
    this._renderUnlabeled();
  }

  // ---- Labels direkt in Home Assistant setzen
  _renderUnlabeled() {
    const box = this.$("#unl");
    const list = (this._data && this._data.unlabeled) || [];
    if (!box) return;
    if (this._mapPage !== "overview/topics.md" || !list.length) {
      box.hidden = true;
      return;
    }
    const labels = (this._data.labels || []).map((l) => `<option value="${esc(l)}"></option>`).join("");
    const rows = list
      .map((u, i) => {
        const hint = u.suggestion ? this.t("unl_sug_basis_" + u.basis) + (u.label_exists ? "" : ` (${this.t("unl_sug_new")})`) : "";
        return `<li data-i="${i}">
          <input type="checkbox" class="unl-sel" aria-label="${esc(u.title)}">
          <div class="unl-name"><a href="#" data-href="${esc(u.path)}">${esc(u.title)}</a>
            <span class="unl-hint">${esc(hint)}</span></div>
          <input class="unl-in" list="unl-labels" value="${esc(u.suggestion || "")}" placeholder="${esc(this.t("unl_placeholder"))}" aria-label="${esc(this.t("unl_placeholder"))}">
          <button class="btn primary" data-act="set">${esc(this.t("unl_apply"))}</button>
          <a class="unl-ha" href="#" data-href="${esc(u.ha_url)}">${esc(this.t("unl_open_ha"))}</a>
          <span class="unl-msg" role="status"></span>
        </li>`;
      })
      .join("");
    const withSug = list.filter((u) => u.suggestion).length;
    box.hidden = false;
    box.innerHTML = `<h2>${esc(this.t("unl_title"))}</h2><p>${esc(this.t("unl_intro"))}</p>
      ${withSug ? `<div class="actions"><button class="btn" data-act="all">${esc(this.t("unl_apply_all"))} (${withSug})</button></div>` : ""}
      <div class="unl-bulk"><label><input type="checkbox" id="unl-all"> ${esc(this.t("unl_select_all"))}</label>
        <input class="unl-in" id="unl-bulk-in" list="unl-labels" placeholder="${esc(this.t("unl_bulk_ph"))}">
        <button class="btn primary" data-act="bulk">${esc(this.t("unl_bulk_apply"))}</button><span class="unl-msg" id="unl-bulk-msg" role="status"></span></div>
      <datalist id="unl-labels">${labels}</datalist><ul class="unl-list">${rows}</ul>`;
    if (!this._unlWired) {
      this._unlWired = true;
      box.addEventListener("change", (e) => {
        if (e.target.id === "unl-all") box.querySelectorAll(".unl-sel").forEach((c) => (c.checked = e.target.checked));
      });
      box.addEventListener("click", (e) => {
        const nav = e.target.closest("a[data-href]");
        if (nav) {
          e.preventDefault();
          const h = nav.dataset.href;
          if (h.startsWith("/")) this._navigateHA(h);
          else this._open(h);
          return;
        }
        const act = e.target.closest("button[data-act]");
        if (!act) return;
        if (act.dataset.act === "all") this._applyAllLabels();
        else if (act.dataset.act === "bulk") this._applyBulk();
        else {
          const li = act.closest("li");
          this._setLabel(Number(li.dataset.i), li.querySelector("input").value.trim());
        }
      });
    }
  }

  async _setLabel(index, label) {
    const u = (this._data.unlabeled || [])[index];
    const li = this.$("#unl")?.querySelector(`li[data-i="${index}"]`);
    if (!u || !label) return false;
    const msg = li?.querySelector(".unl-msg");
    const exists = (this._data.labels || []).some((l) => l.toLowerCase() === label.toLowerCase());
    if (li) li.querySelector("button").disabled = true;
    try {
      await this._hass.callWS({ type: "ha_auto_wiki/set_label", entity_id: u.entity_id, label, create: !exists });
      u.done = true;
      if (!exists) this._data.labels = [...(this._data.labels || []), label];
      if (msg) msg.textContent = "✓ " + this.t("unl_done");
      if (li) li.classList.add("done");
      return true;
    } catch (err) {
      if (li) li.querySelector("button").disabled = false;
      if (msg) msg.textContent = String(err?.message || err?.code || err);
      return false;
    }
  }

  async _applyBulk() {
    const box = this.$("#unl");
    const label = box.querySelector("#unl-bulk-in").value.trim();
    const msg = box.querySelector("#unl-bulk-msg");
    const idx = [...box.querySelectorAll("li")].filter((li) => li.querySelector(".unl-sel")?.checked).map((li) => Number(li.dataset.i));
    if (!label || !idx.length) {
      msg.textContent = this.t("unl_bulk_need");
      return;
    }
    let ok = 0;
    for (const i of idx) if (await this._setLabel(i, label)) ok++;
    msg.textContent = `✓ ${ok}/${idx.length}`;
  }

  async _applyAllLabels() {
    const list = this._data.unlabeled || [];
    for (let i = 0; i < list.length; i++) {
      if (list[i].suggestion && !list[i].done) await this._setLabel(i, list[i].suggestion);
    }
  }

  // ------------------------------------------------------------ Diagramm
  _wireDiagram() {
    const svg = this.$("#graph");
    this._pointers = new Map();
    svg.addEventListener("pointerdown", (e) => {
      svg.setPointerCapture?.(e.pointerId);
      this._pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      const nodeEl = e.target.closest?.(".gnode");
      this._drag = { id: nodeEl?.dataset.id || null, moved: 0, last: { x: e.clientX, y: e.clientY } };
      if (this._pointers.size === 2) this._pinch = this._pinchDistance();
    });
    svg.addEventListener("pointermove", (e) => {
      if (!this._pointers.has(e.pointerId)) return;
      const prev = this._pointers.get(e.pointerId);
      this._pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (this._pointers.size === 2) {
        const dist = this._pinchDistance();
        if (this._pinch) this._zoomAt(dist / this._pinch, ...this._pinchCenter());
        this._pinch = dist;
        return;
      }
      const dx = e.clientX - prev.x;
      const dy = e.clientY - prev.y;
      if (!this._drag) return;
      this._drag.moved += Math.abs(dx) + Math.abs(dy);
      if (this._drag.id && this._pos?.has(this._drag.id)) {
        const p = this._pos.get(this._drag.id);
        p.x += dx / this._vp.k;
        p.y += dy / this._vp.k;
        this._updateNode(this._drag.id);
      } else {
        this._vp.x += dx;
        this._vp.y += dy;
        svg.classList.add("panning");
        this._applyViewport();
      }
    });
    const end = (e) => {
      this._pointers.delete(e.pointerId);
      this._pinch = null;
      svg.classList.remove("panning");
      const d = this._drag;
      this._drag = null;
      if (d && d.moved < 5 && e.type === "pointerup") this._select(d.id);
    };
    svg.addEventListener("pointerup", end);
    svg.addEventListener("pointercancel", end);
    svg.addEventListener("wheel", (e) => {
      e.preventDefault();
      this._zoomAt(e.deltaY < 0 ? 1.15 : 1 / 1.15, e.clientX, e.clientY);
    }, { passive: false });
    this.$("#zin").addEventListener("click", () => this._zoomCenter(1.3));
    this.$("#zout").addEventListener("click", () => this._zoomCenter(1 / 1.3));
    this.$("#zfit").addEventListener("click", () => this._fit());
    this.$("#gsearch").addEventListener("input", (e) => this._findNode(e.target.value));
    this.$("#gkinds").addEventListener("click", (e) => {
      const b = e.target.closest("[data-kind]");
      if (!b) return;
      const k = b.dataset.kind;
      if (this._kinds.has(k)) this._kinds.delete(k);
      else this._kinds.add(k);
      this._sel = null;
      this._relayout = true;
      this._renderDiagram();
    });
    this.$("#dinfo").addEventListener("click", (e) => {
      const open = e.target.closest("[data-open]");
      if (open) this._open(open.dataset.open);
      const sel = e.target.closest("[data-select]");
      if (sel) this._select(sel.dataset.select, true);
    });
    this.$("#zfull").addEventListener("click", () => this._toggleFullscreen());
    this.shadowRoot.addEventListener("fullscreenchange", () => this._sizeSvg());
    if (typeof ResizeObserver !== "undefined") {
      new ResizeObserver(() => {
        if (this._tab === "diagram") this._sizeSvg();
      }).observe(this.$("#dstage"));
    }
  }

  _pinchDistance() {
    const [a, b] = [...this._pointers.values()];
    return Math.hypot(a.x - b.x, a.y - b.y) || 1;
  }

  _pinchCenter() {
    const [a, b] = [...this._pointers.values()];
    return [(a.x + b.x) / 2, (a.y + b.y) / 2];
  }

  _toggleFullscreen() {
    const stage = this.$("#dstage");
    if (stage.classList.contains("fs")) {
      stage.classList.remove("fs");
    } else if (document.fullscreenElement) {
      document.exitFullscreen?.();
    } else if (stage.requestFullscreen) {
      stage.requestFullscreen().catch(() => stage.classList.add("fs"));
    } else {
      stage.classList.add("fs");
    }
    setTimeout(() => this._sizeSvg(), 50);
  }

  _sizeSvg() {
    const svg = this.$("#graph");
    const r = svg.getBoundingClientRect();
    if (r.width > 0) svg.setAttribute("viewBox", `0 0 ${Math.round(r.width)} ${Math.round(r.height)}`);
  }

  _applyViewport() {
    const g = this.$("#viewport");
    if (g) g.setAttribute("transform", `translate(${this._vp.x} ${this._vp.y}) scale(${this._vp.k})`);
    this._updateLabels();
  }

  _zoomAt(factor, clientX, clientY) {
    const r = this.$("#graph").getBoundingClientRect();
    const px = clientX - r.left;
    const py = clientY - r.top;
    const k = Math.min(6, Math.max(0.15, this._vp.k * factor));
    const f = k / this._vp.k;
    this._vp.x = px - (px - this._vp.x) * f;
    this._vp.y = py - (py - this._vp.y) * f;
    this._vp.k = k;
    this._applyViewport();
  }

  _zoomCenter(factor) {
    const r = this.$("#graph").getBoundingClientRect();
    this._zoomAt(factor, r.left + r.width / 2, r.top + r.height / 2);
  }

  _fit() {
    if (!this._pos || !this._pos.size) return;
    const r = this.$("#graph").getBoundingClientRect();
    let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
    for (const p of this._pos.values()) {
      minX = Math.min(minX, p.x); maxX = Math.max(maxX, p.x);
      minY = Math.min(minY, p.y); maxY = Math.max(maxY, p.y);
    }
    const pad = 40;
    const k = Math.min((r.width - pad * 2) / Math.max(maxX - minX, 1), (r.height - pad * 2) / Math.max(maxY - minY, 1), 2.5);
    this._vp = { k, x: r.width / 2 - ((minX + maxX) / 2) * k, y: r.height / 2 - ((minY + maxY) / 2) * k };
    this._applyViewport();
  }

  _renderDiagram() {
    const kinds = this.$("#gkinds");
    const present = new Set((this._graph.nodes || []).map((n) => n.kind));
    kinds.innerHTML = NODE_KINDS.filter((k) => present.has(k))
      .map((k) => `<button class="chip" data-kind="${k}" aria-pressed="${this._kinds.has(k)}"><span class="legend-dot" style="background:${NODE_COLOR[k]}"></span>${esc(this.t("k_" + k))}</button>`)
      .join("");
    const svg = this.$("#graph");
    const { nodes, edges } = visibleGraph(this._graph, this._kinds);
    this._vis = { nodes, edges };
    this._sizeSvg();
    if (!nodes.length) {
      svg.innerHTML = `<text x="50%" y="50%" text-anchor="middle" class="glabel">${esc(this.t("no_graph"))}</text>`;
      this._pos = new Map();
      return;
    }
    if (this._relayout || !this._pos) {
      this._pos = layoutGraph(nodes, edges, { width: 1000, height: 700 });
      this._relayout = false;
      this._needFit = true;
    }
    svg.innerHTML = `<g id="viewport">
      <g id="edges">${edges.map((e, i) => `<line class="gedge" data-i="${i}" data-s="${esc(e.source)}" data-t="${esc(e.target)}"></line>`).join("")}</g>
      <g id="nodes">${nodes.map((n) => `<path class="gnode" data-id="${esc(n.id)}" fill="${NODE_COLOR[n.kind]}"><title>${esc(n.title)}</title></path>`).join("")}</g>
      <g id="labels">${nodes.map((n) => `<text class="glabel ${n.kind}" data-id="${esc(n.id)}">${esc(n.title.length > 30 ? n.title.slice(0, 29) + "…" : n.title)}</text>`).join("")}</g>
    </g>`;
    for (const n of nodes) this._updateNode(n.id);
    if (this._needFit) {
      this._needFit = false;
      this._fit();
    } else this._applyViewport();
    this._renderInfo();
  }

  _updateNode(id) {
    const p = this._pos.get(id);
    const node = this._vis.nodes.find((n) => n.id === id);
    if (!p || !node) return;
    const root = this.shadowRoot;
    const el = root.querySelector(`.gnode[data-id="${CSS.escape(id)}"]`);
    if (el) el.setAttribute("d", nodeShape(node.kind, p.x, p.y, NODE_SIZE[node.kind] || 7));
    const label = root.querySelector(`.glabel[data-id="${CSS.escape(id)}"]`);
    if (label) {
      label.setAttribute("x", p.x + (NODE_SIZE[node.kind] || 7) + 4);
      label.setAttribute("y", p.y + 4);
    }
    root.querySelectorAll(`.gedge[data-s="${CSS.escape(id)}"], .gedge[data-t="${CSS.escape(id)}"]`).forEach((line) => {
      const a = this._pos.get(line.dataset.s);
      const b = this._pos.get(line.dataset.t);
      if (a && b) {
        line.setAttribute("x1", a.x); line.setAttribute("y1", a.y);
        line.setAttribute("x2", b.x); line.setAttribute("y2", b.y);
      }
    });
  }

  _select(id, center = false) {
    this._sel = id && id !== this._sel ? id : center ? id : null;
    if (center && this._sel && this._pos?.has(this._sel)) {
      const r = this.$("#graph").getBoundingClientRect();
      const p = this._pos.get(this._sel);
      this._vp.x = r.width / 2 - p.x * this._vp.k;
      this._vp.y = r.height / 2 - p.y * this._vp.k;
      this._applyViewport();
    }
    this._renderInfo();
  }

  _updateLabels() {
    const root = this.shadowRoot;
    const sel = this._sel;
    const near = sel ? neighborsOf(this._vis?.edges || [], sel) : null;
    root.querySelectorAll(".glabel[data-id]").forEach((l) => {
      const id = l.dataset.id;
      const isTopic = l.classList.contains("topic");
      const show = isTopic || this._vp.k > 1.4 || id === sel || (near && near.has(id));
      l.style.display = show ? "" : "none";
      l.classList.toggle("dim", !!sel && id !== sel && !(near && near.has(id)));
    });
    root.querySelectorAll(".gnode").forEach((n) => n.classList.toggle("dim", !!sel && n.dataset.id !== sel && !(near && near.has(n.dataset.id))));
    root.querySelectorAll(".gedge").forEach((e) => {
      const hot = !!sel && (e.dataset.s === sel || e.dataset.t === sel);
      e.classList.toggle("hot", hot);
      e.classList.toggle("dim", !!sel && !hot);
    });
  }

  _renderInfo() {
    this._updateLabels();
    const box = this.$("#dinfo");
    const node = (this._vis?.nodes || []).find((n) => n.id === this._sel);
    if (!node) {
      box.hidden = true;
      return;
    }
    const near = [...neighborsOf(this._vis.edges, node.id)].map((id) => this._vis.nodes.find((n) => n.id === id)).filter(Boolean);
    near.sort((a, b) => a.title.localeCompare(b.title));
    const page = nodeTarget(node, this._pages);
    box.innerHTML = `<h3>${esc(node.title)}</h3><div class="kind">${esc(this.t("k_" + node.kind))}</div>
      ${near.length ? `<div class="kind">${esc(this.t("connected"))} (${near.length})</div><ul>${near.slice(0, 40).map((n) => `<li><a href="#" data-select="${esc(n.id)}" style="color:var(--primary-color)">${esc(n.title)}</a></li>`).join("")}</ul>` : ""}
      ${page ? `<button class="btn" data-open="${esc(page)}">${this._icon("mdi:book-open-page-variant")}${esc(this.t("open_page"))}</button>` : ""}`;
    box.hidden = false;
  }

  _findNode(text) {
    const q = text.trim().toLowerCase();
    if (!q) return;
    const hit = (this._vis?.nodes || []).find((n) => n.title.toLowerCase().includes(q));
    if (hit) this._select(hit.id, true);
  }
}

if (typeof customElements !== "undefined") {
  customElements.define("ha-auto-wiki-panel", HaAutoWikiPanel);
}
if (typeof module !== "undefined") {
  module.exports = { resolveOpen, setupSteps, applyFormat, effectiveHidden, TECH_SECTIONS, glossarize, previewHtml, buildTree, applyOrder, moveSection, moveBefore, nodeTarget, isTopicNav, sectionToc, decoratePage, localGraph, sectionBody, editableText, renderMarkdown, searchPages, breadcrumbs, resolvePath, slug, UI, ICONS, KINDS, layoutGraph, visibleGraph, neighborsOf, NODE_KINDS, DEFAULT_KINDS };
}
