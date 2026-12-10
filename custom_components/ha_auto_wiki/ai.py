"""Optionale KI-Erklärung (Standard: aus).

Der lokal erzeugte Text bleibt immer die Basis. Die KI ergänzt pro Automation/Skript
einen Abschnitt, der klar als „KI-generiert“ gekennzeichnet ist. Ergebnisse werden pro
Seite zwischengespeichert und nur bei geänderter Konfiguration neu erzeugt.

Zwei Wege: MCP (der KI-Client des Nutzers holt sich die Seiten selbst, Auto Wiki sendet
nichts) oder AI Task (eine in Home Assistant eingerichtete KI, ohne eigenen Schlüssel im Wiki).

Datenschutz: An die KI gehen nur der Name, die (geschwärzte) Konfiguration und der
lokal erzeugte Text. Werte aus secrets.yaml, Webhook-IDs, Passwörter und Tokens werden
vorher entfernt (siehe :class:`storage.Redactor`).
"""

from __future__ import annotations

import hashlib
import json
import logging
from dataclasses import dataclass
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.storage import Store

from .redaction import Redactor

CACHE_KEY = "ha_auto_wiki_ai"
CACHE_VERSION = 1

_LOGGER = logging.getLogger(__name__)

PROVIDER_MCP = "mcp"  # Pull: der MCP-Client des Nutzers holt Seiten und speichert Erklärungen
PROVIDER_AI_TASK = "ai_task"  # eine in Home Assistant eingerichtete KI
PROVIDERS = (PROVIDER_MCP, PROVIDER_AI_TASK)
# Bis 0.11 gab es auch direkte Anbieter; deren Einstellungen entfernt die Migration in __init__.py.
REMOVED_PROVIDERS = ("anthropic", "openai_compatible")
MODEL_LABEL = {PROVIDER_MCP: "MCP", PROVIDER_AI_TASK: "AI Task"}
PROMPT_VERSION = 3
MAX_YAML_CHARS = 6000
MAX_LOCAL_CHARS = 3500
RETRY_AFTER_SECONDS = 3600
DEFAULT_MAX_PER_RUN = 25

FLOW_PROMPT = {
    "de": (
        "Du erklärst eine Home-Assistant-Automation oder ein Skript für Menschen ohne Vorwissen, etwa Angehörige, "
        "die in einem Jahr verstehen wollen, was passiert. Nutze ausschließlich die gelieferten Daten und erfinde nichts. "
        "Einfache, kurze Sätze auf Deutsch, Raum- und Gerätenamen statt Fachbegriffen wie Entität oder ID. "
        "Antworte nur mit JSON in dieser Form: "
        '{"intent": "ein bis zwei Sätze: wofür ist das und wann läuft es", '
        '"groups": [{"title": "kurzer Titel", "text": "ein Satz", "steps": [1, 2]}]}. '
        "Fasse gleichartige Schritte zu Gruppen zusammen (z. B. „Erdgeschoss: 8 Rollläden öffnen“), statt jeden einzeln zu erklären. "
        "Jeder nummerierte Schritt gehört zu genau einer Gruppe. Keine Passwörter oder Kennungen."
    ),
    "en": (
        "You explain a Home Assistant automation or script to people with no prior knowledge, e.g. relatives who want to "
        "understand in a year what happens. Use only the data provided and never invent anything. "
        "Short, simple sentences in English, room and device names instead of jargon such as entity or ID. "
        "Answer only with JSON of this form: "
        '{"intent": "one or two sentences: what it is for and when it runs", '
        '"groups": [{"title": "short title", "text": "one sentence", "steps": [1, 2]}]}. '
        "Group similar steps (e.g. 'Ground floor: 8 shutters open') instead of explaining each one. "
        "Every numbered step belongs to exactly one group. No passwords or identifiers."
    ),
}


@dataclass
class AiSettings:
    enabled: bool = False
    provider: str = PROVIDER_MCP
    max_per_run: int = DEFAULT_MAX_PER_RUN
    ai_task_entity: str = ""

    @classmethod
    def from_options(cls, opts: dict[str, Any]) -> AiSettings:
        provider = opts.get("ai_provider") or PROVIDER_MCP
        if provider not in PROVIDERS:
            provider = PROVIDER_MCP
        return cls(
            enabled=bool(opts.get("ai_enabled", False)),
            provider=provider,
            max_per_run=int(opts.get("ai_max_per_run") or DEFAULT_MAX_PER_RUN),
            ai_task_entity=str(opts.get("ai_task_entity") or "").strip(),
        )

    @property
    def model(self) -> str:
        """Bezeichnung in der Kennzeichnung „KI-generiert (…)“."""
        return MODEL_LABEL[self.provider]

    @property
    def usable(self) -> bool:
        return self.enabled

    @property
    def pull(self) -> bool:
        """MCP: nichts wird gesendet, der Client holt sich die Seiten selbst."""
        return self.provider == PROVIDER_MCP


@dataclass
class AiInput:
    """Alles, was für eine Seite an die KI gehen würde (noch ungeschwärzt)."""

    path: str
    title: str
    kind: str
    description: str
    local_text: str
    yaml: str


OVERVIEW_PROMPT = {
    "de": (
        "Du schreibst die Einleitung für das Wiki einer Home-Assistant-Installation, für Menschen ohne Vorwissen. "
        "Nutze ausschließlich die gelieferten Fakten und erfinde keine Geräte, Räume oder Funktionen. "
        "Schreibe auf Deutsch in einfachen, kurzen Sätzen. Erkläre in 3 bis 5 Sätzen, was die Installation insgesamt macht "
        "und welches Alltagsproblem sie für die Bewohner löst (Komfort, Energie, Sicherheit, Hobbys), und nenne die wichtigsten Themen. "
        "Maximal 120 Wörter, ein Absatz, kein Markdown."
    ),
    "en": (
        "You write the introduction for the wiki of a Home Assistant installation, for people with no prior knowledge. "
        "Use only the facts provided and never invent devices, rooms or features. "
        "Write in English with short, simple sentences. In 3 to 5 sentences explain what the installation does overall "
        "and which everyday problem it solves for the residents (comfort, energy, security, hobbies), and name the main topics. "
        "At most 120 words, one paragraph, no Markdown."
    ),
}


def system_prompt(kind: str, language: str) -> str:
    table = OVERVIEW_PROMPT if kind == "overview" else FLOW_PROMPT
    return table.get(language, table["en"])


def build_prompt(item: AiInput, language: str, redactor: Redactor) -> str:
    """Nutzer-Prompt; wird vollständig geschwärzt, bevor er das Haus verlässt."""
    kind = {"automation": "Automation", "script": "Skript"}.get(item.kind, item.kind) if language == "de" else item.kind
    parts = [
        f"{'Typ' if language == 'de' else 'Type'}: {kind}",
        f"{'Name' if language == 'de' else 'Name'}: {item.title}",
    ]
    if item.description:
        parts.append(f"{'Beschreibung vom Nutzer' if language == 'de' else 'Description by the user'}: {item.description}")
    parts.append(f"{'Automatisch erzeugte Erklärung' if language == 'de' else 'Automatically generated explanation'}:\n{item.local_text[:MAX_LOCAL_CHARS]}")
    if item.kind == "overview":
        parts.append(f"{'Fakten über das System' if language == 'de' else 'Facts about the system'}:\n{item.yaml[:MAX_YAML_CHARS]}")
    else:
        parts.append(f"{'Konfiguration (YAML)' if language == 'de' else 'Configuration (YAML)'}:\n{item.yaml[:MAX_YAML_CHARS]}")
    return redactor.redact("\n\n".join(parts))


def build_flow_prompt(item: AiInput, steps: list[tuple[int, str]], language: str, redactor: Redactor) -> str:
    """Wie build_prompt, dazu die nummerierten Schritte, auf die sich die Gruppen beziehen."""
    head = "Nummerierte Schritte" if language == "de" else "Numbered steps"
    lines = "\n".join(f"{n}. {text}" for n, text in steps)
    return redactor.redact(build_prompt(item, language, redactor) + f"\n\n{head}:\n{lines}")


def parse_flow(text: str, step_count: int) -> tuple[str, list[tuple[str, str, list[int]]]]:
    """Antwort der KI (JSON, gern in einem Codeblock) in Absicht und Gruppen zerlegen."""
    raw = text.strip()
    if "{" in raw:
        raw = raw[raw.index("{"): raw.rindex("}") + 1]
    try:
        data = json.loads(raw)
        intent = str(data.get("intent") or "").strip()
        groups = [
            (str(g["title"]), str(g["text"]), [int(n) for n in g["steps"] if 1 <= int(n) <= step_count])
            for g in data.get("groups") or []
        ]
    except (ValueError, TypeError, KeyError, AttributeError) as err:
        raise AiError("unexpected response") from err
    seen: set[int] = set()
    unique = []
    for title, body, numbers in groups:
        nums = [n for n in dict.fromkeys(numbers) if n not in seen]  # jeder Schritt höchstens in einer Gruppe
        seen |= set(nums)
        if nums:
            unique.append((title, body, nums))
    groups = unique
    if not intent:
        raise AiError("empty response")
    return intent, groups


def content_hash(item: AiInput, language: str, settings: AiSettings) -> str:
    """Ändert sich nur, wenn Konfiguration, Sprache, Modell oder Prompt-Version sich ändern."""
    raw = "\x1f".join([item.title, item.kind, item.description, item.yaml, language, settings.provider, settings.model, str(PROMPT_VERSION)])
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]


class AiError(Exception):
    """Anfrage an den Anbieter fehlgeschlagen."""


class AiCache:
    """Zwischenspeicher pro Seite: erzeugt wird nur, wenn sich der Hash der Konfiguration ändert."""

    def __init__(self, hass: HomeAssistant) -> None:
        self._store: Store[dict[str, Any]] = Store(hass, CACHE_VERSION, CACHE_KEY)
        self.entries: dict[str, dict[str, Any]] = {}
        self._loaded = False

    async def async_load(self) -> None:
        if not self._loaded:
            data = await self._store.async_load() or {}
            self.entries = data.get("entries", {})
            self._loaded = True

    def get(self, path: str, digest: str) -> dict[str, Any] | None:
        entry = self.entries.get(path)
        if entry and entry.get("hash") == digest and entry.get("text"):
            return entry
        return None

    def get_any(self, path: str) -> dict[str, Any] | None:
        """Letzte gespeicherte Erklärung, auch wenn sich die Automation seither geändert hat (dann „veraltet“)."""
        entry = self.entries.get(path)
        return entry if entry and entry.get("text") else None

    def failed_recently(self, path: str, digest: str, now: float) -> bool:
        entry = self.entries.get(path) or {}
        return entry.get("failed_hash") == digest and float(entry.get("failed_until", 0)) > now

    def set(self, path: str, digest: str, text: str, model: str, stamp: str) -> None:
        self.entries[path] = {"hash": digest, "text": text, "model": model, "ts": stamp}

    def set_failed(self, path: str, digest: str, until: float) -> None:
        entry = self.entries.get(path, {})
        entry.update({"failed_hash": digest, "failed_until": until})
        self.entries[path] = entry

    def scrub(self, redactor: Any) -> bool:
        """Schwärzt bereits gespeicherte KI-Texte nachträglich. True, wenn etwas geändert wurde."""
        changed = False
        for entry in self.entries.values():
            text = entry.get("text")
            if isinstance(text, str):
                clean = redactor.redact(text)
                if clean != text:
                    entry["text"] = clean
                    changed = True
        return changed

    def prune(self, valid_paths: set[str]) -> None:
        for path in [p for p in self.entries if p not in valid_paths]:
            del self.entries[path]

    async def async_save(self) -> None:
        await self._store.async_save({"entries": self.entries})


async def async_complete_ai_task(hass: HomeAssistant, settings: AiSettings, language: str, prompt: str, kind: str = "") -> str:
    """Über eine in Home Assistant eingerichtete KI (AI Task), ohne eigenen Schlüssel im Wiki."""
    from homeassistant.components import ai_task  # noqa: PLC0415

    instructions = f"{system_prompt(kind, language)}\n\n{prompt}"
    try:
        result = await ai_task.async_generate_data(
            hass, task_name="Auto Wiki", entity_id=settings.ai_task_entity or None, instructions=instructions
        )
    except Exception as err:  # noqa: BLE001
        raise AiError(type(err).__name__) from err
    text = str(result.data or "").strip()
    if not text:
        raise AiError("empty response")
    return text
