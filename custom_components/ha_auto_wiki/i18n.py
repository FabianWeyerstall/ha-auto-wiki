"""Textbausteine für das Wiki (Deutsch / Englisch).

Die Texte selbst stehen in ``texts_de.py`` und ``texts_en.py``.
Bewusst ohne Home-Assistant-Imports, damit die Logik ohne HA testbar bleibt.
"""

from __future__ import annotations

from typing import Any

from .texts_de import TEXTS as _DE
from .texts_en import TEXTS as _EN

TEXTS: dict[str, dict[str, str]] = {"de": _DE, "en": _EN}


class Translator:
    """Kleiner Helfer: ``t("key", name=...)``."""

    def __init__(self, language: str) -> None:
        self.language = language if language in TEXTS else "en"
        self._texts = TEXTS[self.language]

    def __call__(self, key: str, **kwargs: Any) -> str:
        text = self._texts.get(key) or TEXTS["en"].get(key) or key
        if kwargs:
            try:
                return text.format(**kwargs)
            except (KeyError, IndexError, ValueError):
                return text
        return text

    def has(self, key: str) -> bool:
        return key in self._texts

    def state(self, value: str) -> str:
        mapping = dict(item.split(":", 1) for item in self("states").split(",") if ":" in item)
        return mapping.get(value, value)

    def weekday(self, short: str) -> str:
        mapping = dict(item.split(":") for item in self("weekdays").split(","))
        return mapping.get(short, short)
