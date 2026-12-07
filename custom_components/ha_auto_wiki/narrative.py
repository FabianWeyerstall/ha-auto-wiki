"""Erzählender Ablauf: aus Auslösern, Bedingungen und Aktionen zusammenhängende Sätze."""

from __future__ import annotations

import re
from typing import Any

from .explain import Explainer, as_list, get_actions, get_conditions, get_triggers

# de: Imperativ -> 3. Person Singular (Sonderfälle mit Umlaut/Stammwechsel)
DE_IRREGULAR = {"fahre": "fährt", "führe": "führt", "laufe": "läuft", "halte": "hält", "nehme": "nimmt", "gebe": "gibt", "lese": "liest", "spreche": "spricht"}


def third_person(text: str, language: str) -> str:
    """„schalte X ein“ -> „schaltet X ein“ (de) bzw. „turn on X“ -> „turns on X“ (en)."""
    match = re.match(r"^([A-Za-zÄÖÜäöüß]+)(.*)$", text, re.S)
    if not match:
        return text
    word, rest = match.groups()
    if language == "de":
        if word in DE_IRREGULAR:
            return DE_IRREGULAR[word] + rest
        if not word.endswith("e") or word[0].isupper():
            return text
        stem = word[:-1]
        ending = "et" if re.search(r"(d|t|[bcdfgkpt]n|[bcdfgkpt]m|ffn|chn|gn)$", stem) else "t"
        return stem + ending + rest
    if word[0].isupper():
        return text
    if word.endswith(("s", "sh", "ch", "x", "z")):
        return word + "es" + rest
    if word.endswith("y") and word[-2:-1] not in "aeiou":
        return word[:-1] + "ies" + rest
    return word + "s" + rest


class Narrator:
    def __init__(self, ex: Explainer, kind: str = "automation") -> None:
        self.ex = ex
        self.t = ex.t
        self.de = ex.t.language == "de"
        self.pronoun = ("es" if kind == "script" else "sie") if self.de else "it"

    def subj(self, clause: str) -> str:
        """„schaltet X ein“ -> „schaltet sie X ein“ (de) / „it turns on X“ (en)."""
        if not self.de:
            return f"{self.pronoun} {clause}"
        match = re.match(r"^([^\s:,]+)([:,]?)(.*)$", clause, re.S)
        return f"{match.group(1)} {self.pronoun}{match.group(2)}{match.group(3)}" if match else clause

    def p3(self, text: str) -> str:
        return third_person(text, self.t.language)

    # ---------------------------------------------------------------- Schritte
    def clauses(self, steps: Any) -> list[str]:
        """Eine Liste Nebensatz-ähnlicher Bausteine in der 3. Person."""
        out: list[str] = []
        for step, text in self.ex.iter_groups(steps):
            out.append(self.p3(text) if text is not None else self.clause(step))
        return [c for c in out if c]

    def join_clauses(self, items: list[str]) -> str:
        if not items:
            return "—"
        glue = ", danach " if self.de else ", then "
        return glue.join(self.subj(i) for i in items)

    def clause(self, step: Any) -> str:
        t, ex = self.t, self.ex
        if not isinstance(step, dict):
            return ""
        suffix = t("a_disabled") if step.get("enabled") is False else ""
        if "delay" in step:
            return t("n_delay", duration=ex.duration(step["delay"])) + suffix
        if "wait_template" in step:
            human = ex.template_text(step["wait_template"])
            what = human or f"`{step['wait_template']}`".replace("\n", " ")[:90]
            return t("n_wait_until", what=what, timeout=ex._timeout(step)) + suffix
        if "wait_for_trigger" in step:
            what = "; ".join(ex.trigger(x) for x in as_list(step["wait_for_trigger"]))
            return t("n_wait_event", what=what, timeout=ex._timeout(step)) + suffix
        if "condition" in step:
            return t("n_only_if", cond=ex.condition(step)) + suffix
        if "choose" in step:
            parts = []
            for option in as_list(step["choose"]):
                if not isinstance(option, dict):
                    continue
                cond = ex.conditions_text(option.get("conditions", option.get("condition")))
                parts.append(t("n_case", cond=cond, then=self.join_clauses(self.clauses(option.get("sequence")))))
            if step.get("default"):
                parts.append(t("n_otherwise", then=self.join_clauses(self.clauses(step["default"]))))
            return t("n_choose", cases="; ".join(parts)) + suffix
        if "if" in step:
            text = t("n_if", cond=ex.conditions_text(step["if"]), then=self.join_clauses(self.clauses(step.get("then"))))
            if step.get("else"):
                text += t("n_else", then=self.join_clauses(self.clauses(step["else"])))
            return text + suffix
        if "repeat" in step:
            rep = step["repeat"] or {}
            inner = self.join_clauses(self.clauses(rep.get("sequence")))
            if "count" in rep:
                return t("n_repeat_count", count=ex.value(rep["count"]), inner=inner) + suffix
            if "while" in rep:
                return t("n_repeat_while", cond=ex.conditions_text(rep["while"]), inner=inner) + suffix
            if "until" in rep:
                return t("n_repeat_until", cond=ex.conditions_text(rep["until"]), inner=inner) + suffix
            return t("n_repeat_each", inner=inner) + suffix
        if "parallel" in step:
            return t("n_parallel", inner=self.join_clauses(self.clauses(step["parallel"]))) + suffix
        if "sequence" in step:
            return self.join_clauses(self.clauses(step["sequence"]))
        lines = ex.action(step, 0)
        return self.p3(lines[0][1]) if lines else ""

    # ------------------------------------------------------------- Gesamttext
    FLOW_KEYS = ("choose", "if", "repeat", "parallel", "wait_template", "wait_for_trigger", "sequence")

    def flow(self, config: dict[str, Any], kind: str) -> list[str]:
        """Nur der Ablauf – und nur, wenn er mehr zeigt als die Liste „Was passiert dann?“.

        Start und Bedingungen stehen schon unter „Wann läuft sie?“ und werden hier nicht wiederholt.
        """
        steps = get_actions(config)
        structured = any(isinstance(s, dict) and any(k in s for k in self.FLOW_KEYS) for s in steps)
        if not structured and len(steps) < 4:
            return []
        paragraphs = self.narrate(config, kind)
        skip = 0
        if kind == "automation":
            skip = (1 if get_triggers(config) else 0) + (1 if get_conditions(config) else 0)
        return paragraphs[skip:]

    def narrate(self, config: dict[str, Any], kind: str) -> list[str]:
        """Absätze: Start, Einschränkungen, Ablauf."""
        t, ex = self.t, self.ex
        paragraphs: list[str] = []
        if kind == "automation":
            trig = [_plain_ids(ex.trigger(x), self.de) for x in get_triggers(config)]
            if len(trig) == 1:
                paragraphs.append(t("n_starts_one", trigger=_lead(trig[0], self.de)))
            elif trig:
                paragraphs.append(t("n_starts_many", n=len(trig), triggers="; ".join(trig)))
            conds = [ex.condition(x) for x in get_conditions(config)]
            if len(conds) == 1:
                paragraphs.append(t("n_cond_one", cond=conds[0]))
            elif conds:
                paragraphs.append(t("n_cond_many", conds="; ".join(conds)))
        clauses = self.clauses(get_actions(config))
        if not clauses:
            return paragraphs
        sentences = []
        for i, clause in enumerate(clauses):
            clause = self.subj(clause)
            if len(clauses) == 1:
                key = "n_then_only"
            elif i == 0:
                key = "n_first"
            elif i == len(clauses) - 1 and len(clauses) > 2:
                key = "n_last"
            else:
                key = "n_next"
            sentences.append(t(key, clause=clause))
        paragraphs.append(" ".join(s if s.endswith((".", "!", "?")) else s + "." for s in sentences))
        return paragraphs


def _lead(trigger: str, de: bool) -> str:
    """Wenn der Auslöser schon mit „wenn“ beginnt, passt er hinter „startet“ mit Komma (nur de)."""
    return ", " + trigger if de and trigger.startswith("wenn ") else " " + trigger


def _plain_ids(text: str, de: bool) -> str:
    return re.sub(r" \[(?:Kennung|id): ([^\]]+)\]", (r" (Auslöser „\1“)" if de else r" (trigger “\1”)"), text)
