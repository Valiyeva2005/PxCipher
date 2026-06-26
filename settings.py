"""
PxCipher - Settings Module
Persists and manages user-configurable preferences.
"""

import json
import os
from typing import Any, Dict

SETTINGS_FILE = os.path.join(os.path.dirname(__file__), ".pxcipher_settings.json")

DEFAULTS: Dict[str, Any] = {
    "theme":            "classic",
    "show_banner":      True,
    "show_timestamps":  True,
    "auto_save_history": True,
    "auto_save_keys":   True,
    "accent_color":     "",        # empty = use theme default
    "default_cipher":   "caesar",
}


class Settings:
    """Load, access, mutate, and persist PxCipher settings."""

    def __init__(self) -> None:
        self._data: Dict[str, Any] = dict(DEFAULTS)
        self._load()

    # ── Persistence ───────────────────────────────────────────────────────

    def _load(self) -> None:
        """Load settings from disk, falling back to defaults for missing keys."""
        if not os.path.exists(SETTINGS_FILE):
            return
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
            for key, default in DEFAULTS.items():
                self._data[key] = saved.get(key, default)
        except (OSError, json.JSONDecodeError):
            pass

    def save(self) -> bool:
        """Persist current settings to disk. Returns True on success."""
        try:
            with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(self._data, f, indent=2)
            return True
        except OSError:
            return False

    def reset(self) -> None:
        """Reset all settings to factory defaults."""
        self._data = dict(DEFAULTS)
        self.save()

    # ── Access ────────────────────────────────────────────────────────────

    def get(self, key: str, fallback: Any = None) -> Any:
        return self._data.get(key, fallback)

    def set(self, key: str, value: Any) -> bool:
        """
        Update a setting value and persist.

        Returns False if the key is not a recognised setting.
        """
        if key not in DEFAULTS:
            return False
        # Type coercion for booleans passed as strings
        if isinstance(DEFAULTS[key], bool) and isinstance(value, str):
            value = value.lower() in ("true", "1", "yes", "on")
        self._data[key] = value
        self.save()
        return True

    def all(self) -> Dict[str, Any]:
        """Return a copy of all current settings."""
        return dict(self._data)

    # ── Convenience properties ────────────────────────────────────────────

    @property
    def theme(self) -> str:
        return str(self._data["theme"])

    @property
    def show_banner(self) -> bool:
        return bool(self._data["show_banner"])

    @property
    def show_timestamps(self) -> bool:
        return bool(self._data["show_timestamps"])

    @property
    def auto_save_history(self) -> bool:
        return bool(self._data["auto_save_history"])

    @property
    def auto_save_keys(self) -> bool:
        return bool(self._data["auto_save_keys"])
