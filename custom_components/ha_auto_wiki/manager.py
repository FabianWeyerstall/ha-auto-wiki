"""WikiManager: hält den Zustand der Instanz und baut das Wiki (entprellt) neu."""

from __future__ import annotations

import asyncio
from datetime import date, timedelta
import logging
from pathlib import Path
from typing import Any


from homeassistant.config_entries import ConfigEntry
from homeassistant.core import Event, HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er, label_registry as lr
from homeassistant.helpers.debounce import Debouncer
from homeassistant.helpers.storage import Store

from homeassistant.util import dt as dt_util

from .ai import build_flow_prompt, parse_flow, AiCache, AiError, AiSettings, async_complete_ai_task, build_prompt, content_hash
from .collector import async_collect
from .step_notes import OK as STEP_OK, StepNotes, resolve as step_resolve
from .const import (
    BACKUP_EVERY_DAYS,
    CONF_ORPHAN_CLEANUP,
    ORPHAN_KEEP_DAYS,
    BACKUP_KEEP,
    CONF_BACKUP_DIR,
    CONF_READ_ACCESS,
    CONF_READ_SECRETS,
    VERSION,
    CONF_LANGUAGE,
    CONF_OUTPUT_DIR,
    CONF_PANEL,
    DEBOUNCE_SECONDS,
    DEFAULT_OUTPUT_DIR,
    DOMAIN,
)
from .export import build_zip, write_export
from .history import HISTORY_KEY, HISTORY_VERSION, diff, fingerprint, merge_log
from .i18n import TEXTS, Translator
from .renderer_markdown import MarkdownRenderer, Page
from .custom_pages import CustomPage, CustomPageError, clean_fields, delete_custom_page, load_custom_pages, unique_path, write_custom_page
from .project_log import PROJECT_CATEGORY, apply_entry, find_project, is_project_page
from .setup_wizard import apply_emergency_answers, emergency_sections, progress, template_questions
from .storage import NoteError, Redactor, current_section, delete_orphans, has_real_notes, list_orphans, load_secret_values, save_note_file, write_pages


_LOGGER = logging.getLogger(__name__)



def default_language(hass: HomeAssistant) -> str:
    return "de" if (hass.config.language or "").lower().startswith("de") else "en"


PROTECTED_DIRS = {"www", ".storage", "custom_components", "deps", "backups", "tts"}


def resolve_output_dir(config_dir: str, value: str) -> Path:
    """Ausgabeordner muss innerhalb von /config liegen."""
    base = Path(config_dir).resolve()
    target = (base / (value or DEFAULT_OUTPUT_DIR)).resolve()
    if target == base or base not in target.parents:
        raise ValueError(f"output_dir must be a sub folder of {base}")
    if target.relative_to(base).parts[0] in PROTECTED_DIRS:
        # www wird von HA ohne Anmeldung ausgeliefert, die anderen enthalten Systemdaten
        raise ValueError(f"output_dir must not be inside {target.relative_to(base).parts[0]}")
    return target


# Was in self.hist dauerhaft gespeichert wird (Store "ha_auto_wiki_history"). Trotz des Namens ist das
# nicht nur der Änderungsverlauf, sondern der ganze gemerkte Zustand der Instanz. Alle anderen Schlüssel
# in self.hist (new_hashes, rebaseline, orphan_cleanup) gelten nur für den laufenden Neubau.
PERSISTED_STATE: dict[str, str] = {
    "hashes": "Fingerabdruck je Seite aus dem letzten Lauf, Grundlage des Änderungsverlaufs",
    "log": "Änderungsverlauf (neueste zuerst)",
    "since": "Zeitpunkt, ab dem der Verlauf geführt wird",
    "version": "Auto-Wiki-Version des letzten Laufs; nach einem Update kein falscher Verlauf",
    "notes_ts": "Seite -> Zeitpunkt, zu dem die Notiz zuletzt gespeichert oder bestätigt wurde („Notiz prüfen?“)",
    "emergency_seeded": "Notfallseite wurde einmal angelegt (danach nie wieder automatisch)",
    "emergency_v": "Stand der Notfallseiten-Vorlage, für einmalige Ergänzungen",
    "setup": "Einrichtungsassistent: leer, 'done' oder 'skipped'",
    "setup_answers": "Letzte Antworten im Einrichtungsassistenten",
    "setup_block": "Vom Assistenten geschriebener Block auf der Startseite",
    "backup": "Letzte Kopie außerhalb von HA (Zeitpunkt, Fehler)",
    "orphan_seen": "Verwaiste Seite -> Datum, an dem sie zuerst verwaist gefunden wurde",
    "orphan_list": "Zuletzt auf der Seite „Verwaiste Seiten“ gezeigte Liste",
}


class WikiManager:
    """Hält den Zustand einer Instanz und baut das Wiki (entprellt) neu."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        opts = {**entry.data, **entry.options}
        self.language: str = opts.get(CONF_LANGUAGE) or default_language(hass)
        self.output_dir = resolve_output_dir(hass.config.config_dir, opts.get(CONF_OUTPUT_DIR, DEFAULT_OUTPUT_DIR))
        self.show_panel: bool = opts.get(CONF_PANEL, True)
        self.backup_dir: str = str(opts.get(CONF_BACKUP_DIR) or "").strip()
        self.read_access: bool = bool(opts.get(CONF_READ_ACCESS, False))
        self.orphan_cleanup: bool = bool(opts.get(CONF_ORPHAN_CLEANUP, False))
        self.read_secrets: bool = bool(opts.get(CONF_READ_SECRETS, True))
        self.ai = AiSettings.from_options(opts)
        self.ai_cache = AiCache(hass)
        self.step_notes = StepNotes(hass)
        self.step_infos: dict[str, list[Any]] = {}  # Seitenpfad -> Schritte (aus dem letzten Lauf)
        self._ai_task: asyncio.Task | None = None
        self.ai_pending = 0
        self.ai_index: dict[str, tuple[Any, str]] = {}  # Seitenpfad -> (AiInput, Hash), nur „Das große Ganze“
        self.flow_index: dict[str, Any] = {}  # Seitenpfad -> AiInput, Automationen und Skripte
        self._secrets: set[str] = set()
        self.pages: list[Page] = []
        self.custom: dict[str, CustomPage] = {}
        self.last_redacted = 0
        self._hist_store: Store[dict[str, Any]] = Store(hass, HISTORY_VERSION, HISTORY_KEY)
        self.hist: dict[str, Any] = {}
        self._hist_loaded = False
        self.graph: dict[str, Any] = {"nodes": [], "edges": []}
        self.unlabeled: list[dict[str, Any]] = []
        self.generated_at: str | None = None
        self.last_error: str | None = None
        self._lock = asyncio.Lock()
        self.debouncer = Debouncer(
            hass, _LOGGER, cooldown=DEBOUNCE_SECONDS, immediate=False, function=self.async_rebuild
        )

    @callback
    def schedule(self, _event: Event | None = None) -> None:
        self.hass.async_create_task(self.debouncer.async_call(), eager_start=True)

    async def async_rebuild(self) -> None:
        async with self._lock:
            try:
                await self._rebuild()
                self.last_error = None
            except Exception as err:
                # Fehlertexte können YAML-Auszüge enthalten: schwärzen, kein Traceback ins Log.
                safe = Redactor(self._secrets).redact(f"{type(err).__name__}: {err}")
                self.last_error = safe
                _LOGGER.error("Wiki konnte nicht erzeugt werden: %s", safe)

    async def _load_secrets(self) -> set[str]:
        """Werte aus secrets.yaml nur zum Schwärzen laden, wenn der Schalter an ist."""
        if not self.read_secrets:
            return set()
        return await self.hass.async_add_executor_job(load_secret_values, self.hass.config.config_dir)

    async def _rebuild(self) -> None:
        hass = self.hass
        snapshot = await async_collect(hass, self.language)
        secrets = await self._load_secrets()
        self._secrets = secrets
        if self.ai.usable:
            await self.ai_cache.async_load()
            await self.step_notes.async_load()
            if self.ai_cache.scrub(Redactor(secrets)):
                await self.ai_cache.async_save()
        if not self._hist_loaded:
            self.hist = await self._hist_store.async_load() or {}
            self._hist_loaded = True
        custom = await self._load_custom_pages()
        self.hist["rebaseline"] = self.hist.get("version") != VERSION
        self.hist["orphan_cleanup"] = self.orphan_cleanup
        step_out: dict[str, Any] = {}
        # Rendern ist reines Python auf Kopien der Daten: im Executor, damit
        # auch 400+ Automationen den Event-Loop nicht blockieren.
        pages, ai_inputs, graph, unlabeled = await hass.async_add_executor_job(
            _render_and_redact, snapshot, secrets, self._ai_lookup if self.ai.usable else None, custom, self.hist,
            self.step_notes.snapshot(), step_out,
        )
        self.step_infos = step_out
        self.hist["hashes"] = self.hist["new_hashes"]
        self.hist["version"] = VERSION
        custom_pages = [p for p in pages if p.kind == "custom"]
        pages = [p for p in pages if p.kind != "custom"]  # eigene Seiten schreibt der Generator nie
        placeholders = tuple(TEXTS[lang]["notes_placeholder"] for lang in TEXTS)
        result = await hass.async_add_executor_job(
            write_pages, str(self.output_dir), {p.path: p.text for p in pages}, placeholders,
            tuple(TEXTS[lang]["ov_vision_placeholder"] for lang in TEXTS),
            Redactor(secrets),
        )
        if await self._orphans_update():
            self.schedule()  # Liste hat sich geändert: Seite „Verwaiste Seiten“ neu schreiben
        for page in pages:
            page.text = result.pages.get(page.path, page.text)  # inkl. erhaltener Notizen
        self._mark_outdated_notes(pages, placeholders)
        await self._hist_save()
        await self.async_backup()
        self.pages = pages + custom_pages
        self.graph = graph
        self.unlabeled = unlabeled
        self.generated_at = snapshot.generated_at
        _LOGGER.info(
            "Wiki aktualisiert: %s Seiten (%s geschrieben, %s unverändert, %s entfernt, %s verwaist) in %s",
            len(pages), result.written, result.unchanged, result.removed, len(result.orphaned), self.output_dir,
        )
        if self.ai.usable:
            self._start_ai_fill(ai_inputs, secrets)

    async def _load_custom_pages(self) -> list[CustomPage]:
        """Eigene Seiten lesen; die Notfallseite dabei einmalig anlegen bzw. auf die neue Vorlage ergänzen."""
        if not self.hist.get("emergency_seeded"):
            await self._seed_emergency_page()
        custom = await self.hass.async_add_executor_job(load_custom_pages, str(self.output_dir))
        self.custom = {c.path: c for c in custom}
        if self.hist.get("emergency_v", 1) < 2:
            await self._extend_emergency_page()
            custom = await self.hass.async_add_executor_job(load_custom_pages, str(self.output_dir))
            self.custom = {c.path: c for c in custom}
        return custom

    # ------------------------------------------------------------------ KI (optional)
    def _ai_lookup(self, item: Any) -> tuple[str, str, str] | None:
        """Zwischengespeicherten KI-Text liefern, aber nur, wenn die Konfiguration unverändert ist."""
        if not self.ai.usable:
            return None
        entry = self.ai_cache.get(item.path, content_hash(item, self.language, self.ai))
        if entry:
            return entry["text"], entry.get("model", self.ai.model), entry.get("ts", "")
        # Keine Erklärung verlieren: die letzte bleibt sichtbar, als veraltet markiert, bis eine neue da ist.
        old = self.ai_cache.get_any(item.path)
        if old:
            stale = Translator(self.language)("ai_stale")
            return old["text"], old.get("model", self.ai.model), f"{old.get('ts', '')}, {stale}"
        return None

    def current_explanation(self, path: str) -> str | None:
        entry = self.ai_index.get(path)
        found = self.ai_cache.get(path, entry[1]) if entry else None
        return found["text"] if found else None

    def needs_explanation(self, path: str) -> bool:
        if path in self.flow_index:
            return self.flow_needs_work(path)
        return path in self.ai_index and self.current_explanation(path) is None

    def flow_needs_work(self, path: str) -> bool:
        """Automation/Skript: noch kein Ablauf, oder Schritte wurden geändert bzw. sind neu und keiner Gruppe zugeordnet."""
        infos = self.step_infos.get(path)
        if not infos:
            return False
        flow = self.step_notes.flows.get(path)
        if not flow or not flow.get("intent"):
            return True
        views, loose = step_resolve(infos, flow)
        return bool(loose) or len(views) < len(flow.get("groups", [])) or any(v.status != STEP_OK for v in views)

    def pending_explanations(self) -> list[tuple[str, str]]:
        """Seiten, die KI-Arbeit brauchen: Automationen/Skripte ohne gültigen Ablauf, dazu „Das große Ganze“."""
        items = [*self.flow_index.items(), *((p, i) for p, (i, _) in self.ai_index.items())]
        return [(p, i.title) for p, i in items if self.needs_explanation(p)]

    async def async_save_explanation(self, path: str, text: str, model: str) -> None:
        """Von einem MCP-Client gelieferte Erklärung speichern (Geheimnisse werden trotzdem entfernt)."""
        entry = self.ai_index.get(path)
        if entry is None:
            if path in self.flow_index or path in self.step_infos:
                raise HomeAssistantError(f"{path} is an automation/script: use get_steps and save_flow (intent and groups) instead")
            raise HomeAssistantError(f"No AI explanation possible for this page: {path}")
        clean_model = " ".join(model.split())[:60] or "MCP"
        self.ai_cache.set(path, entry[1], Redactor(self._secrets).redact(text), clean_model, dt_util.now().strftime("%Y-%m-%d"))
        await self.ai_cache.async_save()
        self.schedule()

    async def _orphans_update(self, delete: list[str] | None = None) -> bool:
        """Liste der verwaisten Seiten pflegen (Datum des ersten Fundes), nach 30 Tagen löschen, wenn gewünscht.

        True, wenn sich die Liste gegenüber der zuletzt geschriebenen Seite geändert hat.
        """
        base = str(self.output_dir)
        if delete:
            await self.hass.async_add_executor_job(delete_orphans, base, delete)
        found = await self.hass.async_add_executor_job(list_orphans, base)
        today = dt_util.now().date()
        seen: dict[str, str] = self.hist.get("orphan_seen", {})
        seen = {o["path"]: seen.get(o["path"], today.isoformat()) for o in found}
        if self.orphan_cleanup:
            old = [p for p, d in seen.items() if (today - date.fromisoformat(d)).days >= ORPHAN_KEEP_DAYS]
            if old:
                gone = set(await self.hass.async_add_executor_job(delete_orphans, base, old))
                found = [o for o in found if o["path"] not in gone]
                seen = {p: d for p, d in seen.items() if p not in gone}
        listing = [
            {**o, "since": seen[o["path"]], "delete_on": (date.fromisoformat(seen[o["path"]]) + timedelta(days=ORPHAN_KEEP_DAYS)).isoformat()}
            for o in found
        ]
        changed = listing != self.hist.get("orphan_list", [])
        self.hist["orphan_seen"] = seen
        self.hist["orphan_list"] = listing
        if changed:
            await self._hist_save()
        return changed

    async def async_orphans(self) -> list[dict[str, str]]:
        if await self._orphans_update():
            self.schedule()
        return self.hist.get("orphan_list", [])

    async def async_delete_orphans(self, paths: list[str] | None) -> list[str]:
        listed = {o["path"] for o in await self.async_orphans()}
        wanted = [p for p in (paths or sorted(listed)) if p in listed]
        await self._orphans_update(delete=wanted)
        self.schedule()
        return wanted

    def step_status(self, path: str) -> dict[str, Any]:
        """Schritte einer Seite und der gespeicherte Ablauf (für die MCP-Werkzeuge)."""
        infos = self.step_infos.get(path)
        if infos is None:
            raise HomeAssistantError(f"Unknown automation/script page: {path}")
        flow = self.step_notes.flows.get(path)
        views, loose = step_resolve(infos, flow)
        group_of = {n: gi for gi, v in enumerate(views, 1) for n in v.steps}
        return {
            "steps": [{"step": i.n, "text": i.local, "group": group_of.get(i.n)} for i in infos],
            "intent": (flow or {}).get("intent", ""),
            "groups": [{"group": gi, "title": v.group["title"], "text": v.group["text"], "steps": v.steps, "status": v.status}
                       for gi, v in enumerate(views, 1)],
            "unexplained_steps": loose,
        }

    async def async_save_flow(self, path: str, intent: str, groups: list[tuple[str, str, list[int]]], model: str) -> None:
        infos = self.step_infos.get(path)
        if infos is None:
            raise HomeAssistantError(f"Unknown automation/script page: {path}")
        clean_model = " ".join(model.split())[:60] or "MCP"
        redact = Redactor(self._secrets).redact
        try:
            self.step_notes.put(path, infos, redact(intent), [(redact(t), redact(x), n) for t, x, n in groups], clean_model,
                                dt_util.now().strftime("%Y-%m-%d"))
        except ValueError as err:
            raise HomeAssistantError(str(err)) from err
        await self.step_notes.async_save()
        self.schedule()

    def _emergency_page(self) -> CustomPage | None:
        title = Translator(self.language)("em_title")
        return next((p for p in self.custom.values() if p.title == title), None)

    def _em_questions(self) -> dict[str, str]:
        tr = Translator(self.language)
        return template_questions(tr("em_body"), tr("em_extra"))

    def setup_state(self) -> dict[str, Any]:
        """Vorbefüllung und Stand für den Einrichtungsassistenten (nur für Admins)."""
        page = self._emergency_page()
        sections = emergency_sections(page.body, self._em_questions()) if page else []
        big = next((p for p in self.pages if p.path == "overview/big-picture.md"), None)
        placeholders = tuple(TEXTS[lang]["ov_vision_placeholder"] for lang in TEXTS)
        vision = (current_section(big.text, "vision") or "").strip() if big else ""
        note_ph = tuple(TEXTS[lang]["notes_placeholder"] for lang in TEXTS)
        missing = [{"path": p.path, "title": p.title} for p in self.pages
                   if p.kind in ("automation", "script") and not has_real_notes(p.text, note_ph)]
        return {
            "answers": self.hist.get("setup_answers", {}),
            "emergency_path": page.path if page else "",
            "emergency": sections,
            "progress": progress(sections, missing, bool(vision) and vision not in placeholders),
        }

    async def async_setup_assistant(self, *, audience: str, who: str = "", idea: str = "", helper: str = "",
                                    emergency: dict[str, str] | None = None, skip: bool = False) -> None:
        """Einrichtungsassistent: Zielgruppe und Idee in „Idee und Vision“, Antworten in die Notfallseite.

        Wiederholtes Speichern ersetzt den früheren Text, es wird nichts doppelt angehängt.
        """
        if skip:
            self.hist["setup"] = self.hist.get("setup") if self.hist.get("setup") == "done" else "skipped"
            await self._hist_save()
            return
        tr = Translator(self.language)
        if audience not in ("family", "survivors", "successor", "me"):
            raise HomeAssistantError("Invalid audience")
        who, idea = who.strip()[:200], idea.strip()[:2000]
        lines = [tr("setup_for", who=tr("setup_aud_" + audience) + (f" ({who})" if who else ""))]
        if idea:
            lines += ["", idea]
        big = next((p for p in self.pages if p.path == "overview/big-picture.md"), None)
        existing = (current_section(big.text, "vision") or "").strip() if big else ""
        block = "\n".join(lines)
        previous = (self.hist.get("setup_block") or "").strip()
        if previous and previous in existing:
            text = existing.replace(previous, block, 1)  # Wiederholung ersetzt den früheren Text
        elif existing and existing not in tuple(TEXTS[lang]["ov_vision_placeholder"] for lang in TEXTS):
            text = existing + "\n\n" + block
        else:
            text = block
        await self.async_save_note("overview/big-picture.md", text, section="vision", mode="replace", source="user")
        answers = {str(k)[:200]: str(v)[:2000] for k, v in (emergency or {}).items()}
        page = self._emergency_page()
        questions = self._em_questions()
        if page and helper.strip():
            call = next((h for h, q in questions.items() if tr("em_helper_placeholder").endswith(q)), None)
            if call:
                answers.setdefault(call, helper.strip()[:300])
        if page and answers:
            prefix = tr("em_helper_placeholder").split(":", 1)[0] + ":"
            body = apply_emergency_answers(page.body, answers, questions, prefix)
            if body != page.body:
                await self.async_update_page(page.path, body=body)
        self.hist["setup_block"] = block
        self.hist["setup_answers"] = {"audience": audience, "who": who, "idea": idea}
        self.hist["setup"] = "done"
        await self._hist_save()

    async def _hist_save(self) -> None:
        await self._hist_store.async_save({k: self.hist[k] for k in PERSISTED_STATE if k in self.hist})

    def _mark_outdated_notes(self, pages: list[Page], placeholders: tuple[str, ...]) -> None:
        """„Notiz prüfen?“: Seite hat sich geändert, nachdem die Notiz zuletzt bestätigt oder gespeichert wurde."""
        now = dt_util.now().strftime("%Y-%m-%d %H:%M")
        notes_ts: dict[str, str] = self.hist.setdefault("notes_ts", {})
        changed: dict[str, str] = {}
        for entry in self.hist.get("log", []):
            if entry["type"] in ("changed", "added") and entry["path"] not in changed:
                changed[entry["path"]] = entry["ts"]  # Verlauf: neueste zuerst
        for page in pages:
            if page.kind in ("index", "overview", "glossary"):
                continue
            if not has_real_notes(page.text, placeholders):
                notes_ts.pop(page.path, None)
                continue
            seen = notes_ts.setdefault(page.path, now)  # Notiz zum ersten Mal gesehen: gilt als aktuell
            if changed.get(page.path, "") > seen:
                page.meta = {**page.meta, "note_check": changed[page.path]}

    async def async_note_ok(self, path: str) -> None:
        """„Notiz passt noch“ bestätigen."""
        page = next((p for p in self.pages if p.path == path), None)
        if page is None:
            raise HomeAssistantError(f"Unknown wiki page: {path}")
        self.hist.setdefault("notes_ts", {})[path] = dt_util.now().strftime("%Y-%m-%d %H:%M")
        page.meta = {k: v for k, v in page.meta.items() if k != "note_check"}
        await self._hist_save()

    async def _seed_emergency_page(self) -> None:
        """Einmalig die Seite „Wenn etwas nicht geht“ mit leeren Standardabschnitten anlegen (nichts Geratenes)."""
        tr = Translator(self.language)
        base = str(self.output_dir)

        def job() -> None:
            today = dt_util.now().strftime("%Y-%m-%d")
            title = tr("em_title")
            page = CustomPage(unique_path(base, title), title, tr("em_body") + tr("em_extra"), tr("em_category"), [], "user", today, today)
            write_custom_page(base, page, must_exist=False)

        try:
            await self.hass.async_add_executor_job(job)
        except CustomPageError:
            pass
        self.hist["emergency_seeded"] = True  # gelöscht bleibt gelöscht
        self.hist["emergency_v"] = 2
        await self._hist_save()

    async def _extend_emergency_page(self) -> None:
        """Seiten aus Version 0.4/0.5 bekommen die neuen Abschnitte einmal unten angehängt (nichts wird verändert)."""
        tr = Translator(self.language)
        self.hist["emergency_v"] = 2
        base = str(self.output_dir)
        for page in list(self.custom.values()):
            if page.title == tr("em_title") and tr("em_extra_marker") not in page.body:
                new = CustomPage(page.path, page.title, page.body.rstrip("\n") + tr("em_extra"), page.category, page.labels, page.by,
                                 page.created, dt_util.now().strftime("%Y-%m-%d"))
                # läuft schon unter dem Rebuild-Lock: direkt schreiben, nicht über async_update_page
                await self.hass.async_add_executor_job(lambda n=new: write_custom_page(base, n, must_exist=True))
                break
        await self._hist_save()

    async def async_backup(self, *, force: bool = False) -> str | None:
        """Kopie als ZIP in den frei gewählten Zielordner (z. B. NAS-Freigabe), höchstens alle 7 Tage."""
        if not self.backup_dir:
            if force:
                raise HomeAssistantError("No backup folder is configured (Settings > Devices & services > Auto Wiki > Configure)")
            return None
        info = self.hist.get("backup") or {}
        if not force and info.get("ts") and not info.get("error"):
            last = dt_util.parse_datetime(info["ts"])
            if last and (dt_util.now() - last).days < BACKUP_EVERY_DAYS:
                return None
        secrets = await self._load_secrets()
        redactor = Redactor(secrets)
        try:
            path = await self.hass.async_add_executor_job(
                write_export, self.hass.config.config_dir, str(self.output_dir), redactor.redact, self.backup_dir, BACKUP_KEEP
            )
        except OSError as err:
            message = redactor.redact(f"{type(err).__name__}: {err}")
            self.hist["backup"] = {"ts": info.get("ts", ""), "error": message}
            _LOGGER.warning("Kopie des Wikis konnte nicht geschrieben werden: %s", message)
            await self._hist_save()
            if force:
                raise HomeAssistantError(message) from err
            return None
        self.hist["backup"] = {"ts": dt_util.now().isoformat(timespec="minutes"), "path": path, "error": ""}
        await self._hist_save()
        return path

    async def async_export(self, *, to_file: bool) -> Any:
        """Wiki als ZIP: in eine Datei unter /config (Dienst) oder als Bytes (Panel)."""
        secrets = await self._load_secrets()
        redact = Redactor(secrets).redact
        if to_file:
            return await self.hass.async_add_executor_job(write_export, self.hass.config.config_dir, str(self.output_dir), redact)
        return await self.hass.async_add_executor_job(build_zip, str(self.output_dir), redact)

    async def async_set_label(self, entity_id: str, label: str, *, create: bool = False) -> dict[str, str]:
        """Label einer Automation/eines Skripts in Home Assistant selbst setzen (Entity-Registry).

        ``label``: Name oder ID eines vorhandenen Labels; mit ``create`` wird ein fehlendes Label angelegt.
        Bestehende Labels der Entität bleiben erhalten.
        """
        if entity_id.split(".", 1)[0] not in ("automation", "script"):
            raise HomeAssistantError("Only automations and scripts can be labelled here")
        ent_reg = er.async_get(self.hass)
        entry = ent_reg.async_get(entity_id)
        if entry is None:
            raise HomeAssistantError(
                f"{entity_id} has no unique ID (e.g. defined in YAML without an id), so Home Assistant cannot store a label for it"
            )
        label_reg = lr.async_get(self.hass)
        wanted = label.strip()
        if not wanted or len(wanted) > 255:
            raise HomeAssistantError("Invalid label")
        found = label_reg.async_get_label(wanted) or next(
            (item for item in label_reg.async_list_labels() if item.name.casefold() == wanted.casefold()), None
        )
        if found is None:
            if not create:
                raise HomeAssistantError(f"Label '{wanted}' does not exist")
            found = label_reg.async_create(wanted)
        ent_reg.async_update_entity(entity_id, labels=set(entry.labels) | {found.label_id})
        return {"entity_id": entity_id, "label": found.name, "label_id": found.label_id}
    async def _custom_op(self, func: Any, *args: Any) -> Any:
        secrets = await self._load_secrets()
        base_redact = Redactor(secrets).redact
        counter = {"n": 0}

        def redact(text: str) -> str:
            out = base_redact(text)
            counter["n"] += max(0, out.count("***") - text.count("***"))
            return out

        try:
            result = await self.hass.async_add_executor_job(func, redact, *args)
            self.last_redacted = counter["n"]
            return result
        except CustomPageError as err:
            raise HomeAssistantError(str(err)) from err

    async def async_create_page(self, title: str, body: str, *, category: str = "", labels: list[str] | None = None, source: str = "user") -> str:
        """Eigene Seite anlegen (``custom/<slug>.md``). Gibt den Seitenpfad zurück."""
        base = str(self.output_dir)

        def job(redact: Any) -> CustomPage:
            t, b, c, lbl = clean_fields(title, body, category, labels or [], redact)
            today = dt_util.now().strftime("%Y-%m-%d")
            page = CustomPage(unique_path(base, t), t, b, c, lbl, "claude" if source == "claude" else "user", today, today)
            write_custom_page(base, page, must_exist=False)
            return page

        async with self._lock:
            page = await self._custom_op(job)
        self.custom[page.path] = page
        await self.async_rebuild()
        return page.path

    async def async_update_page(self, path: str, *, title: str | None = None, body: str | None = None, category: str | None = None,
                                labels: list[str] | None = None, source: str = "user") -> None:
        old = self.custom.get(path)
        if old is None:
            raise HomeAssistantError(f"Unknown custom page: {path}")
        if source == "claude" and old.by != "claude":
            raise HomeAssistantError("This page was written by hand; Claude may only change pages it created itself (use save_note to add a note instead).")
        base = str(self.output_dir)

        def job(redact: Any) -> CustomPage:
            t, b, c, lbl = clean_fields(old.title if title is None else title, old.body if body is None else body,
                                        old.category if category is None else category, old.labels if labels is None else labels, redact)
            page = CustomPage(path, t, b, c, lbl, old.by, old.created, dt_util.now().strftime("%Y-%m-%d"))
            write_custom_page(base, page, must_exist=True)
            return page

        async with self._lock:
            page = await self._custom_op(job)
        self.custom[path] = page
        await self.async_rebuild()

    async def async_project_log(self, project: str, text: str, *, version: str = "", why: str = "", author: str = "", summary: str = "",
                                status: str = "", parts: list[str] | None = None, source: str = "claude") -> dict[str, Any]:
        """Verlaufseintrag oben an eine Projektseite anhängen; die Seite wird bei Bedarf angelegt (Kategorie „Projekte“)."""
        base = str(self.output_dir)
        lang = self.language if self.language in PROJECT_CATEGORY else "en"
        today = dt_util.now().strftime("%Y-%m-%d")
        path = find_project(self.custom, project)
        if path is not None and not is_project_page(self.custom[path].category):
            raise HomeAssistantError("A custom page with this title exists but is not a project page; choose another project name.")
        old = self.custom.get(path) if path else None

        def job(redact: Any) -> tuple[CustomPage, bool]:
            fields = [redact(_x) for _x in (text, version, why, author, summary, status)]
            body = apply_entry(old.body if old else None, lang=lang, date=today, text=fields[0], version=fields[1], why=fields[2],
                               author=fields[3] or ("Claude" if source == "claude" else ""), summary=fields[4], status=fields[5],
                               parts=[redact(x) for x in parts or []])
            t, b, c, lbl = clean_fields(old.title if old else project, body, old.category if old else PROJECT_CATEGORY[lang],
                                        old.labels if old else [], redact)
            if old:
                page = CustomPage(old.path, t, b, c, lbl, old.by, old.created, today)
                write_custom_page(base, page, must_exist=True)
            else:
                page = CustomPage(unique_path(base, t), t, b, c, lbl, "claude" if source == "claude" else "user", today, today)
                write_custom_page(base, page, must_exist=False)
            return page, old is None

        async with self._lock:
            page, created = await self._custom_op(job)
        self.custom[page.path] = page
        await self.async_rebuild()
        return {"saved": True, "created": created, "path": page.path}

    async def async_delete_page(self, path: str, *, source: str = "user") -> None:
        old = self.custom.get(path)
        if old is None:
            raise HomeAssistantError(f"Unknown custom page: {path}")
        if source == "claude" and old.by != "claude":
            raise HomeAssistantError("This page was written by hand; only its owner can delete it.")
        base = str(self.output_dir)
        async with self._lock:
            await self._custom_op(lambda redact: delete_custom_page(base, path))
        self.custom.pop(path, None)
        self.pages = [p for p in self.pages if p.path != path]
        await self.async_rebuild()

    async def async_save_note(self, path: str, text: str, *, section: str = "notes", mode: str = "replace", source: str = "user") -> str:
        """Notiz (oder „Idee und Vision“) einer Wiki-Seite speichern. Nur Seiten, die das Wiki selbst kennt."""
        page = next((p for p in self.pages if p.path == path), None)
        if page is None:
            raise HomeAssistantError(f"Unknown wiki page: {path}")
        key = "notes_placeholder" if section == "notes" else "ov_vision_placeholder"
        placeholder = TEXTS[self.language][key]
        label = Translator(self.language)("note_from_claude", ts=dt_util.now().strftime("%Y-%m-%d")) if source == "claude" else ""
        async with self._lock:
            secrets = await self._load_secrets()
            try:
                new_text = await self.hass.async_add_executor_job(
                    save_note_file, str(self.output_dir), path, section, text, mode, label, placeholder, secrets
                )
            except NoteError as err:
                raise HomeAssistantError(str(err)) from err
        self.last_redacted = max(0, new_text.count("***") - page.text.count("***"))
        page.text = new_text
        if section == "notes":
            self.hist.setdefault("notes_ts", {})[path] = dt_util.now().strftime("%Y-%m-%d %H:%M")
            page.meta = {k: v for k, v in page.meta.items() if k != "note_check"}
            await self._hist_save()
        return new_text

    def _start_ai_fill(self, inputs: list[Any], secrets: set[str]) -> None:
        now = dt_util.utcnow().timestamp()
        self._secrets = secrets
        # Ein KI-Ergebnis pro Seite: Automationen/Skripte bekommen einen Ablauf (Absicht und Gruppen, StepNotes),
        # „Das große Ganze“ einen Text (AiCache).
        self.ai_index = {i.path: (i, content_hash(i, self.language, self.ai)) for i in inputs if i.kind == "overview"}
        self.flow_index = {i.path: i for i in inputs if i.kind != "overview"}
        # Kein Aufräumen des Caches: ein unvollständiger Snapshot (z. B. beim Start) darf Erklärungen nie löschen.
        missing: list[tuple[Any, str]] = []
        for path, (item, digest) in self.ai_index.items():
            if not self.ai_cache.get(path, digest) and not self.ai_cache.failed_recently(path, digest, now):
                missing.append((item, digest))
        for path, item in self.flow_index.items():
            digest = self._flow_digest(path)
            if self.flow_needs_work(path) and not self.ai_cache.failed_recently(path, digest, now):
                missing.append((item, digest))
        self.ai_pending = len(missing)
        if self.ai.pull:
            return  # MCP: der Client des Nutzers holt sich die Seiten selbst
        if missing and (self._ai_task is None or self._ai_task.done()):
            self._ai_task = self.hass.async_create_background_task(self._ai_fill(missing, secrets), f"{DOMAIN}_ai_fill")

    def _flow_digest(self, path: str) -> str:
        """Kennung des aktuellen Schrittstands, damit ein Fehlschlag nur für genau diesen Stand gemerkt wird."""
        return "flow:" + ",".join(i.fp for i in self.step_infos.get(path, []))

    async def _ai_fill(self, missing: list[tuple[Any, str]], secrets: set[str]) -> None:
        redactor = Redactor(secrets)
        semaphore = asyncio.Semaphore(2)
        generated = 0
        today = dt_util.now().strftime("%Y-%m-%d")

        async def one(item: Any, digest: str) -> None:
            nonlocal generated
            async with semaphore:
                try:
                    if item.kind == "overview":
                        prompt = build_prompt(item, self.language, redactor)
                        text = await async_complete_ai_task(self.hass, self.ai, self.language, prompt, item.kind)
                        self.ai_cache.set(item.path, digest, redactor.redact(text), self.ai.model, today)
                    else:
                        infos = self.step_infos.get(item.path, [])
                        prompt = build_flow_prompt(item, [(i.n, i.local) for i in infos], self.language, redactor)
                        answer = await async_complete_ai_task(self.hass, self.ai, self.language, prompt, "flow")
                        intent, groups = parse_flow(answer, len(infos))
                        redact = redactor.redact
                        self.step_notes.put(item.path, infos, redact(intent), [(redact(t), redact(x), n) for t, x, n in groups],
                                            self.ai.model, today)
                except (AiError, ValueError) as err:
                    _LOGGER.warning("KI-Erklärung für %s fehlgeschlagen (%s), der lokale Text bleibt", item.path, type(err).__name__)
                    self.ai_cache.set_failed(item.path, digest, dt_util.utcnow().timestamp() + 3600)
                    return
                generated += 1

        batch = missing[: max(1, self.ai.max_per_run)]
        await asyncio.gather(*(one(i, d) for i, d in batch))
        await self.ai_cache.async_save()
        await self.step_notes.async_save()
        if generated:
            self.schedule()  # Seiten mit den neuen KI-Texten neu schreiben (und ggf. nächste Runde)


def _render_and_redact(snapshot: Any, secrets: set[str], ai_lookup: Any = None, custom: list[Any] | None = None, hist: dict[str, Any] | None = None,
                       step_notes: dict[str, Any] | None = None, step_out: dict[str, Any] | None = None) -> tuple[list[Page], list[Any], dict[str, Any], list[dict[str, Any]]]:
    renderer = MarkdownRenderer(snapshot, ai_lookup if ai_lookup else None, custom, step_notes)
    pages = renderer.render()
    if step_out is not None:
        step_out.clear()
        step_out.update(renderer.step_infos)
    redactor = Redactor(secrets)
    for page in pages:
        page.text = redactor.redact(page.text)
        if page.meta:
            page.meta = redactor.redact_obj(page.meta)
    if hist is not None:
        # Änderungsverlauf: Vergleich mit dem Stand des letzten Laufs (erster Lauf = nur Ausgangsstand).
        volatile = {snapshot.generated_at} | {str(p.meta.get("last_triggered") or "") for p in pages}
        current = fingerprint(pages, volatile)
        prev = hist.get("hashes")
        # Nach einem Update von Auto Wiki sehen alle Seiten anders aus: das ist keine Änderung am System.
        new = diff(prev, current, snapshot.generated_at) if prev is not None and not hist.get("rebaseline") else []
        hist["new_hashes"] = current
        hist["log"] = merge_log(hist.get("log", []), new)
        hist.setdefault("since", snapshot.generated_at)
        renderer.pages = pages
        renderer.render_history(hist["log"], hist["since"])
        page = renderer.pages[-1]
        page.text = redactor.redact(page.text)
        renderer.render_orphans(hist.get("orphan_list", []), ORPHAN_KEEP_DAYS if hist.get("orphan_cleanup") else None)
        renderer.pages[-1].text = redactor.redact(renderer.pages[-1].text)
        pages = renderer.pages
    graph = renderer.system_map.to_graph() if getattr(renderer, "system_map", None) else {"nodes": [], "edges": []}
    graph = redactor.redact_obj(graph)
    smap = getattr(renderer, "system_map", None)
    unlabeled = redactor.redact_obj(list(smap.unlabeled)) if smap else []
    return pages, renderer.ai_inputs, graph, unlabeled


def find_manager(hass: HomeAssistant) -> WikiManager | None:
    """Die eine Auto-Wiki-Instanz (es gibt nur einen Config-Eintrag) oder None."""
    return next((m for m in hass.data.get(DOMAIN, {}).values() if isinstance(m, WikiManager)), None)


def get_manager(hass: HomeAssistant) -> WikiManager:
    """Wie find_manager, aber mit klarer Fehlermeldung, wenn Auto Wiki nicht eingerichtet ist."""
    manager = find_manager(hass)
    if manager is None:
        raise HomeAssistantError("Auto Wiki is not set up")
    return manager
