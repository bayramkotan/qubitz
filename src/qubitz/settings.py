"""Tiny JSON settings store (Qt-free) — read once, written only on change."""
from __future__ import annotations

import json
import locale
import os
import sys
from pathlib import Path


def config_dir() -> Path:
    if sys.platform.startswith("win"):
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return base / "qubitz"


def settings_path() -> Path:
    return config_dir() / "settings.json"


def _system_language() -> str:
    for var in ("LC_ALL", "LC_MESSAGES", "LANG"):
        val = os.environ.get(var, "")
        if val:
            return "tr" if val.lower().startswith("tr") else "en"
    try:
        loc = locale.getlocale()[0] or ""
    except ValueError:
        loc = ""
    return "tr" if loc.lower().startswith(("tr", "turkish")) else "en"


_cache: dict | None = None


def load() -> dict:
    global _cache
    if _cache is None:
        try:
            _cache = json.loads(settings_path().read_text(encoding="utf-8"))
        except (OSError, ValueError):
            _cache = {}
    return _cache


def get(key: str, default=None):
    if key == "language" and "language" not in load():
        return _system_language()
    return load().get(key, default)


def set(key: str, value) -> None:  # noqa: A001 - mirrors dict API
    data = load()
    if data.get(key) == value:
        return
    data[key] = value
    try:
        settings_path().parent.mkdir(parents=True, exist_ok=True)
        settings_path().write_text(json.dumps(data, indent=2, ensure_ascii=False),
                                   encoding="utf-8")
    except OSError:
        pass
