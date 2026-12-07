"""Schwärzer: entfernt Geheimnisse aus Text, bevor er auf die Platte oder zu einer KI geht.

Was erkannt wird (Restrisiko siehe README):

* alle Werte aus ``secrets.yaml`` (auch verschachtelte), samt URL-, JSON- und Markdown-kodierter Formen
* Werte hinter empfindlichen Schlüsselnamen (Passwort, Token, API-Key, Webhook-ID, Authorization, PSK, PIN, Code,
  Seriennummer, MAC …), in YAML, JSON, Inline-Schreibweise und Markdown, auch mehrzeilige Blöcke (``|``, ``>``)
* Zugangsdaten in URLs (``user:pass@``), Token in Query-Parametern, ``/api/webhook/<id>``
* ``Bearer``/``Basic``/``Token``-Header, JWTs, bekannte Schlüsselpräfixe, lange Token-ähnliche Zeichenketten, MAC-Adressen
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import quote, quote_plus

REDACTED = "***"

# Teile eines Schlüsselnamens (ohne Trennzeichen, kleingeschrieben), die ihn empfindlich machen
SENSITIVE_SUBSTRINGS = (
    "password", "passwd", "passphrase", "passwort", "token", "secret", "apikey", "privatekey", "accesskey",
    "encryptionkey", "webhookid", "authorization", "credential", "cookie", "signature", "bearer", "otapassword",
)
# ganze Schlüsselnamen (oder Namensteile, getrennt durch _ . -), die für sich genommen empfindlich sind
SENSITIVE_PARTS = {
    "pass", "pwd", "pw", "psk", "auth", "pin", "pincode", "code", "serial", "serialnumber", "mac", "macaddress", "imei", "imsi",
}

KV_RE = re.compile(r"""(?P<key>[A-Za-z][A-Za-z0-9_.\-]*)(?P<mid>["'`*]*[ \t]*[:=][ \t]*["'`*]*)""")
BLOCK_RE = re.compile(r"^[|>][+-]?\d*\s*$")
USERINFO_RE = re.compile(r"(?i)\b([a-z][a-z0-9+.\-]*://)[^/\s:@\"']+:[^@\s/\"']+@")
QUERY_RE = re.compile(
    r"(?i)([?&;](?:[\w.\-]*(?:token|key|secret|pass|passwd|password|pwd|auth|sig|signature|code)[\w.\-]*)=)[^&\s\"')\]>]+"
)
WEBHOOK_PATH_RE = re.compile(r"(?i)(/api/webhook/)[^\s\"'?#)\]>]+")
BEARER_RE = re.compile(r"(?i)\b(Bearer|Basic|Token)([ \t]+)[A-Za-z0-9._~+/=\-]{8,}")
JWT_RE = re.compile(r"\beyJ[A-Za-z0-9_\-]{5,}\.[A-Za-z0-9_\-]{5,}\.[A-Za-z0-9_\-]{5,}")
PREFIXED_RE = re.compile(r"\b(?:sk-[A-Za-z0-9_\-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9\-]{10,})")
MAC_RE = re.compile(r"\b[0-9A-Fa-f]{2}(?:[:\-][0-9A-Fa-f]{2}){5}\b")
LONG_RE = re.compile(r"(?<![A-Za-z0-9_\-])[A-Za-z0-9_\-]{40,}(?![A-Za-z0-9_\-])")


def _is_sensitive_key(key: str) -> bool:
    low = key.lower()
    collapsed = re.sub(r"[^a-z0-9]", "", low)
    if any(word in collapsed for word in SENSITIVE_SUBSTRINGS):
        return True
    parts = re.split(r"[_.\-]", low)
    if len(parts) > 1 and parts[-1] == "key":  # ssid_key, wifi_key, signing_key …
        return True
    return any(p in SENSITIVE_PARTS for p in parts) or collapsed in SENSITIVE_PARTS


def _long_token(match: re.Match[str]) -> str:
    token = match.group(0)
    has_digit = any(c.isdigit() for c in token)
    has_upper = any(c.isupper() for c in token)
    is_hex = re.fullmatch(r"[0-9a-fA-F]+", token) is not None
    if has_digit and (has_upper or is_hex):
        return REDACTED
    return token


def is_blind_safe(value: str) -> bool:
    """Darf dieser Wert überall im Text ersetzt werden? Nein bei kurzen reinen Wörtern/Zahlen (zu viele Fehltreffer)."""
    if len(value) >= 8:
        return True
    has_alpha = any(c.isalpha() for c in value)
    has_digit = any(c.isdigit() for c in value)
    has_other = any(not c.isalnum() for c in value)
    return (has_alpha and has_digit) or has_other


def secret_variants(value: str) -> set[str]:
    """Formen, in denen ein Geheimnis im Text auftauchen kann (kodiert, JSON-escaped, Markdown-escaped)."""
    forms = {value, quote(value, safe=""), quote_plus(value), json.dumps(value)[1:-1], value.replace("|", "\\|")}
    forms.add(re.sub(r"([\\`*_{}\[\]<>#+!|~])", r"\\\1", value))
    forms.add(" ".join(value.split()))
    return {f for f in forms if len(f) >= 4}


def _scan_line(line: str) -> tuple[str, bool]:
    """Ersetzt Werte hinter empfindlichen Schlüsseln. Zweiter Rückgabewert: danach folgt ein Block (``|``/``>``)."""
    out: list[str] = []
    pos = 0
    block = False
    stripped_indent = len(line) - len(line.lstrip(" -\t"))
    for m in KV_RE.finditer(line):
        if m.start() < pos or not _is_sensitive_key(m.group("key")):
            continue
        start = m.end()
        rest = line[start:]
        at_line_start = m.start() <= stripped_indent  # YAML-Zeile „schlüssel: wert“: Wert bis Zeilenende
        if not rest.strip():
            continue  # Wert folgt auf den nächsten Zeilen (Mapping): dort greifen die eigenen Schlüssel
        if BLOCK_RE.match(rest.strip()):
            out.append(line[pos:start] + rest.strip() + " " + REDACTED)
            pos = len(line)
            block = True
            break
        if at_line_start or m.group("mid").strip(" \t") in ("**", "`") or "*" in m.group("mid"):
            end = len(line)
        elif rest[0] in "\"'":
            q = rest[0]
            close = rest.find(q, 1)
            while close > 0 and rest[close - 1] == "\\":
                close = rest.find(q, close + 1)
            end = start + (close + 1 if close > 0 else len(rest))
        else:
            cut = re.search(r"[,}\]\n]", rest)
            end = start + (cut.start() if cut else len(rest))
        out.append(line[pos:start] + REDACTED)
        pos = end
    out.append(line[pos:])
    return "".join(out), block


@dataclass
class Redactor:
    secret_values: set[str] = field(default_factory=set)
    _forms: list[str] | None = field(default=None, init=False, repr=False, compare=False)

    def _known(self, text: str) -> str:
        # Kurze, einfache Werte (home, 1883, admin) würden überall im Text Wörter und Zahlen zerstören: sie werden nur
        # in empfindlichem Zusammenhang (Schlüsselname, URL-Zugangsdaten …) geschwärzt, nicht blind ersetzt.
        if self._forms is None:
            self._forms = sorted({f for s in self.secret_values if is_blind_safe(s) for f in secret_variants(s)}, key=len, reverse=True)
        for form in self._forms:
            if form in text:
                text = text.replace(form, REDACTED)
        return text

    def redact(self, text: str) -> str:
        if not text:
            return text
        text = self._known(text)
        lines: list[str] = []
        block_indent: int | None = None
        for line in text.split("\n"):
            if block_indent is not None:
                indent = len(line) - len(line.lstrip(" "))
                if not line.strip() or indent > block_indent:
                    continue  # Inhalt des mehrzeiligen Geheimnisses verwerfen
                block_indent = None
            new, block = _scan_line(line)
            if block:
                block_indent = len(line) - len(line.lstrip(" "))
            lines.append(new)
        text = "\n".join(lines)
        text = USERINFO_RE.sub(lambda m: m.group(1) + REDACTED + "@", text)
        text = QUERY_RE.sub(lambda m: m.group(1) + REDACTED, text)
        text = WEBHOOK_PATH_RE.sub(lambda m: m.group(1) + REDACTED, text)
        text = BEARER_RE.sub(lambda m: m.group(1) + m.group(2) + REDACTED, text)
        text = JWT_RE.sub(REDACTED, text)
        text = PREFIXED_RE.sub(REDACTED, text)
        text = MAC_RE.sub(REDACTED, text)
        text = LONG_RE.sub(_long_token, text)
        return self._known(text)

    def redact_obj(self, obj: Any) -> Any:
        if isinstance(obj, str):
            return self.redact(obj)
        if isinstance(obj, list):
            return [self.redact_obj(v) for v in obj]
        if isinstance(obj, dict):
            return {k: self.redact_obj(v) for k, v in obj.items()}
        return obj
