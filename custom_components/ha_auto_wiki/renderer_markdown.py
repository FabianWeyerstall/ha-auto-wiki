"""Erzeugt aus einem :class:`Snapshot` alle Markdown-Seiten des Wikis."""

from __future__ import annotations

import logging
import re
import unicodedata
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any

from .dashboards import DashboardAnalyzer, DashboardInfo, Match, dashboard_labels, match_items
from .explain import Explainer, get_actions, get_conditions, get_triggers, short_template
from .i18n import Translator
from .model import ScriptLike, Snapshot
from .quirks import collect_entities, collect_refs, scan_quirks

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


def md_escape(text: Any) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


@dataclass
class Page:
    path: str
    title: str
    kind: str
    text: str
    tags: dict[str, list[str]] = field(default_factory=dict)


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

    def with_purpose(self, renderer: "MarkdownRenderer", errors: list[str]) -> "Analyzed":
        self.purpose = renderer._guard(errors, "purpose", renderer.derive_purpose, self.item, self.affected) or []
        return self


class MarkdownRenderer:
    def __init__(self, snapshot: Snapshot) -> None:
        self.s = snapshot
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

    def add(self, path: str, title: str, kind: str, body: list[str], **tags: list[str]) -> None:
        head = [f"# {title}", ""]
        if path != "index.md":
            head.insert(0, self.link(path, "index.md", self.t("back_home")) + "\n")
        self.pages.append(Page(path, title, kind, "\n".join(head + body + self.footer()), tags))

    def entity_table(self, entity_ids: list[str] | set[str]) -> list[str]:
        if not entity_ids:
            return [self.t("none")]
        t = self.t
        rows = [
            f"| {t('table_name')} | {t('table_entity')} | {t('table_area')} | {t('table_integration')} |",
            "|---|---|---|---|",
        ]
        for eid in sorted(entity_ids, key=lambda e: natural(self.s.info(e).name)):
            info = self.s.info(eid)
            rows.append(f"| {md_escape(info.name)} | `{eid}` | {md_escape(info.area or '—')} | {md_escape(info.integration or '—')} |")
        return rows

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
            _LOGGER.warning("Analyse von %s fehlgeschlagen: %s", item.entity_id or item.key, err, exc_info=True)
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
        ).with_purpose(self, errors)

    def all_entities(self, cfg: Any) -> set[str]:
        """Entitäten inkl. der über Registry-IDs referenzierten (Geräte-Aktionen)."""
        entities = collect_entities(cfg)
        regs, _ = collect_refs(cfg)
        entities.update(eid for r in regs if (eid := self.s.entity_for_registry_id(r)))
        return entities

    def affected_items(self, cfg: dict[str, Any]) -> list[tuple[str, str | None, str]]:
        """Was die Aktionen ansteuern: (Name, Bereich, Domain)."""
        actions = get_actions(cfg)
        ents = self.all_entities(actions)
        _, devs = collect_refs(actions)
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
        trig_text = self.ex.join([self.ex.trigger(x) for x in get_triggers(cfg)[:2]], "or")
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

    @staticmethod
    def _guard(errors: list[str], part: str, fn: Any, *args: Any) -> Any:
        try:
            return fn(*args)
        except Exception as err:  # noqa: BLE001
            _LOGGER.warning("%s fehlgeschlagen: %s", part, err, exc_info=True)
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

        # Wer ruft welches Skript auf?
        callers: dict[str, list[Analyzed]] = defaultdict(list)
        for a in autos + scripts:
            for eid in a.entities:
                if eid.startswith("script."):
                    callers[eid].append(a)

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
            lambda: self.render_projects(autos + scripts),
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
            _LOGGER.warning("Seite %s konnte nicht erzeugt werden: %s", path or "(Übersicht)", err, exc_info=True)
            del self.pages[before:]
            if not path:
                return
            body = [self.t("render_error", part="page", error=md_escape(f"{type(err).__name__}: {err}").replace("`", "'")[:200]), ""]
            if config is not None:
                body += ["```yaml", dump_yaml(config).rstrip(), "```"]
            self.add(path, title or path, "automation" if path.startswith("automations/") else "script" if path.startswith("scripts/") else "dashboard", body)

    def render_item(self, a: Analyzed, dashboards: list[DashboardInfo], callers: dict[str, list[Analyzed]]) -> None:
        t, item, cfg, p = self.t, a.item, a.item.config, a.path
        body: list[str] = []
        meta = []
        if item.entity_id:
            meta.append(f"`{item.entity_id}`")
        if item.state:
            meta.append(t("state_line", state=item.state))
        if item.last_triggered:
            meta.append(t("last_triggered", ts=item.last_triggered))
        if meta:
            body += [" · ".join(meta), ""]
        if item.labels:
            links = [self.link(p, f"projects/{slugify(lbl)}.md", lbl) for lbl in item.labels]
            body += [f"**{t('labels')}:** " + ", ".join(links), ""]

        if a.errors:
            body += [t("render_error", part=", ".join(e.split(":")[0] for e in a.errors), error=md_escape(a.errors[0]).replace("`", "'")[:200]), ""]
        body += [f"## {t('purpose')}", ""]
        desc = (cfg.get("description") or "").strip()
        if desc:
            body += [desc, ""]
        if a.purpose:
            body += [" ".join(a.purpose), ""]
            if not desc:
                body += [t("purpose_derived"), ""]
        elif not desc:
            body += [t("no_description"), ""]
        if a.summary:
            body += [f"## {t('in_short')}", "", a.summary, ""]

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
                body.append(f"- `{name}` ({md_escape(label)}){extra}")
            body.append("")

        body += [f"## {t('what_section')}", ""]
        steps = self._guard(a.errors, "actions", lambda: self.ex.actions(get_actions(cfg))) or []
        body += self.bullet_lines(steps) or [t("none")]
        body.append("")

        body += [f"## {t('affects')}", ""]
        by_area: dict[str, list[str]] = defaultdict(list)
        for name, area, _ in a.affected:
            by_area[area or t("no_area")].append(name)
        for area in sorted(by_area, key=lambda x: (x == t("no_area"), x)):
            body.append(f"- **{area}:** {', '.join(sorted(set(by_area[area]), key=natural))}")
        if not by_area:
            body.append(t("affects_none"))
        body.append("")

        body += [f"## {t('quirks')}", ""]
        body += [f"- {q}" for q in a.quirks]
        body.append("")

        if dashboards:
            body += [f"## {t('related_dashboards')}", ""]
            body += [f"- {self.link(p, f'dashboards/{slugify(d.url_path)}.md', d.title)}" for d in dashboards]
            body.append("")
        if item.kind == "script" and callers.get(f"script.{item.key}"):
            body += [f"## {t('called_by')}", ""]
            body += [f"- {self.link(p, c.path, c.title)}" for c in callers[f"script.{item.key}"]]
            body.append("")

        body += [f"## {t('entities')}", ""]
        body += self.entity_table(a.entities)
        body += ["", "<details><summary>YAML</summary>", "", "```yaml", dump_yaml(cfg).rstrip(), "```", "", "</details>"]
        areas = sorted({self.s.info(e).area for e in a.entities if self.s.info(e).area} | ({item.area} if item.area else set()))
        self.add(p, a.title, item.kind, body, labels=item.labels, areas=areas,
                 dashboards=[d.title for d in dashboards])

    def _each(self, errors: list[str], part: str, fn: Any, value: Any) -> str:
        result = self._guard(errors, part, fn, value)
        return result if result is not None else f"`{short_template(value)}`"

    def render_dashboard(self, d: DashboardInfo, matches: list[Match], by_key: dict[tuple[str, str], Analyzed]) -> None:
        t = self.t
        p = f"dashboards/{slugify(d.url_path)}.md"
        body = [t("dashboard_url", url=d.url_path), ""]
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
        body += [f"## {t('entities')}", ""]
        body += self.entity_table(d.entities)
        self.add(p, d.title, "dashboard", body)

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
            self.add(p, area, "area", body)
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
            self.add(p, title, "integration", body)
        self.add("integrations/index.md", t("integrations"), "index", index or [t("none")])

    def render_projects(self, items: list[Analyzed]) -> None:
        t = self.t
        index = []
        for label in sorted(self.s.labels):
            p = f"projects/{slugify(label)}.md"
            ents = {eid for eid, info in self.s.entities.items() if label in info.labels}
            tagged = [a for a in items if label in a.item.labels]
            related = [a for a in items if a not in tagged and a.entities & ents]
            index.append(f"- {self.link('projects/index.md', p, label)} – {len(tagged)} / {len(ents)}")
            body = [t("project_page_intro", name=label), ""]
            for heading, group in ((t("automations") + " / " + t("scripts"), tagged), (t("related_automations"), related)):
                body += [f"## {heading}", ""]
                body += [f"- {self.link(p, a.path, a.title)}" + (f" – {a.summary}" if a.summary else "")
                         for a in sorted(group, key=lambda x: x.title.lower())] or [t("none")]
                body.append("")
            body += [f"## {t('entities')}", ""] + self.entity_table(ents)
            self.add(p, label, "project", body)
        self.add("projects/index.md", t("projects"), "index", index or [t("none")])

    def render_home(self, autos: list[Analyzed], scripts: list[Analyzed], dashboards: list[DashboardInfo]) -> None:
        t = self.t
        p = "index.md"
        body = [t("home_intro"), "", f"## {t('overview')}", ""]
        for folder, count in (
            ("automations", len(autos)),
            ("scripts", len(scripts)),
            ("dashboards", len(dashboards)),
            ("areas", len(set(self.s.areas) | {i.area for i in self.s.entities.values() if i.area})),
            ("integrations", len(set(self.s.integrations) | {i.integration for i in self.s.entities.values() if i.integration})),
            ("projects", len(self.s.labels)),
        ):
            body.append(f"- {self.link(p, f'{folder}/index.md', t(folder))}: {count}")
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
