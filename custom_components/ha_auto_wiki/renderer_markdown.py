"""Erzeugt aus einem :class:`Snapshot` alle Markdown-Seiten des Wikis."""

from __future__ import annotations

import logging
import re
import unicodedata
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any

from .dashboards import DashboardAnalyzer, DashboardInfo, Match, dashboard_labels, match_items
from .explain import Explainer, as_list, get_actions, get_conditions, get_triggers, short_template
from .i18n import Translator
from .model import ScriptLike, Snapshot
from .narrative import Narrator
from .custom_pages import resolve_links, slugify as cp_slugify
from .overview import build_day, build_system_map, render_big_picture, render_day, render_topics
from .patterns import detect as detect_patterns
from .quirks import HELPER_DOMAINS, collect_entities, collect_refs, scan_quirks

_LOGGER = logging.getLogger(__name__)

UMLAUTS = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss", "Ä": "ae", "Ö": "oe", "Ü": "ue"})


def slugify(text: str) -> str:
    text = str(text).translate(UMLAUTS)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return text or "x"


def service_domains(node: Any) -> set[str]:
    """Alle Dienst-Domains (light, notify, tts, …) in einer Aktionsliste."""
    found: set[str] = set()
    if isinstance(node, dict):
        for key in ("action", "service"):
            val = node.get(key)
            if isinstance(val, str) and "." in val:
                found.add(val.split(".", 1)[0])
        for val in node.values():
            found |= service_domains(val)
    elif isinstance(node, list):
        for val in node:
            found |= service_domains(val)
    return found


def natural(text: str) -> list[Any]:
    """„Rollladen 2“ vor „Rollladen 10“."""
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", text)]


def _iter_dicts(node: Any):
    if isinstance(node, dict):
        yield node
        for v in node.values():
            yield from _iter_dicts(v)
    elif isinstance(node, list):
        for v in node:
            yield from _iter_dicts(v)


def md_escape(text: Any) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


@dataclass
class Page:
    path: str
    title: str
    kind: str
    text: str
    tags: dict[str, list[str]] = field(default_factory=dict)
    link: str | None = None  # Adresse der passenden Seite in Home Assistant (Pfad)
    meta: dict[str, Any] = field(default_factory=dict)  # strukturierte Angaben für das Panel (Chips, Ablauf-Kacheln, Rohtext eigener Seiten)


@dataclass
class Analyzed:
    item: ScriptLike
    path: str
    title: str
    entities: set[str]
    quirks: list[str]
    summary: str
    errors: list[str] = field(default_factory=list)
    affected: list[tuple[str, str | None, str]] = field(default_factory=list)  # (Name, Bereich, Domain)
    purpose: list[str] = field(default_factory=list)
    patterns: list[str] = field(default_factory=list)
    narrative: list[str] = field(default_factory=list)
    watches: set[str] = field(default_factory=set)
    helpers: set[str] = field(default_factory=set)
    terms: list[str] = field(default_factory=list)

    def with_details(self, renderer: "MarkdownRenderer", errors: list[str]) -> "Analyzed":
        g = renderer._guard
        item = self.item
        self.patterns = g(errors, "patterns", renderer.find_patterns, self) or []
        self.purpose = g(errors, "purpose", renderer.derive_purpose, item, self.affected) or []
        self.narrative = g(errors, "narrative", renderer.narrator(item.kind).flow, item.config, item.kind) or []
        cfg = item.config
        trig_cond = {"t": get_triggers(cfg), "c": get_conditions(cfg)} if item.kind == "automation" else {"c": get_conditions(cfg)}
        self.watches = renderer.all_entities(list(trig_cond.values()))
        self.helpers = {e for e in self.entities if e.split(".", 1)[0] in HELPER_DOMAINS}
        self.terms = renderer.terms_for(self)
        return self


class MarkdownRenderer:
    def __init__(self, snapshot: Snapshot, ai_lookup: Any = None, custom_pages: list[Any] | None = None,
                 step_notes: dict[str, dict[str, Any]] | None = None) -> None:
        """``ai_lookup(AiInput) -> (text, model, ts) | None`` liefert zwischengespeicherte KI-Texte."""
        self.s = snapshot
        self._ai_lookup = ai_lookup
        self.ai_inputs: list[Any] = []
        self._step_notes = step_notes or {}
        self.step_infos: dict[str, list[Any]] = {}  # Seitenpfad -> Schritte (für die MCP-Werkzeuge)
        self.t = Translator(snapshot.language)
        self.ex = Explainer(
            self.t,
            snapshot.name,
            device_fn=snapshot.device_name,
            area_fn=snapshot.area_name,
            registry_fn=snapshot.entity_for_registry_id,
        )
        self.dash = DashboardAnalyzer(self.t, snapshot.name)
        self.pages: list[Page] = []
        self.custom_pages = list(custom_pages or [])
        self._by_entity: dict[str, Analyzed] = {}
        self._dash_of_entity: dict[str, list[DashboardInfo]] = {}
        self._dash_labels: dict[str, list[str]] = {}

    # ------------------------------------------------------------ Grundlagen
    @staticmethod
    def rel(from_path: str, to_path: str) -> str:
        depth = from_path.count("/")
        return "../" * depth + to_path

    def link(self, from_path: str, to_path: str, title: str) -> str:
        return f"[{md_escape(title).replace(']', ')')}]({self.rel(from_path, to_path)})"

    def footer(self) -> list[str]:
        return [
            "",
            f"_{self.t('generated_at', ts=self.s.generated_at)}_",
            "",
            f"## {self.t('notes_heading')}",
            "",
            self.t("notes_placeholder"),
            "",
        ]

    def add(self, path: str, title: str, kind: str, body: list[str], link: str | None = None,
            meta: dict[str, Any] | None = None, **tags: list[str]) -> None:
        head = [f"# {title}", ""]
        if path != "index.md":
            head.insert(0, self.link(path, "index.md", self.t("back_home")) + "\n")
        self.pages.append(Page(path, title, kind, "\n".join(head + body + self.footer()), tags, link, meta or {}))

    def entity_table(self, entity_ids: list[str] | set[str]) -> list[str]:
        if not entity_ids:
            return [self.t("none")]
        t = self.t
        # IDs, die HA nicht kennt, nicht als Rohzeilen zeigen, sondern eingeklappt am Ende.
        known = [e for e in entity_ids if e in self.s.entities]
        unknown = sorted(e for e in entity_ids if e not in self.s.entities)
        rows: list[str] = []
        if known:
            rows = [
                f"| {t('table_name')} | {t('table_entity')} | {t('table_area')} | {t('table_integration')} |",
                "|---|---|---|---|",
            ]
            for eid in sorted(known, key=lambda e: natural(self.s.info(e).name)):
                info = self.s.info(eid)
                rows.append(f"| {md_escape(info.name)} | `{eid}` | {md_escape(info.area or '—')} | {md_escape(info.integration or '—')} |")
        if unknown:
            rows += ["", f"_{t('unassigned_short', n=len(unknown))}_"]
        return rows

    def render_unassigned(self, items: list[Analyzed], dashboards: list[DashboardInfo]) -> None:
        """Eine Seite für alle IDs, die Home Assistant nicht kennt (statt Rohlisten auf jeder Seite)."""
        t = self.t
        p = "technical/unassigned.md"
        users: dict[str, list[tuple[str, str]]] = defaultdict(list)
        for a in items:
            for eid in a.entities:
                if eid not in self.s.entities:
                    users[eid].append((a.path, a.title))
        for d in dashboards:
            for eid in d.entities:
                if eid not in self.s.entities:
                    users[eid].append((f"dashboards/{slugify(d.url_path)}.md", d.title))
        body = [t("unassigned_text"), ""]
        for eid in sorted(users):
            refs = ", ".join(self.link(p, path, title) for path, title in sorted(set(users[eid]), key=lambda x: x[1].lower()))
            body.append(f"- `{eid}` – {t('used_in')}: {refs}")
        if not users:
            body.append(t("none"))
        self.add(p, t("unassigned_title"), "index", body)

    def render_history(self, log: list[dict[str, str]], since: str) -> None:
        """Änderungsverlauf als Seite unter Technik (nur Pfade und Titel, kein Inhalt)."""
        t = self.t
        p = "technical/history.md"
        existing = {pg.path for pg in self.pages}
        body = [t("history_text"), ""]
        day = ""
        for e in log:
            d = e["ts"][:10]
            if d != day:
                day = d
                body += ["", f"## {d}", ""]
            label = t("history_" + e["type"])
            title = self.link(p, e["path"], e["title"]) if e["type"] != "removed" and e["path"] in existing else md_escape(e["title"])
            body.append(f"- {e['ts'][11:]} · **{label}:** {title}")
        if not log:
            body.append(t("history_empty", ts=since))
        self.add(p, t("history_title"), "index", body)

    def render_orphans(self, orphans: list[dict[str, str]], keep_days: int | None) -> None:
        """Liste der verwaisten Seiten (Technik); „keep_days“ gesetzt = automatisches Löschen ist an."""
        t = self.t
        body = [t("orph_text"), ""]
        body += [t("orph_auto", days=keep_days) if keep_days else t("orph_manual", days=30), ""]
        for o in orphans:
            line = f"- **{md_escape(o['title'])}** (`{o['path']}`) · {t('orph_since', date=o['since'])}"
            if keep_days:
                line += f" · {t('orph_delete_on', date=o['delete_on'])}"
            body.append(line)
        if not orphans:
            body.append(t("orph_empty"))
        self.add("technical/orphans.md", t("orph_title"), "index", body)

    @staticmethod
    def bullet_lines(lines: list[tuple[int, str]]) -> list[str]:
        return [f"{'  ' * depth}- {text}" for depth, text in lines]

    # -------------------------------------------------------------- Analyse
    def item_path(self, item: ScriptLike) -> str:
        folder = "automations" if item.kind == "automation" else "scripts"
        key = item.key or ("noid-" + slugify(item.alias or self.t("unnamed")))
        return f"{folder}/{slugify(key)}.md"

    def analyze(self, item: ScriptLike) -> Analyzed:
        errors: list[str] = []
        try:
            return self._analyze(item, errors)
        except Exception as err:  # noqa: BLE001  (eine kaputte Automation darf nie alles stoppen)
            _LOGGER.warning("Analyse von %s fehlgeschlagen: %s", item.entity_id or item.key, type(err).__name__)
            title = item.alias or item.entity_id or item.key or self.t("unnamed")
            return Analyzed(item, self.item_path(item), str(title), set(), [], "", [f"analyse: {err}"])

    def _analyze(self, item: ScriptLike, errors: list[str]) -> Analyzed:
        cfg = item.config
        quirks = scan_quirks(cfg, self.t, self.s.name, is_script=item.kind == "script", state=item.state)
        if "use_blueprint" in cfg:
            path = (cfg.get("use_blueprint") or {}).get("path", "?")
            quirks.insert(1, self.t("quirk_blueprint", path=path))
        title = item.alias or (self.s.name(item.entity_id) if item.entity_id else None) or item.key or self.t("unnamed")
        return Analyzed(
            item=item,
            path=self.item_path(item),
            title=str(title),
            entities=self.all_entities(cfg),
            quirks=quirks,
            summary=self._guard(errors, "summary", self.ex.summary, cfg) or "",
            errors=errors,
            affected=self._guard(errors, "affected", self.affected_items, cfg) or [],
        ).with_details(self, errors)

    def all_entities(self, cfg: Any) -> set[str]:
        """Entitäten inkl. der über Registry-IDs referenzierten (Geräte-Aktionen)."""
        entities = collect_entities(cfg)
        regs, _ = collect_refs(cfg)
        entities.update(eid for r in regs if (eid := self.s.entity_for_registry_id(r)))
        return entities

    def affected_items(self, cfg: dict[str, Any]) -> list[tuple[str, str | None, str]]:
        """Was die Aktionen ansteuern (nicht: was sie nur abfragen): (Name, Bereich, Domain)."""
        ents: set[str] = set()
        devs: set[str] = set()
        for step in _iter_dicts(get_actions(cfg)):
            service = step.get("action", step.get("service"))
            is_device = "device_id" in step and "domain" in step and "type" in step
            if not is_device and not (isinstance(service, str) and "." in service):
                continue
            if isinstance(service, str) and service.startswith("script.") and service.split(".", 1)[1] not in ("turn_on", "turn_off", "toggle", "reload"):
                ents.add(service)
            sources = [step, step.get("target") if isinstance(step.get("target"), dict) else {}, step.get("data") if isinstance(step.get("data"), dict) else {}]
            found_entity = False
            for src in sources:
                for raw in as_list(src.get("entity_id")):
                    if not isinstance(raw, str) or "{" in raw:
                        continue
                    eid = self.s.entity_for_registry_id(raw) if len(raw) == 32 and "." not in raw else raw
                    if eid and "." in eid:
                        ents.add(eid)
                        found_entity = True
            if is_device and not found_entity:
                devs.add(str(step["device_id"]))
        items: list[tuple[str, str | None, str]] = []
        covered: set[str] = set()
        for eid in sorted(ents):
            info = self.s.info(eid)
            if info.device_id:
                covered.add(info.device_id)
            area = info.area or (self.s.devices[info.device_id].area if info.device_id in self.s.devices else None)
            items.append((info.name, area, info.domain))
        for dev_id in sorted(devs - covered):
            dev = self.s.devices.get(dev_id)
            items.append((dev.name if dev else self.t("unknown_device"), dev.area if dev else None, "device"))
        return items

    def derive_purpose(self, item: ScriptLike, affected: list[tuple[str, str | None, str]]) -> list[str]:
        """Deterministischer Zweck-Satz aus Aktionen, Auslösern, Bereichen und Labels."""
        t, cfg = self.t, item.config
        sentences: list[str] = []
        services = service_domains(get_actions(cfg))
        by_domain: dict[str, list[str]] = defaultdict(list)
        for name, _, domain in affected:
            by_domain[domain].append(name)
        control = []
        for domain, names in by_domain.items():
            if domain in ("script", "scene", "device", "notify", "automation"):
                continue
            noun = t(f"noun_{domain}")
            control.append(f"**{names[0]}**" if len(names) == 1 else f"{len(names)} {noun if not noun.startswith('noun_') else t('noun_default')}")
        scripts = [f"**{n}**" for n in by_domain.get("script", [])]
        if control:
            sentences.append(t("purpose_controls", what=self.ex.join(control[:3], "and")))
        if {"notify", "persistent_notification"} & services:
            sentences.append(t("purpose_notifies"))
        if "tts" in services:
            sentences.append(t("purpose_speaks"))
        if scripts:
            sentences.append(t("purpose_scripts", what=self.ex.join(scripts[:3], "and")))
        if not sentences:
            steps = len(get_actions(cfg))
            if steps:
                sentences.append(t("purpose_generic", n=steps))
        sentences = [". ".join(sentences)] if sentences else []
        platforms = {str(tr.get("trigger", tr.get("platform"))) for tr in get_triggers(cfg) if isinstance(tr, dict)}
        trig_text = self.ex.join([re.sub(r" \[(?:Kennung|id): [^\]]+\]", "", self.ex.trigger(x)) for x in get_triggers(cfg)[:2]], "or")
        if item.kind == "script" or not platforms:
            sentences.append(t("purpose_when_manual"))
        elif platforms <= {"sun", "time", "time_pattern", "calendar"}:
            sentences.append(t("purpose_when_time", when=trig_text))
        elif platforms <= {"homeassistant"}:
            sentences.append(t("purpose_when_start"))
        elif platforms & {"event", "webhook", "tag", "mqtt", "conversation"} and not platforms & {"state", "numeric_state", "device", "zone"}:
            sentences.append(t("purpose_when_event", when=trig_text))
        else:
            sentences.append(t("purpose_when_state", when=trig_text))
        rooms = sorted({area for _, area, _ in affected if area})
        if rooms:
            sentences.append(t("purpose_where", where=", ".join(rooms[:4]) + (" …" if len(rooms) > 4 else "")))
        if item.labels:
            sentences.append(t("purpose_project", labels=", ".join(item.labels)))
        return [s if s.endswith((".", "…")) else s + "." for s in sentences if s]

    def narrator(self, kind: str) -> Narrator:
        return Narrator(self.ex, kind)

    def find_patterns(self, a: "Analyzed") -> list[str]:
        domains = {d for _, _, d in a.affected}
        return detect_patterns(a.item.config, a.item.kind, a.item.alias or "", a.item.labels, self.s.name, domains)

    def terms_for(self, a: "Analyzed") -> list[str]:
        """Glossar-Begriffe, die auf dieser Seite vorkommen."""
        cfg = a.item.config
        terms = ["mode"] if a.item.kind == "automation" else []
        if a.helpers:
            terms.append("helper")
        if any(isinstance(tr, dict) and tr.get("id") for tr in get_triggers(cfg)):
            terms.append("trigger_id")
        if any("{{" in str(v) or "{%" in str(v) for d in _iter_dicts(cfg) for v in d.values() if isinstance(v, str)):
            terms.append("template")
        if "scene" in service_domains(get_actions(cfg)) or any("scene" in d for d in _iter_dicts(get_actions(cfg))):
            terms.append("scene")
        if a.item.labels:
            terms.append("label")
        if any(e.startswith("script.") for e in a.entities) or a.item.kind == "script":
            terms.append("script")
        if "use_blueprint" in cfg:
            terms.append("blueprint")
        return terms

    @staticmethod
    def _guard(errors: list[str], part: str, fn: Any, *args: Any) -> Any:
        try:
            return fn(*args)
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("%s fehlgeschlagen: %s", part, type(err).__name__)
            errors.append(f"{part}: {err}")
            return None

    # ---------------------------------------------------------------- Render
    def render(self) -> list[Page]:
        self.pages = []
        autos = [self.analyze(a) for a in self.s.automations]
        scripts = [self.analyze(s) for s in self.s.scripts]
        dashboards = [self.dash.analyze(d.url_path, d.title, d.config) for d in self.s.dashboards]
        entity_labels = {eid: info.labels for eid, info in self.s.entities.items()}
        by_key = {(a.item.kind, a.item.key): a for a in autos + scripts}
        seen_paths: set[str] = set()
        for a in autos + scripts:  # gleichnamige YAML-Automationen ohne id dürfen sich nicht überschreiben
            base_path, n = a.path, 2
            while a.path in seen_paths:
                a.path = base_path[:-3] + f"-{n}.md"
                n += 1
            seen_paths.add(a.path)

        # Dashboard ↔ Automation/Skript
        dash_matches: dict[str, list[Match]] = {}
        item_dashboards: dict[tuple[str, str], list[DashboardInfo]] = defaultdict(list)
        candidates = [(a.item.kind, a.item.key, a.entities, a.item.labels) for a in autos + scripts]
        for d in dashboards:
            labels = dashboard_labels(d, entity_labels, self.s.labels)
            matches = match_items(d, candidates, labels)
            dash_matches[d.url_path] = matches
            for m in matches:
                item_dashboards[(m.kind, m.key)].append(d)

        # Wer ruft welches Skript auf? Welche Entität steht auf welchem Dashboard?
        self._by_entity = {a.item.entity_id: a for a in autos + scripts if a.item.entity_id}
        self._dash_of_entity = defaultdict(list)
        for d in dashboards:
            for eid in d.entities:
                self._dash_of_entity[eid].append(d)
        callers: dict[str, list[Analyzed]] = defaultdict(list)
        for a in autos + scripts:
            for eid in a.entities:
                if eid.startswith(("script.", "automation.")):
                    callers[eid].append(a)
        self._dash_labels = {d.url_path: dashboard_labels(d, entity_labels, self.s.labels) for d in dashboards}

        for a in autos + scripts:
            self._safe_page(a.path, a.title, lambda a=a: self.render_item(a, item_dashboards.get((a.item.kind, a.item.key), []), callers), a.item.config)
        for d in dashboards:
            self._safe_page(f"dashboards/{slugify(d.url_path)}.md", d.title, lambda d=d: self.render_dashboard(d, dash_matches[d.url_path], by_key))
        for step in (
            lambda: self.render_list("automations", autos),
            lambda: self.render_list("scripts", scripts),
            lambda: self.render_dashboard_index(dashboards),
            lambda: self.render_areas(autos + scripts),
            lambda: self.render_integrations(autos + scripts),
            lambda: self.render_projects(autos + scripts, dashboards, dash_matches, by_key),
            lambda: self.render_glossary(),
            lambda: self.render_unassigned(autos + scripts, dashboards),
            lambda: self.render_custom(),
            lambda: self.render_overview(autos + scripts, dashboards, dash_matches),
            lambda: self.render_home(autos, scripts, dashboards),
        ):
            self._safe_page("", "", step)
        return self.pages

    def _safe_page(self, path: str, title: str, fn: Any, config: Any = None) -> None:
        """Ein Fehler beim Rendern einer Seite erzeugt eine Hinweis-Seite statt den Lauf abzubrechen."""
        before = len(self.pages)
        try:
            fn()
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("Seite %s konnte nicht erzeugt werden: %s", path or "(Übersicht)", type(err).__name__)
            del self.pages[before:]
            if not path:
                return
            body = ["> [!WARNING]", "> " + self.t("render_error", part="page", error=md_escape(f"{type(err).__name__}: {err}").replace("`", "'")[:200]), ""]
            if config is not None:
                body += ["```yaml", dump_yaml(config).rstrip(), "```"]
            self.add(path, title or path, "automation" if path.startswith("automations/") else "script" if path.startswith("scripts/") else "dashboard", body)

    def render_item(self, a: Analyzed, dashboards: list[DashboardInfo], callers: dict[str, list[Analyzed]]) -> None:
        t, item, cfg, p = self.t, a.item, a.item.config, a.path
        body: list[str] = []
        meta = []
        if item.state:
            meta.append(t("state_line", state=self.t.state(item.state)))
        if item.last_triggered:
            meta.append(t("last_triggered", ts=item.last_triggered))
        if meta:
            body += [" · ".join(meta), ""]
        if item.labels:
            links = [self.link(p, f"projects/{slugify(lbl)}.md", lbl) for lbl in item.labels]
            body += [f"**{t('labels')}:** " + ", ".join(links), ""]

        if a.errors:
            body += ["> [!WARNING]", "> " + t("render_error", part=", ".join(e.split(":")[0] for e in a.errors), error=md_escape(a.errors[0]).replace("`", "'")[:200]), ""]
        flow_block, ai_top = self._guard(a.errors, "steps", self.step_section, a) or ([], False)
        desc = (cfg.get("description") or "").strip()
        steps = self._guard(a.errors, "actions", lambda: self.ex.actions(get_actions(cfg))) or []
        # Automatisch erzeugte Abschnitte; mit gültigem KI-Ablauf wandern sie eingeklappt nach unten.
        auto: list[tuple[str, list[str]]] = []
        purpose: list[str] = []
        if not ai_top and desc:
            purpose += [desc, ""]
        if a.patterns:
            key = a.patterns[0]
            purpose += [f"**{t('pattern_word').capitalize()}: {t(f'pat_{key}_title')}.** {t(f'pat_{key}_text')}", ""]
        if a.purpose:
            purpose += [" ".join(a.purpose), ""]
            if not desc:
                purpose += [t("purpose_derived"), ""]
        elif not desc and not a.patterns:
            purpose += [t("no_description"), ""]
        if purpose:
            auto.append((t("purpose"), purpose))
        if a.summary:
            auto.append((t("in_short"), [a.summary, ""]))
        if a.narrative:
            auto.append((t("narrative"), [x for para in a.narrative for x in (para, "")]))
        what = [*(self.bullet_lines(steps) or [t("none")]), ""]
        by_area: dict[str, list[str]] = defaultdict(list)
        for name, area, _ in a.affected:
            by_area[area or t("no_area")].append(name)
        affects = [f"- **{area}:** {', '.join(sorted(set(by_area[area]), key=natural))}"
                   for area in sorted(by_area, key=lambda x: (x == t("no_area"), x))] or [t("affects_none")]
        affects.append("")

        if ai_top:
            body += flow_block
            if desc:
                body += [f"## {t('purpose')}", "", desc, ""]
            body += self.ai_section(a, p)
        else:
            for title, part in auto:
                body += [f"## {title}", "", *part]
                if title == t("purpose"):
                    body += self.ai_section(a, p)
            body += flow_block


        if item.kind == "automation":
            trig = get_triggers(cfg)
            body += [f"## {t('when_section')}", ""]
            body += [f"- {self._each(a.errors, 'trigger', self.ex.trigger, x)}" for x in trig] or [t("none")]
            body.append("")
            conds = get_conditions(cfg)
            if conds:
                body += [f"_{t('only_if')}_", ""]
                body += [f"- {self._each(a.errors, 'condition', self.ex.condition, x)}" for x in conds]
                body.append("")
        elif cfg.get("fields"):
            body += [f"## {t('fields')}", ""]
            for name, spec in (cfg.get("fields") or {}).items():
                spec = spec or {}
                label = spec.get("name") or name
                extra = f" – {spec['description']}" if spec.get("description") else ""
                body.append(f"- {md_escape(label)}{extra} (`{name}`)")
            body.append("")

        if not ai_top:
            body += [f"## {t('what_section')}", "", *what]
            body += [f"## {t('affects')}", "", *affects]

        body += self.trouble_section(a)
        body += self.connections(a, dashboards, callers)

        body += [f"## {t('quirks')}", ""]
        body += [f"- {q}" for q in a.quirks]
        body.append("")
        if a.terms:
            links = [self.link(p, f"glossary.md#{slugify(t(f'gl_{k}_title'))}", t(f"gl_{k}_title")) for k in a.terms]
            body += [f"_{t('terms_on_page')}: " + " · ".join(links) + "_", ""]

        if ai_top:
            body += [f"## {t('auto_text')}", "", f"_{t('auto_text_intro')}_", ""]
            for title, part in [*auto, (t("what_section"), what), (t("affects"), affects)]:
                body += [f"### {title}", "", *part]

        body += [f"## {t('technical')}", ""]
        ids = []
        if item.entity_id:
            ids.append(f"`{item.entity_id}`")
        if item.key:
            ids.append(f"id `{item.key}`")
        if ids:
            body += [f"{t('tech_ids')}: " + ", ".join(ids), ""]
        body += self.entity_table(a.entities)
        body += ["", "<details><summary>YAML</summary>", "", "```yaml", dump_yaml(cfg).rstrip(), "```", "", "</details>"]
        areas = sorted({self.s.info(e).area for e in a.entities if self.s.info(e).area} | ({item.area} if item.area else set()))
        ha_link = None
        if item.kind == "automation":
            ha_link = f"/config/automation/edit/{item.key}" if item.config.get("id") else "/config/automation/dashboard"
        elif item.kind == "script":
            ha_link = f"/config/script/edit/{item.key}"
        flow = {
            "when": [self._each([], "trigger", self.ex.trigger, x) for x in get_triggers(cfg)][:6] if item.kind == "automation" else [],
            "only_if": [self._each([], "condition", self.ex.condition, x) for x in get_conditions(cfg)][:6] if item.kind == "automation" else [],
            "then": [text for depth, text in steps if depth == 0][:8],
        }
        meta = {
            "state": item.state or "", "state_text": self.t.state(item.state) if item.state else "",
            "last_triggered": item.last_triggered or "", "labels": list(item.labels),
            "warnings": len(a.quirks), "flow": flow, "ai_flow": ai_top,
        }
        self.add(p, a.title, item.kind, body, link=ha_link, meta=meta, labels=item.labels, areas=areas,
                 dashboards=[d.title for d in dashboards])

    def trouble_section(self, a: Analyzed) -> list[str]:
        """„Wenn es nicht klappt“: Prüfschritte nur aus dem, was die Automation selbst sagt (nichts Geratenes)."""
        t, item, cfg = self.t, a.item, a.item.config
        body = [f"## {t('trouble_title')}", "", t("trouble_intro"), ""]
        n = 1
        if item.kind == "automation":
            state = t("trouble_state_on") if item.state == "on" else (t("trouble_state_off") if item.state == "off" else t("trouble_state_unknown"))
            body.append(f"{n}. {t('trouble_enabled')} {state}")
            n += 1
            last = t("trouble_last", ts=item.last_triggered) if item.last_triggered else t("trouble_never")
            body.append(f"{n}. {t('trouble_ran')} {last}")
            n += 1
            trig = [f"{self._each([], 'trigger', self.ex.trigger, x)}" for x in get_triggers(cfg)][:6]
            if trig:
                body.append(f"{n}. {t('trouble_trigger')}")
                body += [f"   - {x}" for x in trig]
                n += 1
            conds = [f"{self._each([], 'condition', self.ex.condition, x)}" for x in get_conditions(cfg)][:6]
            if conds:
                body.append(f"{n}. {t('trouble_cond')}")
                body += [f"   - {x}" for x in conds]
                n += 1
        else:
            body.append(f"{n}. {t('trouble_script_start')}")
            n += 1
        names = sorted({name for name, _area, _dom in a.affected}, key=natural)[:8]
        if names:
            body.append(f"{n}. {t('trouble_devices', names=', '.join(md_escape(x) for x in names))}")
            n += 1
        if item.config.get("id") or item.kind == "script":
            kind_url = "automation" if item.kind == "automation" else "script"
            body.append(f"{n}. [{t('trouble_trace')}](/config/{kind_url}/trace/{item.key})")
        body.append("")
        return body

    def step_section(self, a: Analyzed) -> tuple[list[str], bool]:
        """„Worum geht es?“ und „Was dabei passiert“: Absicht und Gruppen von Claude/Gemini, einmal gekennzeichnet.

        Liefert (Abschnitt, oben). „oben“ ist wahr, wenn Absicht und Gruppen vorliegen und nichts „bitte prüfen“ ist:
        Dann ersetzt der Ablauf oben den automatischen Text, der eingeklappt nach unten wandert. Sonst bleibt der
        automatische Text oben und der Ablauf steht darunter.
        """
        from .step_notes import STALE, StepInfo, fingerprint, resolve, step_key, step_signature  # noqa: PLC0415

        steps = [s for s in get_actions(a.item.config) if isinstance(s, dict)]
        infos = []
        for n, step in enumerate(steps, 1):
            lines = self.ex.actions([step])
            infos.append(StepInfo(n, step_key(step), fingerprint(step), step_signature(step), lines[0][1] if lines else ""))
        self.step_infos[a.path] = infos
        flow = self._step_notes.get(a.path)
        if not infos or not flow or not (flow.get("intent") or flow.get("groups")):
            return [], False
        t = self.t
        views, loose = resolve(infos, flow)
        body: list[str] = []
        changed = any(v.status == STALE for v in views) or len(views) < len(flow.get("groups", []))
        if flow.get("intent"):
            warn = f" _{t('step_stale')}_" if changed and not views else ""
            body += [f"## {t('flow_intent')}", "", flow["intent"] + warn, ""]
        if views:
            body += [f"## {t('flow_groups')}", ""]
            for n, view in enumerate(views, 1):
                warn = f" _{t('step_stale')}_" if view.status == STALE else ""
                body.append(f"{n}. **{view.group['title']}**: {view.group['text']}{warn}")
            body.append("")
        by = t("step_by", model=flow.get("model", ""), ts=flow.get("ts", ""))
        more = f" · _{t('step_open', n=len(loose))}_" if loose and views else ""
        body += [f"_{by}_{more}", ""]
        return body, bool(flow.get("intent") and views and not changed)

    def ai_section(self, a: Analyzed, path: str) -> list[str]:
        """Optionaler, klar gekennzeichneter KI-Abschnitt. Ohne KI-Cache bleibt er leer."""
        if self._ai_lookup is None:
            return []
        from .ai import AiInput  # noqa: PLC0415

        cfg = a.item.config
        local = "\n".join([*a.purpose, a.summary, *a.narrative])
        item = AiInput(path=path, title=a.title, kind=a.item.kind, description=(cfg.get("description") or "").strip(),
                       local_text=local, yaml=dump_yaml(cfg))
        self.ai_inputs.append(item)
        found = self._ai_lookup(item)
        if not found:
            return []
        return self._ai_lines(found)

    def _ai_lines(self, found: tuple[str, str, str]) -> list[str]:
        text, model, stamp = found
        clean = "\n".join(line.lstrip("#").strip() if line.lstrip().startswith("#") else line for line in str(text).splitlines())
        clean = clean.replace("```", "")
        return [f"## {self.t('ai_heading')}", "", "> [!NOTE]", f"> {self.t('ai_label', model=model, ts=stamp)}", "", clean.strip(), ""]

    def ai_block(self, path: str, title: str, kind: str, facts: str) -> list[str]:
        """KI-Abschnitt für Seiten ohne Automation (z. B. „Das große Ganze“); die Fakten bilden den Hash."""
        if self._ai_lookup is None:
            return []
        from .ai import AiInput  # noqa: PLC0415

        item = AiInput(path=path, title=title, kind=kind, description="", local_text="", yaml=facts)
        self.ai_inputs.append(item)
        found = self._ai_lookup(item)
        return self._ai_lines(found) if found else []

    def names(self, entity_ids: Any, limit: int = 8) -> str:
        names = sorted({self.s.name(e) for e in entity_ids}, key=natural)
        text = ", ".join(names[:limit])
        return text + (f" {self.t('hc_more', n=len(names) - limit)}" if len(names) > limit else "")

    def connections(self, a: Analyzed, dashboards: list[DashboardInfo], callers: dict[str, list[Analyzed]]) -> list[str]:
        """„Wie hängt es zusammen?“: was gelesen, gesteuert, eingestellt, aufgerufen wird."""
        t, p = self.t, a.path
        lines: list[str] = []
        watches = {e for e in a.watches if e.split(".", 1)[0] not in HELPER_DOMAINS and not e.startswith("script.")}
        if watches:
            lines.append(f"- **{t('hc_watches')}:** {self.names(watches)}")
        if a.helpers:
            parts = []
            for eid in sorted(a.helpers, key=lambda e: natural(self.s.name(e))):
                dashes = self._dash_of_entity.get(eid, [])
                where = t("hc_settings_where", dash=", ".join(self.link(p, f"dashboards/{slugify(d.url_path)}.md", d.title) for d in dashes)) if dashes else t("hc_settings_nodash")
                parts.append(f"{self.s.name(eid)} ({where})")
            lines.append(f"- **{t('hc_settings')}:** " + "; ".join(parts[:6]) + (f" {t('hc_more', n=len(parts) - 6)}" if len(parts) > 6 else ""))
        called = [self._by_entity[e] for e in sorted(a.entities) if e.startswith("script.") and e in self._by_entity]
        if called:
            lines.append(f"- **{t('hc_calls')}:** " + ", ".join(self.link(p, c.path, c.title) for c in called))
        own = a.item.entity_id or ""
        who = [c for c in callers.get(own, []) if c is not a]
        if who:
            lines.append(f"- **{t('hc_called_by')}:** " + ", ".join(self.link(p, c.path, c.title) for c in who))
        if dashboards:
            lines.append(f"- **{t('hc_dashboards')}:** " + ", ".join(self.link(p, f"dashboards/{slugify(d.url_path)}.md", d.title) for d in dashboards))
        if not lines:
            return []
        return [f"## {t('how_connected')}", "", *lines, ""]

    def _each(self, errors: list[str], part: str, fn: Any, value: Any) -> str:
        result = self._guard(errors, part, fn, value)
        return result if result is not None else f"`{short_template(value)}`"

    def render_dashboard(self, d: DashboardInfo, matches: list[Match], by_key: dict[tuple[str, str], Analyzed]) -> None:
        t = self.t
        p = f"dashboards/{slugify(d.url_path)}.md"
        body = []
        matched = [by_key[(m.kind, m.key)] for m in matches if (m.kind, m.key) in by_key]
        body += self.story(p, d.title, set(d.entities), matched, [d])
        body += [f"## {t('views')}", ""]
        for view in d.views:
            body.append(f"### {view.title}")
            if view.visibility:
                body.append(f"_{t('card_visible_if')}: {'; '.join(view.visibility)}_")
            body.append("")
            for card in view.cards:
                indent = "  " * card.depth
                title = f" „{card.title}“" if card.title else ""
                line = f"{indent}- `{card.type}`{title}"
                if card.entities and card.type not in ("vertical-stack", "horizontal-stack", "grid"):
                    names = ", ".join(self.s.name(e) for e in card.entities[:8])
                    more = " …" if len(card.entities) > 8 else ""
                    line += f" – {t('card_entities')}: {names}{more}"
                body.append(line)
                for action in card.actions:
                    body.append(f"{indent}  - {action}")
                if card.visibility:
                    body.append(f"{indent}  - {t('card_visible_if')}: {'; '.join(card.visibility)}")
            body.append("")
        auto_m = [m for m in matches if m.kind == "automation"]
        script_m = [m for m in matches if m.kind == "script"]
        for heading, group in ((t("related_automations"), auto_m), (t("related_scripts"), script_m)):
            body += [f"## {heading}", ""]
            if not group:
                body.append(t("none"))
            for m in group:
                a = by_key.get((m.kind, m.key))
                if not a:
                    continue
                reasons = [t("match_reason_label", label=lbl) for lbl in m.labels]
                if m.shared:
                    names = ", ".join(self.s.name(e) for e in m.shared[:5]) + (" …" if len(m.shared) > 5 else "")
                    reasons.append(t("match_reason_entities", entities=names))
                body.append(f"- {self.link(p, a.path, a.title)} – {'; '.join(reasons)}")
            body.append("")
        body += [f"## {t('technical')}", "", t("dashboard_url", url=d.url_path), ""]
        body += self.entity_table(d.entities)
        self.add(p, d.title, "dashboard", body, link="/" + d.url_path.strip("/") if d.url_path else None)

    SENSOR_DOMAINS = ("sensor", "binary_sensor", "weather", "person")
    ACTUATOR_DOMAINS = ("light", "switch", "cover", "climate", "fan", "lock", "media_player", "vacuum", "siren", "valve", "water_heater", "humidifier", "button")

    def story(self, p: str, name: str, entity_ids: set[str], items: list[Analyzed], dashboards: list[DashboardInfo]) -> list[str]:
        """„So funktioniert das System“: erzählende Übersicht für ein Projekt oder Dashboard."""
        t = self.t
        helpers = {e for e in entity_ids if e.split(".", 1)[0] in HELPER_DOMAINS}
        sensors = {e for e in entity_ids if e.split(".", 1)[0] in self.SENSOR_DOMAINS and e.split(".", 1)[0] != "person"}
        devices = {e for e in entity_ids if e.split(".", 1)[0] in self.ACTUATOR_DOMAINS}
        autos = sorted((a for a in items if a.item.kind == "automation"), key=lambda a: natural(a.title))
        scripts = sorted((a for a in items if a.item.kind == "script"), key=lambda a: natural(a.title))
        parts = []
        for key, n in (("auto", len(autos)), ("script", len(scripts)), ("helper", len(helpers)), ("sensor", len(sensors)), ("device", len(devices))):
            if n:
                parts.append(t(f"sys_part_{key}", n=n))
        out = [f"## {t('system_title')}", ""]
        if parts:
            out += [t("sys_intro", name=name, parts=self.ex.join(parts, "and")), ""]
        controls = []
        for d in dashboards:
            views = ", ".join(v.title for v in d.views)
            out += [t("sys_operate", dash=self.link(p, f"dashboards/{slugify(d.url_path)}.md", d.title), views=t("sys_views", views=views) if views else ""), ""]
            for view in d.views:
                for card in view.cards:
                    if card.actions:
                        controls.append((card, d))
        if controls:
            texts = [f"„{c.title or c.type}“ ({'; '.join(c.actions)})" for c, _ in controls[:6]]
            out += [t("sys_controls", items="; ".join(texts)), ""]
        if sensors:
            out += [t("sys_measured", items=self.names(sensors)), ""]
        if helpers:
            out += [t("sys_settings", items=self.names(helpers)), ""]
        if devices:
            out += [t("sys_devices", items=self.names(devices)), ""]
        if autos:
            out += [t("sys_reacts"), ""]
            groups: dict[str, list[Analyzed]] = {}
            for a in autos:
                groups.setdefault(re.sub(r"\d+", "#", a.title), []).append(a)
            for group in groups.values():
                first = group[0]
                label = f" ({t(f'pat_{first.patterns[0]}_title')})" if first.patterns else ""
                what = first.summary or " ".join(first.purpose[:1])
                if len(group) > 1:
                    links = ", ".join(self.link(p, a.path, a.title) for a in group)
                    out.append(f"- **{t('sys_group', n=len(group))}**{label}: {links} – {what}")
                else:
                    out.append(f"- {self.link(p, first.path, first.title)}{label} – {what}")
            out.append("")
        elif items == []:
            out += [t("sys_none"), ""]
        if scripts:
            out += [t("sys_scripts"), ""]
            out += [f"- {self.link(p, a.path, a.title)} – {a.summary or ' '.join(a.purpose[:1])}" for a in scripts] + [""]
        flows = []
        for card, _ in controls:
            for sid in card.script_ids:
                target = self._by_entity.get(sid)
                if target:
                    flows.append(t("sys_flow_button", control=card.title or card.type, script=self.link(p, target.path, target.title), what=target.summary or " ".join(target.purpose[:1])))
        if flows:
            out += [t("sys_flow"), ""] + [f"- {f}" for f in flows] + [""]
        return out

    def render_glossary(self) -> None:
        t = self.t
        keys = ["entity", "device", "area", "integration", "helper", "automation", "script", "scene", "trigger", "trigger_id", "condition", "action", "mode", "template", "label", "dashboard", "blueprint"]
        body = [t("glossary_intro"), ""]
        for key in keys:
            body += [f"## {t(f'gl_{key}_title')}", "", t(f"gl_{key}_text"), ""]
        inline = ["entity", "helper", "integration", "automation", "script", "scene", "trigger", "trigger_id", "condition", "template", "label", "dashboard", "blueprint"]
        terms = []
        for key in inline:
            title = t(f"gl_{key}_title")
            words = [w.strip() for w in re.split(r"[()]", title) if w.strip()]
            terms.append({"key": key, "words": words, "text": t(f"gl_{key}_text").replace("`", "")})
        self.add("glossary.md", t("glossary_title"), "glossary", body, meta={"terms": terms})

    def render_list(self, folder: str, items: list[Analyzed]) -> None:
        p = f"{folder}/index.md"
        body = []
        for a in sorted(items, key=lambda x: x.title.lower()):
            line = f"- {self.link(p, a.path, a.title)}"
            if a.summary:
                line += f" – {a.summary}"
            body.append(line)
        self.add(p, self.t(folder), "index", body or [self.t("none")])

    def render_dashboard_index(self, dashboards: list[DashboardInfo]) -> None:
        p = "dashboards/index.md"
        body = [f"- {self.link(p, f'dashboards/{slugify(d.url_path)}.md', d.title)} (`/{d.url_path}`)" for d in dashboards]
        self.add(p, self.t("dashboards"), "index", body or [self.t("none")])

    def render_areas(self, items: list[Analyzed]) -> None:
        t = self.t
        area_entities: dict[str, set[str]] = defaultdict(set)
        for eid, info in self.s.entities.items():
            if info.area:
                area_entities[info.area].add(eid)
        names = sorted(set(self.s.areas) | set(area_entities))
        index = []
        for area in names:
            p = f"areas/{slugify(area)}.md"
            index.append(f"- {self.link('areas/index.md', p, area)}")
            ents = area_entities.get(area, set())
            devices = sorted(d.name for d in self.s.devices.values() if d.area == area)
            related = [a for a in items if a.entities & ents or a.item.area == area]
            body = [t("area_page_intro", name=area), "", f"## {t('devices')}", ""]
            body += [f"- {md_escape(n)}" for n in devices] or [t("none")]
            for heading, kind in ((t("related_automations"), "automation"), (t("related_scripts"), "script")):
                group = [a for a in related if a.item.kind == kind]
                body += ["", f"## {heading}", ""]
                body += [f"- {self.link(p, a.path, a.title)}" for a in sorted(group, key=lambda x: x.title.lower())] or [t("none")]
            body += ["", f"## {t('entities')}", ""] + self.entity_table(ents)
            self.add(p, area, "area", body, link="/config/areas/dashboard")
        self.add("areas/index.md", t("areas"), "index", index or [t("none")])

    def render_integrations(self, items: list[Analyzed]) -> None:
        t = self.t
        domain_entities: dict[str, set[str]] = defaultdict(set)
        for eid, info in self.s.entities.items():
            if info.integration:
                domain_entities[info.integration].add(eid)
        domains = sorted(set(self.s.integrations) | set(domain_entities))
        index = []
        for domain in domains:
            integ = self.s.integrations.get(domain)
            title = integ.title if integ else domain
            p = f"integrations/{slugify(domain)}.md"
            ents = domain_entities.get(domain, set())
            index.append(f"- {self.link('integrations/index.md', p, title)} – {len(ents)} {t('entities')}")
            devices = sorted(f"{d.name}" + (f" ({d.manufacturer} {d.model or ''})".rstrip() if d.manufacturer else "")
                             for d in self.s.devices.values() if domain in d.integrations)
            body = [t("integration_page_intro", name=title), ""]
            if integ and integ.entry_titles:
                body += [f"## {t('entries')}", ""] + [f"- {md_escape(e)}" for e in integ.entry_titles] + [""]
            body += [f"## {t('devices')}", ""] + ([f"- {md_escape(d)}" for d in devices] or [t("none")])
            related = sorted((a for a in items if a.entities & ents), key=lambda x: x.title.lower())
            body += ["", f"## {t('related_automations')}", ""]
            body += [f"- {self.link(p, a.path, a.title)}" for a in related] or [t("none")]
            body += ["", f"## {t('entities')}", ""] + self.entity_table(ents)
            self.add(p, title, "integration", body, link=f"/config/integrations/integration/{domain}")
        self.add("integrations/index.md", t("integrations"), "index", index or [t("none")])

    def render_projects(self, items: list[Analyzed], dashboards: list[DashboardInfo], dash_matches: dict[str, list[Match]], by_key: dict[tuple[str, str], Analyzed]) -> None:
        t = self.t
        index = []
        for label in sorted(self.s.labels):
            p = f"projects/{slugify(label)}.md"
            ents = {eid for eid, info in self.s.entities.items() if label in info.labels}
            tagged = [a for a in items if label in a.item.labels]
            related = [a for a in items if a not in tagged and a.entities & ents]
            index.append(f"- {self.link('projects/index.md', p, label)} – {len(tagged)} / {len(ents)}")
            body = [t("project_page_intro", name=label), ""]
            project_dashboards = [d for d in dashboards if label in self._dash_labels.get(d.url_path, [])]
            story_entities = set(ents)
            for d in project_dashboards:
                story_entities |= set(d.entities) & {e for e in d.entities if e.split(".", 1)[0] in HELPER_DOMAINS}
            for a in tagged + related:
                story_entities |= {e for e in a.entities if e.split(".", 1)[0] in HELPER_DOMAINS}
            body += self.story(p, label, story_entities, tagged + related, project_dashboards)
            for heading, group in ((t("automations") + " / " + t("scripts"), tagged), (t("related_automations"), related)):
                body += [f"## {heading}", ""]
                body += [f"- {self.link(p, a.path, a.title)}" + (f" – {a.summary}" if a.summary else "")
                         for a in sorted(group, key=lambda x: x.title.lower())] or [t("none")]
                body.append("")
            body += [f"## {t('technical')}", ""] + self.entity_table(ents)
            self.add(p, label, "project", body)
        self.add("projects/index.md", t("projects"), "index", index or [t("none")])

    def render_custom(self) -> None:
        """Eigene Seiten (vom Nutzer oder Claude) und ihre Übersicht. Die Dateien selbst schreibt der Generator nie."""
        t = self.t
        resolver: dict[str, str] = {}
        titles = {p.path: p.title for p in self.pages}
        for page in self.pages:
            resolver.setdefault(page.path.rsplit("/", 1)[-1].removesuffix(".md").lower(), page.path)
            resolver.setdefault(cp_slugify(page.title), page.path)
            resolver.setdefault(page.title.lower(), page.path)
        for entity_id, a in self._by_entity.items():
            resolver[entity_id.lower()] = a.path
            if a.item.key:
                resolver.setdefault(str(a.item.key).lower(), a.path)
        for cp in self.custom_pages:
            resolver[cp.title.lower()] = cp.path
            resolver[cp_slugify(cp.title)] = cp.path
            titles[cp.path] = cp.title
        for cp in self.custom_pages:
            head = [self.link(cp.path, "index.md", t("back_home")), "", f"# {cp.title}", ""]
            bits = [t("cp_by_claude" if cp.by == "claude" else "cp_by_user")]
            if cp.category:
                bits.append(cp.category)
            if cp.created:
                bits.append(t("cp_created", ts=cp.created))
            if cp.updated and cp.updated != cp.created:
                bits.append(t("cp_updated", ts=cp.updated))
            head += [f"_{' · '.join(bits)}_", ""]
            if cp.labels:
                head += [f"**{t('cp_topics')}:** " + ", ".join(self.link(cp.path, f"overview/topics.md#{slugify(lbl)}", lbl) for lbl in cp.labels), ""]
            head.append("")
            body = resolve_links(cp.body, resolver, self.link, cp.path, titles)
            meta = {"title": cp.title, "category": cp.category, "labels": cp.labels, "by": cp.by, "created": cp.created,
                    "updated": cp.updated, "body": cp.body}
            self.pages.append(Page(cp.path, cp.title, "custom", "\n".join(head) + body.rstrip() + "\n", {}, None, meta))
        index = []
        by_cat: dict[str, list[Any]] = defaultdict(list)
        for cp in self.custom_pages:
            by_cat[cp.category or t("cp_uncategorized")].append(cp)
        for cat in sorted(by_cat, key=lambda c: (c == t("cp_uncategorized"), c.lower())):
            index += [f"## {md_escape(cat)}", ""]
            index += [f"- {self.link('custom/index.md', cp.path, cp.title)}" + (f" _({t('cp_by_claude')})_" if cp.by == "claude" else "")
                      for cp in sorted(by_cat[cat], key=lambda c: c.title.lower())] + [""]
        self.add("custom/index.md", t("cp_title"), "index", [t("cp_index_intro"), ""] + (index or [t("cp_none"), ""]))

    def render_overview(self, items: list[Analyzed], dashboards: list[DashboardInfo], dash_matches: dict[str, list[Match]]) -> None:
        t = self.t
        smap = build_system_map(self.s, items, dashboards, self._dash_labels, dash_matches,
                                lambda a: service_domains(get_actions(a.item.config)), t, self.custom_pages)
        self.system_map = smap  # Grundlage für eine spätere grafische Karte (smap.to_graph())
        big, facts = render_big_picture(self, self.s, items, dashboards, smap, t, slugify, md_escape)
        ai = self.ai_block("overview/big-picture.md", t("ov_big_title"), "overview", facts)
        big = [x for line in big for x in (ai if line == "{{AI}}" else [line])]
        self.add("overview/big-picture.md", t("ov_big_title"), "overview", big)
        self.add("overview/topics.md", t("ov_topics_title"), "overview", render_topics(smap, self, t, slugify, md_escape))
        day = build_day(items, t, self.s.name)
        self.add("overview/day.md", t("ov_day_title"), "overview", render_day(day, smap, self, t, md_escape))

    def render_home(self, autos: list[Analyzed], scripts: list[Analyzed], dashboards: list[DashboardInfo]) -> None:
        t = self.t
        p = "index.md"
        body = [t("home_intro"), "", f"## {t('reading_guide')}", "", t("reading_text"), "", f"## {t('overview')}", ""]
        for folder, count in (
            ("automations", len(autos)),
            ("scripts", len(scripts)),
            ("dashboards", len(dashboards)),
            ("areas", len(set(self.s.areas) | {i.area for i in self.s.entities.values() if i.area})),
            ("integrations", len(set(self.s.integrations) | {i.integration for i in self.s.entities.values() if i.integration})),
            ("projects", len(self.s.labels)),
        ):
            body.append(f"- {self.link(p, f'{folder}/index.md', t(folder))}: {count}")
        body.append(f"- {self.link(p, 'custom/index.md', t('cp_title'))}: {len(self.custom_pages)}")
        if any(pg.path == "overview/topics.md" for pg in self.pages):
            body.insert(body.index(f"## {t('overview')}"), f"## {t('overview_title')}")
            body.insert(body.index(f"## {t('overview')}"), "")
            body.insert(body.index(f"## {t('overview')}"), t("ov_home_text"))
            body.insert(body.index(f"## {t('overview')}"), "")
            body.insert(body.index(f"## {t('overview')}"), f"- {self.link(p, 'overview/big-picture.md', t('ov_big_title'))}")
            body.insert(body.index(f"## {t('overview')}"), f"- {self.link(p, 'overview/topics.md', t('ov_topics_title'))}")
            body.insert(body.index(f"## {t('overview')}"), f"- {self.link(p, 'overview/day.md', t('ov_day_title'))}")
            body.insert(body.index(f"## {t('overview')}"), "")
        body.append(f"- {self.link(p, 'glossary.md', t('glossary'))}")
        self.pages.append(Page(p, t("home_title"), "home", "\n".join([f"# {t('home_title')}", ""] + body + self.footer())))


def to_plain(value: Any) -> Any:
    """HA-YAML-Knoten (NodeDictClass, NodeStrClass …) in einfache Typen wandeln."""
    if isinstance(value, dict):
        return {str(k): to_plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [to_plain(v) for v in value]
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, int):
        return int(value)
    if isinstance(value, float):
        return float(value)
    return str(value)


def dump_yaml(config: Any) -> str:
    import yaml  # noqa: PLC0415

    try:
        return yaml.safe_dump(to_plain(config), allow_unicode=True, sort_keys=False, width=100)
    except yaml.YAMLError:
        return str(config)
