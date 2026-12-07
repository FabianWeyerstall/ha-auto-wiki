"""Übersetzt Auslöser, Bedingungen und Aktionen in Klartext.

Deterministisch, ohne LLM. Unterstützt die alte (``platform:``/``service:``)
und die neue Syntax (``trigger:``/``action:``, ``triggers:``/``actions:``).
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from .i18n import Translator

Line = tuple[int, str]  # (Einrückungstiefe, Text)
NameFn = Callable[[str], str]

TEMPLATE_MAX = 80


def as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def get_triggers(config: dict[str, Any]) -> list[Any]:
    return as_list(config.get("triggers", config.get("trigger")))


def get_conditions(config: dict[str, Any]) -> list[Any]:
    return as_list(config.get("conditions", config.get("condition")))


def get_actions(config: dict[str, Any]) -> list[Any]:
    """Aktionen einer Automation oder die ``sequence`` eines Skripts."""
    if "sequence" in config and "actions" not in config and "action" not in config:
        return as_list(config.get("sequence"))
    return as_list(config.get("actions", config.get("action")))


def short_template(value: Any) -> str:
    text = " ".join(str(value).split())
    if len(text) > TEMPLATE_MAX:
        text = text[: TEMPLATE_MAX - 1] + "…"
    return text.replace("`", "'")


def is_template(value: Any) -> bool:
    return isinstance(value, str) and ("{{" in value or "{%" in value)


class Explainer:
    """Erzeugt Klartext für eine Sprache und eine Namensauflösung."""

    def __init__(self, translator: Translator, name_fn: NameFn) -> None:
        self.t = translator
        self._name = name_fn

    # ------------------------------------------------------------------ Hilfen
    def ent(self, entity_id: Any) -> str:
        if is_template(entity_id):
            return f"`{short_template(entity_id)}`"
        return f"**{self._name(str(entity_id))}**"

    def join(self, items: list[str], word: str = "and") -> str:
        items = [i for i in items if i]
        if not items:
            return "—"
        if len(items) == 1:
            return items[0]
        return f"{', '.join(items[:-1])} {self.t(word)} {items[-1]}"

    def ents(self, value: Any, word: str = "or") -> str:
        return self.join([self.ent(e) for e in as_list(value)], word)

    def value(self, value: Any) -> str:
        if is_template(value):
            return f"`{short_template(value)}`"
        if isinstance(value, list):
            return self.join([str(v) for v in value], "or")
        if value is None:
            return "—"
        return str(value)

    def threshold(self, value: Any) -> str:
        """``above``/``below`` können Zahlen oder Entitäten (Helfer) sein."""
        if isinstance(value, str) and "." in value and not _is_number(value):
            return self.ent(value)
        return self.value(value)

    def duration(self, value: Any) -> str:
        if value is None:
            return "—"
        if is_template(value):
            return f"`{short_template(value)}`"
        seconds: float | None = None
        if isinstance(value, (int, float)):
            seconds = float(value)
        elif isinstance(value, dict):
            units = ("days", "hours", "minutes", "seconds", "milliseconds")
            if any(not _is_number(v) for v in value.values() if v is not None):
                # Teile sind Templates/Helfer: nicht rechnen, sondern lesbar auflisten
                labels = {"days": "d", "hours": "h", "minutes": "min", "seconds": "s", "milliseconds": "ms"}
                return " ".join(
                    f"{self.value(value[u])} {labels[u]}" for u in units if value.get(u) not in (None, 0, "0")
                ) or "—"
            seconds = (
                float(value.get("days", 0)) * 86400
                + float(value.get("hours", 0)) * 3600
                + float(value.get("minutes", 0)) * 60
                + float(value.get("seconds", 0))
                + float(value.get("milliseconds", 0)) / 1000
            )
        elif isinstance(value, str):
            parts = value.split(":")
            try:
                nums = [float(p) for p in parts]
            except ValueError:
                return f"`{short_template(value)}`" if is_template(value) else value
            while len(nums) < 3:
                nums.append(0.0) if len(parts) > 1 else nums.insert(0, 0.0)
            seconds = nums[0] * 3600 + nums[1] * 60 + nums[2]
        if seconds is None:
            return str(value)
        hours, rest = divmod(int(round(seconds)), 3600)
        minutes, secs = divmod(rest, 60)
        out = []
        if hours:
            out.append(self.t("dur_h", n=hours))
        if minutes:
            out.append(self.t("dur_m", n=minutes))
        if secs or not out:
            out.append(self.t("dur_s", n=secs))
        return " ".join(out)

    def targets(self, step: dict[str, Any]) -> str:
        """Ziele aus ``target``, ``entity_id`` oder ``data.entity_id``."""
        found: list[str] = []
        sources = [step.get("target") or {}, step.get("data") or {}, step]
        for src in sources:
            if not isinstance(src, dict):
                continue
            for eid in as_list(src.get("entity_id")):
                text = self.ent(eid)
                if text not in found:
                    found.append(text)
            for key in ("area_id", "device_id", "label_id", "floor_id"):
                for val in as_list(src.get(key)):
                    text = f"{key.removesuffix('_id')} `{val}`"
                    if text not in found:
                        found.append(text)
        return self.join(found, "and") if found else ""

    # --------------------------------------------------------------- Auslöser
    def trigger(self, trig: Any) -> str:
        t = self.t
        if not isinstance(trig, dict):
            return t("t_generic", platform=str(trig))
        platform = trig.get("trigger", trig.get("platform", "?"))
        entity = self.ents(trig.get("entity_id"))
        text: str
        if platform == "state":
            to, from_ = trig.get("to"), trig.get("from")
            if trig.get("attribute"):
                text = t("t_state_attr", attribute=trig["attribute"], entity=entity)
            elif to is not None and from_ is not None:
                text = t("t_state_from_to", entity=entity, from_=self.value(from_), to=self.value(to))
            elif to is not None:
                text = t("t_state_to", entity=entity, to=self.value(to))
            elif from_ is not None:
                text = t("t_state_from", entity=entity, from_=self.value(from_))
            else:
                text = t("t_state_any", entity=entity)
        elif platform == "numeric_state":
            above, below = trig.get("above"), trig.get("below")
            if trig.get("attribute"):
                entity = f"{entity} ({trig['attribute']})"
            if above is not None and below is not None:
                text = t("t_numeric_above_below", entity=entity, above=self.threshold(above), below=self.threshold(below))
            elif above is not None:
                text = t("t_numeric_above", entity=entity, above=self.threshold(above))
            else:
                text = t("t_numeric_below", entity=entity, below=self.threshold(below))
        elif platform == "time":
            ats = [self.ent(a) if isinstance(a, str) and "." in a else str(a) for a in as_list(trig.get("at"))]
            text = t("t_time", at=self.join(ats, "and"))
        elif platform == "time_pattern":
            pattern = ", ".join(f"{k}={trig[k]}" for k in ("hours", "minutes", "seconds") if k in trig)
            text = t("t_time_pattern", pattern=pattern)
        elif platform == "sun":
            text = t("t_sun_sunset") if trig.get("event") == "sunset" else t("t_sun_sunrise")
            if trig.get("offset"):
                text += t("t_sun_offset", offset=trig["offset"])
        elif platform == "event":
            text = t("t_event", event=trig.get("event_type", "?"))
        elif platform == "zone":
            key = "t_zone_leave" if trig.get("event") == "leave" else "t_zone_enter"
            text = t(key, entity=entity, zone=self.ent(trig.get("zone", "?")))
        elif platform == "homeassistant":
            text = t("t_ha_shutdown") if trig.get("event") == "shutdown" else t("t_ha_start")
        elif platform == "template":
            text = t("t_template", template=short_template(trig.get("value_template", "")))
        elif platform == "mqtt":
            text = t("t_mqtt", topic=trig.get("topic", "?"))
        elif platform == "webhook":
            text = t("t_webhook")  # webhook_id bewusst nicht ausgeben (geheim)
        elif platform == "device":
            text = t("t_device", type=trig.get("type", "?"), device=self.ents(trig.get("entity_id")) if trig.get("entity_id") else f"`{trig.get('device_id', '?')}`")
        elif platform == "tag":
            text = t("t_tag")
        elif platform == "calendar":
            text = t("t_calendar", event=trig.get("event", "start"), entity=entity)
        elif platform == "conversation":
            text = t("t_conversation", command=self.join([f"„{c}“" for c in as_list(trig.get("command"))], "or"))
        else:
            text = t("t_generic", platform=platform)

        if trig.get("for") is not None:
            text += t("t_for", duration=self.duration(trig["for"]))
        if trig.get("id") not in (None, ""):
            text += t("t_with_id", id=trig["id"])
        if trig.get("enabled") is False:
            text += t("a_disabled")
        return text

    # ------------------------------------------------------------ Bedingungen
    def condition(self, cond: Any) -> str:
        t = self.t
        if isinstance(cond, str):  # Kurzschreibweise: Template-String
            return t("c_template", template=short_template(cond))
        if not isinstance(cond, dict):
            return t("c_generic", condition=str(cond))
        kind = cond.get("condition", "?")
        entity = self.ents(cond.get("entity_id"), "and")
        if kind == "state":
            text = t("c_state", entity=entity, state=self.value(cond.get("state")))
            if cond.get("for") is not None:
                text += t("t_for", duration=self.duration(cond["for"]))
        elif kind == "numeric_state":
            above, below = cond.get("above"), cond.get("below")
            if above is not None and below is not None:
                text = t("c_numeric_above_below", entity=entity, above=self.threshold(above), below=self.threshold(below))
            elif above is not None:
                text = t("c_numeric_above", entity=entity, above=self.threshold(above))
            else:
                text = t("c_numeric_below", entity=entity, below=self.threshold(below))
        elif kind == "time":
            after, before = cond.get("after"), cond.get("before")
            parts = []
            if after and before:
                parts.append(t("c_time_after_before", after=self._time_ref(after), before=self._time_ref(before)))
            elif after:
                parts.append(t("c_time_after", after=self._time_ref(after)))
            elif before:
                parts.append(t("c_time_before", before=self._time_ref(before)))
            if cond.get("weekday"):
                days = [self.t.weekday(d) for d in as_list(cond["weekday"])]
                parts.append(t("c_weekday", days=self.join(days, "or")))
            text = f" {t('and')} ".join(parts) or t("c_generic", condition="time")
        elif kind == "sun":
            what = []
            if cond.get("after"):
                what.append(t(f"c_sun_after_{cond['after']}"))
            if cond.get("before"):
                what.append(t(f"c_sun_before_{cond['before']}"))
            text = t("c_sun", what=self.join(what, "and"))
        elif kind == "template":
            text = t("c_template", template=short_template(cond.get("value_template", "")))
        elif kind == "trigger":
            text = t("c_trigger", id=self.join([str(i) for i in as_list(cond.get("id"))], "or"))
        elif kind == "zone":
            text = t("c_zone", entity=entity, zone=self.ents(cond.get("zone")))
        elif kind in ("and", "or", "not"):
            items = [self.condition(c) for c in as_list(cond.get("conditions"))]
            text = t(f"c_{kind}", items="; ".join(items))
        else:
            text = t("c_generic", condition=kind)
        if cond.get("enabled") is False:
            text += t("a_disabled")
        return text

    def conditions_text(self, conds: Any) -> str:
        return self.join([self.condition(c) for c in as_list(conds)], "and")

    def _time_ref(self, value: Any) -> str:
        if isinstance(value, str) and "." in value and not _is_number(value.replace(":", "")):
            return self.ent(value)
        return str(value)

    # --------------------------------------------------------------- Aktionen
    def actions(self, steps: Any, depth: int = 0) -> list[Line]:
        lines: list[Line] = []
        for step in as_list(steps):
            lines.extend(self.action(step, depth))
        return lines

    def action(self, step: Any, depth: int = 0) -> list[Line]:
        t = self.t
        if not isinstance(step, dict):
            return [(depth, t("a_generic", keys=str(step)))]
        suffix = t("a_disabled") if step.get("enabled") is False else ""
        service = step.get("action", step.get("service"))
        if isinstance(service, str) and "." in service:
            return [(depth, self.service_call(service, step) + suffix)]
        if "delay" in step:
            return [(depth, t("a_delay", duration=self.duration(step["delay"])) + suffix)]
        if "wait_template" in step:
            return [(depth, t("a_wait_template", template=short_template(step["wait_template"]), timeout=self._timeout(step)) + suffix)]
        if "wait_for_trigger" in step:
            what = "; ".join(self.trigger(tr) for tr in as_list(step["wait_for_trigger"]))
            return [(depth, t("a_wait_trigger", what=what, timeout=self._timeout(step)) + suffix)]
        if "condition" in step:
            return [(depth, t("a_condition", condition=self.condition(step)) + suffix)]
        if "choose" in step:
            lines = [(depth, t("a_choose") + suffix)]
            for n, option in enumerate(as_list(step["choose"]), start=1):
                if not isinstance(option, dict):
                    continue
                conds = option.get("conditions", option.get("condition"))
                lines.append((depth + 1, t("a_choose_option", n=n, conditions=self.conditions_text(conds))))
                lines.extend(self.actions(option.get("sequence"), depth + 2))
            if step.get("default"):
                lines.append((depth + 1, t("a_choose_default")))
                lines.extend(self.actions(step["default"], depth + 2))
            return lines
        if "if" in step:
            lines = [(depth, t("a_if", conditions=self.conditions_text(step["if"])) + suffix)]
            lines.append((depth + 1, t("a_then")))
            lines.extend(self.actions(step.get("then"), depth + 2))
            if step.get("else"):
                lines.append((depth + 1, t("a_else")))
                lines.extend(self.actions(step["else"], depth + 2))
            return lines
        if "repeat" in step:
            rep = step["repeat"] or {}
            if "count" in rep:
                head = t("a_repeat_count", count=self.value(rep["count"]))
            elif "while" in rep:
                head = t("a_repeat_while", conditions=self.conditions_text(rep["while"]))
            elif "until" in rep:
                head = t("a_repeat_until", conditions=self.conditions_text(rep["until"]))
            else:
                head = t("a_repeat_for_each")
            return [(depth, head + suffix), *self.actions(rep.get("sequence"), depth + 1)]
        if "parallel" in step:
            return [(depth, t("a_parallel") + suffix), *self.actions(step["parallel"], depth + 1)]
        if "sequence" in step:
            return [(depth, t("a_sequence") + suffix), *self.actions(step["sequence"], depth + 1)]
        if "scene" in step:
            return [(depth, t("a_scene", targets=self.ent(step["scene"])) + suffix)]
        if "event" in step:
            return [(depth, t("a_event", event=step["event"]) + suffix)]
        if "stop" in step:
            return [(depth, t("a_stop", reason=step["stop"]) + suffix)]
        if "variables" in step:
            names = ", ".join(str(k) for k in (step["variables"] or {}))
            return [(depth, t("a_variables", names=names) + suffix)]
        if "device_id" in step and "domain" in step:
            return [(depth, t("a_device", type=step.get("type", "?"), device=self.targets(step) or f"`{step['device_id']}`") + suffix)]
        keys = ", ".join(k for k in step if k not in ("alias", "enabled"))
        return [(depth, t("a_generic", keys=keys) + suffix)]

    def _timeout(self, step: dict[str, Any]) -> str:
        if step.get("timeout") is None:
            return ""
        return self.t("a_timeout", duration=self.duration(step["timeout"]))

    def service_call(self, service: str, step: dict[str, Any]) -> str:
        t = self.t
        domain, _, name = service.partition(".")
        data = step.get("data") or {}
        if not isinstance(data, dict):
            data = {}
        targets = self.targets(step)
        alias = step.get("alias")

        def done(text: str) -> str:
            return f"{alias}: {text}" if alias else text

        if domain == "script" and name not in ("turn_on", "turn_off", "toggle", "reload"):
            return done(t("a_script", targets=self.ent(service)))
        if domain == "script" and name == "turn_on":
            return done(t("a_script", targets=targets or "?"))
        if domain == "notify" or (domain == "persistent_notification" and name == "create"):
            message = data.get("message")
            msg = t("a_notify_message", message=short_template(message)) if message else ""
            return done(t("a_notify", service=service, message=msg))
        if domain == "tts":
            return done(t("a_tts", message=short_template(data.get("message", ""))))
        if name == "turn_on" and domain == "scene":
            return done(t("a_scene", targets=targets or "?"))
        if name == "turn_on" and domain == "light" and ("brightness_pct" in data or "brightness" in data):
            bright = data.get("brightness_pct")
            bright_text = f"{self.value(bright)} %" if bright is not None else self.value(data.get("brightness"))
            return done(t("a_light_on_brightness", targets=targets or "?", brightness=bright_text))
        if domain == "timer" and name == "start":
            dur = data.get("duration")
            return done(t("a_timer_start", targets=targets or "?", duration=f" ({self.duration(dur)})" if dur else ""))
        if domain == "timer" and name in ("cancel", "finish"):
            return done(t("a_timer_cancel", targets=targets or "?"))
        if name in ("turn_on", "turn_off", "toggle") and targets:
            return done(t(f"a_{name}", targets=targets))
        if domain == "climate" and name == "set_temperature":
            return done(t("a_set_temperature", targets=targets or "?", temperature=self.value(data.get("temperature", data.get("target_temp_high", "?")))))
        if domain == "climate" and name == "set_hvac_mode":
            return done(t("a_set_hvac", targets=targets or "?", mode=self.value(data.get("hvac_mode"))))
        if name in ("set_value", "set_datetime") and targets:
            value = data.get("value", data.get("datetime", data.get("time", data.get("date"))))
            return done(t("a_set_value", targets=targets, value=self.value(value)))
        if name == "select_option" and targets:
            return done(t("a_select_option", targets=targets, option=self.value(data.get("option"))))
        if domain == "cover" and name == "open_cover":
            return done(t("a_cover_open", targets=targets or "?"))
        if domain == "cover" and name == "close_cover":
            return done(t("a_cover_close", targets=targets or "?"))
        if domain == "media_player" and name in ("media_play", "play_media"):
            return done(t("a_media_play", targets=targets or "?"))
        target_text = t("a_target", targets=targets) if targets else ""
        return done(t("a_service", service=service, target=target_text))

    # ------------------------------------------------------------ Kurz gesagt
    def summary(self, config: dict[str, Any]) -> str:
        """Ein kompakter Satz: Wenn … (und …), dann …."""
        trig = [self.trigger(x) for x in get_triggers(config)]
        conds = [self.condition(x) for x in get_conditions(config)]
        acts = [text for depth, text in self.actions(get_actions(config)) if depth == 0]
        lang_de = self.t.language == "de"
        parts = []
        if trig:
            trig_text = self.join(trig[:3], "or") + (" …" if len(trig) > 3 else "")
            parts.append(trig_text[0].upper() + trig_text[1:])
        if conds:
            cond_text = self.join(conds[:2], "and") + (" …" if len(conds) > 2 else "")
            parts.append(("sofern " if lang_de else "provided that ") + cond_text)
        if acts:
            act_text = self.join([a.rstrip(":") for a in acts[:3]], "and") + (" …" if len(acts) > 3 else "")
            prefix = "dann: " if lang_de else "then: "
            parts.append(prefix + act_text if trig else act_text[0].upper() + act_text[1:])
        return (", ".join(parts) + ".") if parts else ""


def _is_number(value: Any) -> bool:
    if isinstance(value, bool):
        return False
    try:
        float(value)
    except (TypeError, ValueError):
        return False
    return True
