// Auto Wiki – read-only Seitenleisten-Panel mit Suche.
// Bewusst ohne Build-Schritt und ohne externe Abhängigkeiten.

const UI = {
  de: {
    search: "Suchen …",
    all: "Alle",
    home: "Start",
    automation: "Automationen",
    script: "Skripte",
    dashboard: "Dashboards",
    area: "Bereiche",
    integration: "Integrationen",
    project: "Projekte",
    index: "Übersichten",
    glossary: "Glossar",
    rebuild: "Neu erzeugen",
    rebuilding: "Wird erzeugt …",
    empty: "Noch keine Seiten. Das Wiki wird kurz nach dem Start erzeugt.",
    results: "Treffer",
    generated: "Stand",
    error: "Fehler beim letzten Lauf",
    menu: "Menü",
  },
  en: {
    search: "Search …",
    all: "All",
    home: "Home",
    automation: "Automations",
    script: "Scripts",
    dashboard: "Dashboards",
    area: "Areas",
    integration: "Integrations",
    project: "Projects",
    index: "Overviews",
    glossary: "Glossary",
    rebuild: "Rebuild",
    rebuilding: "Rebuilding …",
    empty: "No pages yet. The wiki is generated shortly after startup.",
    results: "results",
    generated: "As of",
    error: "Error in last run",
    menu: "Menu",
  },
};

const KINDS = ["automation", "script", "dashboard", "project", "area", "integration", "glossary", "index"];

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

// Kleiner Markdown-Renderer für genau das, was der Generator erzeugt.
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
      let html = "<table><thead><tr>" + cells(rows[0]).map((c) => `<th>${c}</th>`).join("") + "</tr></thead><tbody>";
      for (const r of rows.slice(2)) html += "<tr>" + cells(r).map((c) => `<td>${c}</td>`).join("") + "</tr>";
      out.push(html + "</tbody></table>");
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

class HaAutoWikiPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._pages = [];
    this._byPath = new Map();
    this._current = "index.md";
    this._query = "";
    this._kind = "";
    this._loaded = false;
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) {
      this._renderShell();
      this._load();
    }
  }

  set panel(panel) {
    this._panel = panel;
  }

  set narrow(narrow) {
    this._narrow = narrow;
    this.toggleAttribute("narrow", !!narrow);
  }

  get lang() {
    const fromHass = (this._hass?.language || "en").slice(0, 2);
    return this._data?.language || (UI[fromHass] ? fromHass : "en");
  }

  t(key) {
    return (UI[this.lang] || UI.en)[key] || key;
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
    this._loaded = true;
    this._renderShell();
    this._renderList();
    this._renderPage();
  }

  async _rebuild() {
    const btn = this.shadowRoot.querySelector("#rebuild");
    btn.disabled = true;
    btn.textContent = this.t("rebuilding");
    try {
      await this._hass.callService("ha_auto_wiki", "rebuild_now", {});
    } finally {
      await this._load();
    }
  }

  _open(rawPath) {
    const [path, anchor] = String(rawPath).split("#");
    if (!this._byPath.has(path)) return;
    this._current = path;
    history.replaceState(null, "", `#page=${encodeURIComponent(path)}`);
    this._renderPage();
    this._renderList();
    const main = this.shadowRoot.querySelector("main");
    main.scrollTop = 0;
    if (anchor) {
      const target = [...this.shadowRoot.querySelectorAll("article h2")].find((h) => slug(h.textContent) === anchor);
      if (target) target.scrollIntoView();
    }
  }

  _filtered() {
    const q = this._query.trim().toLowerCase();
    const terms = q.split(/\s+/).filter(Boolean);
    let pages = this._pages.filter((p) => p.kind !== "home");
    if (this._kind) pages = pages.filter((p) => p.kind === this._kind);
    if (!terms.length) return pages.filter((p) => p.kind !== "index" || this._kind === "index");
    const scored = [];
    for (const p of pages) {
      const title = p.title.toLowerCase();
      const text = p.text.toLowerCase();
      if (!terms.every((t) => title.includes(t) || text.includes(t))) continue;
      const score = terms.reduce((s, t) => s + (title.includes(t) ? 10 : 0) + (text.split(t).length - 1), 0);
      scored.push([score, p]);
    }
    scored.sort((a, b) => b[0] - a[0] || a[1].title.localeCompare(b[1].title));
    return scored.map((s) => s[1]);
  }

  _renderShell() {
    const root = this.shadowRoot;
    const meta = this._data
      ? `${this.t("generated")}: ${esc(this._data.generated_at || "–")}` +
        (this._data.error ? ` · <span class="err">${this.t("error")}: ${esc(this._data.error)}</span>` : "")
      : "";
    root.innerHTML = `
      <style>
        :host { display:block; height:100%; background:var(--primary-background-color); color:var(--primary-text-color);
                font-family:var(--paper-font-body1_-_font-family, Roboto, sans-serif); }
        .toolbar { display:flex; align-items:center; gap:12px; height:56px; padding:0 16px; box-sizing:border-box;
                   background:var(--app-header-background-color, var(--primary-color)); color:var(--app-header-text-color, #fff); }
        .toolbar h1 { font-size:20px; font-weight:400; margin:0; flex:1; cursor:pointer; }
        .toolbar button { background:transparent; color:inherit; border:1px solid currentColor; border-radius:4px; padding:6px 12px; cursor:pointer; }
        .wrap { display:flex; height:calc(100% - 56px); }
        aside { width:320px; min-width:240px; border-right:1px solid var(--divider-color); display:flex; flex-direction:column;
                background:var(--card-background-color); }
        aside .filters { padding:12px; display:flex; flex-direction:column; gap:8px; border-bottom:1px solid var(--divider-color); }
        input, select { font:inherit; padding:8px; border-radius:4px; border:1px solid var(--divider-color);
                        background:var(--primary-background-color); color:var(--primary-text-color); }
        .count { font-size:12px; color:var(--secondary-text-color); }
        ul.list { list-style:none; margin:0; padding:0; overflow:auto; flex:1; }
        ul.list li { padding:8px 12px; cursor:pointer; border-bottom:1px solid var(--divider-color); }
        ul.list li:hover { background:var(--secondary-background-color); }
        ul.list li.active { background:var(--primary-color); color:var(--text-primary-color, #fff); }
        ul.list li small { display:block; opacity:.7; font-size:11px; }
        main { flex:1; overflow:auto; padding:16px 32px 48px; }
        main .meta { font-size:12px; color:var(--secondary-text-color); margin-bottom:8px; }
        .err { color:var(--error-color); }
        article { max-width:960px; line-height:1.5; }
        article h1 { font-size:28px; font-weight:400; }
        article h2 { margin-top:28px; border-bottom:1px solid var(--divider-color); padding-bottom:4px; font-weight:500; }
        article a { color:var(--primary-color); }
        article code { background:var(--secondary-background-color); padding:1px 4px; border-radius:3px; font-size:90%; }
        article pre { background:var(--secondary-background-color); padding:12px; overflow:auto; border-radius:4px; }
        article pre code { background:none; padding:0; }
        article table { border-collapse:collapse; width:100%; font-size:14px; }
        article th, article td { border:1px solid var(--divider-color); padding:4px 8px; text-align:left; vertical-align:top; }
        article details { margin-top:16px; }
        :host([narrow]) aside { display:none; }
        :host([narrow]) .wrap.menu aside { display:flex; width:100%; }
        :host([narrow]) .wrap.menu main { display:none; }
        #menu { display:none; }
        :host([narrow]) #menu { display:inline-block; }
      </style>
      <div class="toolbar">
        <button id="menu">${this.t("menu")}</button>
        <h1 id="home">📖 ${esc(this._data?.home_title || "Wiki")}</h1>
        <button id="rebuild">${this.t("rebuild")}</button>
      </div>
      <div class="wrap">
        <aside>
          <div class="filters">
            <input id="search" type="search" placeholder="${this.t("search")}" value="${esc(this._query)}">
            <select id="kind">
              <option value="">${this.t("all")}</option>
              ${KINDS.map((k) => `<option value="${k}" ${this._kind === k ? "selected" : ""}>${this.t(k)}</option>`).join("")}
            </select>
            <span class="count" id="count"></span>
          </div>
          <ul class="list" id="list"></ul>
        </aside>
        <main><div class="meta">${meta}</div><article id="page"></article></main>
      </div>`;
    root.querySelector("#search").addEventListener("input", (e) => {
      this._query = e.target.value;
      this._renderList();
    });
    root.querySelector("#kind").addEventListener("change", (e) => {
      this._kind = e.target.value;
      this._renderList();
    });
    root.querySelector("#rebuild").addEventListener("click", () => this._rebuild());
    root.querySelector("#home").addEventListener("click", () => this._open("index.md"));
    root.querySelector("#menu").addEventListener("click", () => root.querySelector(".wrap").classList.toggle("menu"));
    root.querySelector("#page").addEventListener("click", (e) => {
      const a = e.target.closest("a[data-href]");
      if (!a) return;
      e.preventDefault();
      const target = resolvePath(this._current, a.dataset.href);
      if (target) this._open(target);
      else window.open(a.dataset.href, "_blank", "noopener");
    });
  }

  _renderList() {
    const root = this.shadowRoot;
    const list = root.querySelector("#list");
    if (!list) return;
    const pages = this._filtered();
    root.querySelector("#count").textContent = `${pages.length} ${this.t("results")}`;
    list.innerHTML = pages
      .slice(0, 500)
      .map((p) => `<li data-path="${esc(p.path)}" class="${p.path === this._current ? "active" : ""}">${esc(p.title)}<small>${this.t(p.kind)}</small></li>`)
      .join("");
    list.querySelectorAll("li").forEach((li) =>
      li.addEventListener("click", () => {
        root.querySelector(".wrap").classList.remove("menu");
        this._open(li.dataset.path);
      })
    );
  }

  _renderPage() {
    const el = this.shadowRoot.querySelector("#page");
    if (!el) return;
    const page = this._byPath.get(this._current) || this._byPath.get("index.md");
    el.innerHTML = page ? renderMarkdown(page.text) : `<p>${this.t("empty")}</p>`;
  }
}

customElements.define("ha-auto-wiki-panel", HaAutoWikiPanel);
