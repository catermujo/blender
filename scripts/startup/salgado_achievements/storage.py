"""JSON persistence for unlocked achievements in Blender's user config folder."""

from __future__ import annotations

import datetime
import json
import os
import bpy

_FILENAME = "salgado_achievements.json"
_cache: dict[str, str] | None = None


def _storage_path() -> str:
    config_dir = bpy.utils.user_resource("CONFIG", create=True)
    return os.path.join(config_dir, _FILENAME)


def load_unlocked() -> dict[str, str]:
    global _cache
    if _cache is not None:
        return _cache

    path = _storage_path()
    if not os.path.exists(path):
        _cache = {}
        return _cache

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        unlocked = data.get("unlocked", {})
        if isinstance(unlocked, dict):
            _cache = {str(k): str(v) for k, v in unlocked.items()}
        else:
            _cache = {}
    except Exception:
        _cache = {}
    return _cache


def save_unlocked() -> None:
    unlocked = load_unlocked()
    path = _storage_path()
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"version": 1, "unlocked": unlocked}, f, indent=2, sort_keys=True)
    except Exception:
        pass


def is_unlocked(achievement_id: str) -> bool:
    return achievement_id in load_unlocked()


def mark_unlocked(achievement_id: str) -> bool:
    """Mark an achievement unlocked. Returns True only if it was newly unlocked."""
    unlocked = load_unlocked()
    if achievement_id in unlocked:
        return False
    unlocked[achievement_id] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    save_unlocked()
    return True


def reset_all() -> None:
    global _cache
    _cache = {}
    save_unlocked()
