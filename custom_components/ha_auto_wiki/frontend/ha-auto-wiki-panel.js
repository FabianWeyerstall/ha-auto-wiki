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
    rebuild: "Neu erzeugen",
    rebuilding: "Wird erzeugt …",
    empty: "Noch keine Seiten. Das Wiki wird kurz nach dem Start erzeugt.",
    no_results: "Keine Treffer.",
    results: "Treffer",
    generated: "Stand",
    error: "Fehler beim letzten Lauf",
    back: "Zurück",
    open_ha: "In Home Assistant öffnen",
    pages: "Seiten",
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
    rebuild: "Rebuild",
    rebuilding: "Rebuilding …",
    empty: "No pages yet. The wiki is generated shortly after startup.",
    no_results: "No results.",
    results: "results",
    generated: "As of",
    error: "Error in last run",
    back: "Back",
    open_ha: "Open in Home Assistant",
    pages: "pages",
  },
};

const KINDS = ["overview", "automation", "script", "dashboard", "project", "area", "integration", "glossary", "index"];

// Dieselben mdi-Icons wie in Home Assistant.
const ICONS = {
  automation: "mdi:robot",
  script: "mdi:script-text",
  dashboard: "mdi:view-dashboard",
  project: "mdi:folder-star",
  area: "mdi:sofa",
  integration: "mdi:puzzle",
  glossary: "mdi:book-alphabet",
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
  return text.replace(/\u0000(\d+)\u0000/g, (_, i) => `<code>${codes[Number(i)]}</code>`);
}

// Kleiner Markdown-Renderer für genau das, was der Generator erzeugt (inkl. „> [!NOTE]“-Hinweisboxen).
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

// Brotkrumen: Start › Typ › Seite
function breadcrumbs(page, byPath) {
  const crumbs = [];
  if (!page || page.path === "index.md") return crumbs;
  crumbs.push({ path: "index.md", kind: "home" });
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

const STYLE = `
  :host { display:block; height:100%; background:var(--primary-background-color); color:var(--primary-text-color);
          font-family:var(--ha-font-family-body, var(--paper-font-body1_-_font-family, Roboto, sans-serif)); }
  * { box-sizing:border-box; }
  .toolbar { display:flex; align-items:center; gap:4px; height:var(--header-height, 56px); padding:0 8px 0 4px;
             background:var(--app-header-background-color, var(--primary-color)); color:var(--app-header-text-color, var(--text-primary-color, #fff));
             box-shadow:var(--mdc-top-app-bar-fixed-box-shadow, 0 2px 4px rgba(0,0,0,.14)); position:relative; z-index:2; }
  .toolbar .title { font-size:var(--ha-font-size-xl, 20px); font-weight:var(--ha-font-weight-normal, 400); flex:1; margin-left:4px;
                    white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
  .toolbar ha-icon-button, .toolbar ha-menu-button { --mdc-icon-button-size:48px; color:inherit; }
  .body { display:flex; height:calc(100% - var(--header-height, 56px)); }
  .nav { width:340px; min-width:260px; display:flex; flex-direction:column; gap:8px; padding:8px; overflow:auto; }
  .content { flex:1; overflow:auto; padding:8px 8px 48px; }
  .content .inner { max-width:1000px; margin:0 auto; }
  :host([narrow]) .body[data-view="page"] .nav { display:none; }
  :host([narrow]) .body[data-view="list"] .content { display:none; }
  :host([narrow]) .nav { width:100%; }
  .searchbox { display:block; width:100%; }
  input.search { width:100%; height:56px; padding:20px 16px 4px 48px; border:none; border-bottom:1px solid var(--divider-color);
                 border-radius:var(--ha-border-radius-sm, 4px) var(--ha-border-radius-sm, 4px) 0 0; font:inherit; font-size:16px;
                 background:var(--input-fill-color, var(--secondary-background-color)); color:var(--primary-text-color); outline:none; }
  input.search:focus { border-bottom:2px solid var(--primary-color); }
  .searchwrap { position:relative; }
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
  .actions { display:flex; flex-wrap:wrap; gap:8px; margin:8px 0; }
  .btn { display:inline-flex; align-items:center; gap:8px; height:36px; padding:0 16px; border-radius:var(--ha-border-radius-pill, 18px);
         border:1px solid var(--divider-color); background:transparent; color:var(--primary-color); font:inherit; font-weight:500; cursor:pointer; }
  .btn ha-icon { --mdc-icon-size:18px; }
  .btn[disabled] { opacity:.5; cursor:default; }
  .meta { font-size:12px; color:var(--secondary-text-color); padding:8px 4px; }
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
`;

const Base = typeof HTMLElement !== "undefined" ? HTMLElement : class {};
class HaAutoWikiPanel extends Base {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._pages = [];
    this._byPath = new Map();
    this._current = "index.md";
    this._query = "";
    this._kind = "";
    this._view = "page";
    this._built = false;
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

  _syncProps() {
    const menu = this.shadowRoot.querySelector("ha-menu-button");
    if (menu) {
      menu.hass = this._hass;
      menu.narrow = this._narrow;
    }
  }

  async _load() {
    try {
      this._data = await this._hass.callWS({ type: "ha_auto_wiki/data" });
    } catch (err) {
      this._data = { pages: [], error: String(err?.message || err) };
    }
    this._pages = this._data.pages || [];
    this._byPath = new Map(this._pages.map((p) => [p.path, p]));
    const fromHash = decodeURIComponent((location.hash || "").replace(/^#page=/, ""));
    if (fromHash && this._byPath.has(fromHash)) this._current = fromHash;
    this._build();
    this._renderList();
    this._renderPage();
  }

  async _rebuild() {
    const btn = this.shadowRoot.querySelector("#rebuild");
    if (btn) btn.disabled = true;
    try {
      await this._hass.callService("ha_auto_wiki", "rebuild_now", {});
    } finally {
      await this._load();
    }
  }

  _navigateHA(path) {
    history.pushState(null, "", path);
    window.dispatchEvent(new CustomEvent("location-changed", { bubbles: true, composed: true }));
  }

  _open(rawPath) {
    const [path, anchor] = String(rawPath).split("#");
    if (!this._byPath.has(path)) return;
    this._current = path;
    this._view = "page";
    history.replaceState(null, "", `#page=${encodeURIComponent(path)}`);
    this._renderPage();
    this._renderList();
    this._updateToolbar();
    const content = this.shadowRoot.querySelector(".content");
    content.scrollTop = 0;
    if (anchor) {
      const target = [...this.shadowRoot.querySelectorAll("article h2")].find((h) => slug(h.textContent) === anchor);
      if (target) target.scrollIntoView();
    }
  }

  _icon(name) {
    return `<ha-icon icon="${name}"></ha-icon>`;
  }

  _build() {
    const root = this.shadowRoot;
    root.innerHTML = `
      <style>${STYLE}</style>
      <div class="toolbar">
        <ha-menu-button id="menu"></ha-menu-button>
        <ha-icon-button id="back" label="${esc(this.t("back"))}" hidden>${this._icon("mdi:arrow-left")}</ha-icon-button>
        <div class="title" id="title"></div>
        <ha-icon-button id="rebuild" label="${esc(this.t("rebuild"))}" title="${esc(this.t("rebuild"))}">${this._icon("mdi:refresh")}</ha-icon-button>
      </div>
      <div class="body" id="body" data-view="page">
        <div class="nav">
          <div class="searchwrap">
            ${this._icon("mdi:magnify")}
            <label for="search">${esc(this.t("search"))}</label>
            <input class="search" id="search" type="search" autocomplete="off" value="${esc(this._query)}">
          </div>
          <div class="chips" id="chips"></div>
          <div class="count" id="count"></div>
          <ha-card><ul class="list" id="list"></ul></ha-card>
        </div>
        <div class="content">
          <div class="inner">
            <div class="crumbs" id="crumbs"></div>
            <div class="banner" id="banner"></div>
            <ha-card class="pagecard"><div class="actions" id="actions"></div><article id="page"></article></ha-card>
            <div class="meta" id="meta"></div>
          </div>
        </div>
      </div>`;
    this._built = true;
    this._syncProps();
    root.querySelector("#search").addEventListener("input", (e) => {
      this._query = e.target.value;
      this._view = "list";
      this._renderList();
      this._updateToolbar();
    });
    root.querySelector("#search").addEventListener("focus", () => {
      if (this._narrow && this._view !== "list") {
        this._view = "list";
        this._updateToolbar();
      }
    });
    root.querySelector("#rebuild").addEventListener("click", () => this._rebuild());
    root.querySelector("#back").addEventListener("click", () => {
      this._view = this._view === "page" ? "list" : "page";
      this._updateToolbar();
    });
    root.querySelector("#title").addEventListener("click", () => this._open("index.md"));
    root.querySelector("#page").addEventListener("click", (e) => this._onLink(e));
    root.querySelector("#crumbs").addEventListener("click", (e) => {
      const a = e.target.closest("a[data-path]");
      if (a) this._open(a.dataset.path);
    });
    root.querySelector("#actions").addEventListener("click", (e) => {
      const b = e.target.closest("[data-ha]");
      if (b) this._navigateHA(b.dataset.ha);
      if (e.target.closest("#rebuild-btn")) this._rebuild();
    });
    this._renderChips();
    this._updateToolbar();
  }

  _onLink(e) {
    const a = e.target.closest("a[data-href]");
    if (!a) return;
    e.preventDefault();
    const href = a.dataset.href;
    if (href.startsWith("/")) {
      this._navigateHA(href); // echte Home-Assistant-Seite
      return;
    }
    const target = resolvePath(this._current, href);
    if (target) this._open(target);
    else window.open(href, "_blank", "noopener");
  }

  _updateToolbar() {
    const root = this.shadowRoot;
    const page = this._byPath.get(this._current);
    const showBack = this._narrow && this._view === "page";
    root.querySelector("#menu").hidden = showBack;
    root.querySelector("#back").hidden = !showBack;
    root.querySelector("#title").textContent = this._narrow && this._view === "page" && page && page.path !== "index.md" ? page.title : this._data?.home_title || this.t("title");
    root.querySelector("#body").dataset.view = this._view;
  }

  _renderChips() {
    const chips = this.shadowRoot.querySelector("#chips");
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

  _renderList() {
    const root = this.shadowRoot;
    const list = root.querySelector("#list");
    if (!list) return;
    const pages = searchPages(this._pages, this._query, this._kind);
    root.querySelector("#count").textContent = `${pages.length} ${this.t("results")}`;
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
    const root = this.shadowRoot;
    const el = root.querySelector("#page");
    if (!el) return;
    const page = this._byPath.get(this._current) || this._byPath.get("index.md");
    el.innerHTML = page ? renderMarkdown(page.text.replace(/^\[←[^\n]*\n+/, "")) : `<p class="empty">${esc(this.t("empty"))}</p>`;

    root.querySelector("#crumbs").innerHTML = breadcrumbs(page, this._byPath)
      .map((c) => `<a data-path="${esc(c.path)}">${c.kind === "home" ? this._icon(ICONS.home) + esc(this.t("home")) : esc(c.title)}</a>`)
      .join(" <span>›</span> ");

    const actions = [];
    if (page?.link) actions.push(`<button class="btn" data-ha="${esc(page.link)}">${this._icon("mdi:open-in-new")}${esc(this.t("open_ha"))}</button>`);
    root.querySelector("#actions").innerHTML = actions.join("");
    root.querySelector("#actions").style.display = actions.length ? "flex" : "none";

    const d = this._data || {};
    root.querySelector("#banner").innerHTML = d.error
      ? `<ha-alert alert-type="error" title="${esc(this.t("error"))}">${esc(d.error)}</ha-alert>`
      : "";
    root.querySelector("#meta").textContent = d.generated_at ? `${this.t("generated")}: ${d.generated_at}` : "";
  }
}

if (typeof customElements !== "undefined") {
  customElements.define("ha-auto-wiki-panel", HaAutoWikiPanel);
}
if (typeof module !== "undefined") {
  module.exports = { renderMarkdown, searchPages, breadcrumbs, resolvePath, slug, UI, ICONS, KINDS };
}
