"""Einrichtungsassistent: Abschnitte der Notfallseite lesen und ersetzen (ohne HA-Abhängigkeit, testbar)."""

from __future__ import annotations

import re
from typing import Any

PLACEHOLDER_PREFIXES = ("Hier eintragen:", "Enter here:")
_HEADING = re.compile(r"^## +(.+?)[ \t]*$", re.MULTILINE)


def _spans(body: str) -> list[tuple[str, int, int]]:
    """(Überschrift, Start des Inhalts, Ende des Inhalts) je „## …“-Abschnitt."""
    marks = list(_HEADING.finditer(body))
    out = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(body)
        out.append((m.group(1), m.end(), end))
    return out


def is_placeholder(text: str) -> bool:
    return text.strip().startswith(PLACEHOLDER_PREFIXES) or not text.strip()


def template_questions(*templates: str) -> dict[str, str]:
    """Überschrift -> Frage (Platzhaltertext ohne „Hier eintragen:“) aus den Standardtexten der Notfallseite."""
    out = {}
    for tpl in templates:
        for heading, start, end in _spans(tpl):
            text = tpl[start:end].strip()
            for prefix in PLACEHOLDER_PREFIXES:
                if text.startswith(prefix):
                    out[heading] = text[len(prefix):].strip()
    return out


def emergency_sections(body: str, questions: dict[str, str]) -> list[dict[str, Any]]:
    """Abschnitte der Notfallseite für den Assistenten: Frage und bisherige Antwort (leer, solange Platzhalter)."""
    out = []
    for heading, start, end in _spans(body):
        text = body[start:end].strip()
        question = questions.get(heading)
        if question is None:
            if not is_placeholder(text) or not text:
                continue  # eigener Abschnitt des Nutzers: nicht im Assistenten
            question = text.split(":", 1)[1].strip()
        out.append({"heading": heading, "question": question, "answer": "" if is_placeholder(text) else text})
    return out


def apply_emergency_answers(body: str, answers: dict[str, str], questions: dict[str, str], prefix: str = PLACEHOLDER_PREFIXES[0]) -> str:
    """Ersetzt den Inhalt der genannten Abschnitte. Leere Antwort setzt den Platzhalter zurück. Nichts wird angehängt."""
    for heading, answer in answers.items():
        span = next((s for s in _spans(body) if s[0] == heading), None)
        if span is None:
            continue
        answer = answer.strip()
        if not answer:
            current = body[span[1]:span[2]].strip()
            if is_placeholder(current):
                continue
            question = questions.get(heading)
            if question is None:
                continue
            answer = f"{prefix} {question}"
        tail = "\n" if span[2] == len(body) else "\n\n"
        body = body[: span[1]] + "\n\n" + answer + tail + body[span[2]:].lstrip("\n")
    return body


def progress(sections: list[dict[str, Any]], notes_missing: list[dict[str, str]], vision_filled: bool) -> dict[str, Any]:
    """Kurzer Stand für das Ende des Assistenten: was ist ausgefüllt, was fehlt noch."""
    return {
        "em_total": len(sections),
        "em_filled": sum(1 for s in sections if s["answer"]),
        "vision": vision_filled,
        "notes_missing": len(notes_missing),
        "notes_examples": notes_missing[:5],
    }
