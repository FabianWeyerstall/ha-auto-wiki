"""Sicherung/Export des Wikis als ZIP (Markdown-Dateien, immer mit Schwärzung)."""

from __future__ import annotations

import io
import os
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Callable

EXPORT_DIR = "ha_auto_wiki_exports"
KEEP = 5


def build_zip(base_dir: str, redact: Callable[[str], str]) -> bytes:
    """Alle ``.md``-Dateien des Wikis (inkl. ``custom/`` und ``_verwaist/``) in ein ZIP, erneut geschwärzt."""
    base = Path(base_dir)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(base.rglob("*.md")):
            if path.is_symlink() or not path.is_file():
                continue
            rel = path.relative_to(base).as_posix()
            zf.writestr(rel, redact(path.read_text(encoding="utf-8")))
    return buf.getvalue()


def write_export(config_dir: str, base_dir: str, redact: Callable[[str], str], target_dir: str | None = None, keep: int = KEEP) -> str:
    """ZIP nach ``<config>/ha_auto_wiki_exports/wiki-<Datum>.zip`` (oder ``target_dir``) schreiben, die letzten ``keep`` behalten."""
    target_dir_path = Path(target_dir) if target_dir else Path(config_dir) / EXPORT_DIR
    target_dir = target_dir_path
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / f"wiki-{datetime.now().strftime('%Y-%m-%d_%H%M%S')}.zip"
    data = build_zip(base_dir, redact)
    tmp = target.with_suffix(".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, target)
    for old in sorted(target_dir.glob("wiki-*.zip"))[:-keep]:
        old.unlink()
    return str(target)
