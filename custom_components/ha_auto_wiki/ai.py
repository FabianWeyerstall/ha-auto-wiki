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
PROMPT_VERSION = 2
MAX_YAML_CHARS = 6000
MAX_LOCAL_CHARS = 3500
RETRY_AFTER_SECONDS = 3600
DEFAULT_MAX_PER_RUN = 25

SYSTEM_PROMPT = {
    "de": (
        "Du erklärst Home-Assistant-Automationen und -Skripte für Menschen ohne Vorwissen. "
        "Nutze ausschließlich die gelieferten Daten und erfinde keine Geräte, Räume oder Funktionen. "
        "Schreibe auf Deutsch in einfachen, kurzen Sätzen, ohne Fachbegriffe oder mit kurzer Erklärung. "
        "Gib genau zwei kurze Absätze aus: (1) „Idee:“ Was will die Person damit erreichen und wann passiert es? "
        "(2) „Gut zu wissen:“ Besonderheiten, Stolperfallen oder Abhängigkeiten (z. B. Helfer, Wartezeiten, Modus). "
        "Maximal 120 Wörter, kein Markdown außer fettem „Idee:“ und „Gut zu wissen:“."
    ),
    "en": (
        "You explain Home Assistant automations and scripts to people with no prior knowledge. "
        "Use only the data provided and never invent devices, rooms or features. "
        "Write in English with short, simple sentences, avoiding jargon or explaining it briefly. "
        "Output exactly two short paragraphs: (1) “Idea:” what is the person trying to achieve and when does it happen? "
        "(2) “Good to know:” quirks, pitfalls or dependencies (e.g. helpers, delays, mode). "
        "At most 120 words, no Markdown except bold “Idea:” and “Good to know:”."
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
    table = OVERVIEW_PROMPT if kind == "overview" else SYSTEM_PROMPT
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
