"""
PxCipher - Wordlist Manager Module
Manages shift-key wordlists stored in the wordlists/ directory.
Supports viewing, adding, deleting, importing, and exporting keys.
"""

import os
from typing import List, Optional

WORDLISTS_DIR = os.path.join(os.path.dirname(__file__), "wordlists")

FILES = {
    "common":   os.path.join(WORDLISTS_DIR, "common.txt"),
    "advanced": os.path.join(WORDLISTS_DIR, "advanced.txt"),
    "custom":   os.path.join(WORDLISTS_DIR, "custom.txt"),
}


def _ensure_dir() -> None:
    os.makedirs(WORDLISTS_DIR, exist_ok=True)


def _read_file(path: str) -> List[int]:
    """Read a wordlist file and return a sorted, deduplicated list of valid keys."""
    if not os.path.exists(path):
        return []
    keys: List[int] = []
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.isdigit():
                    k = int(line)
                    if 1 <= k <= 25:
                        keys.append(k)
    except OSError:
        pass
    return sorted(set(keys))


def _write_file(path: str, keys: List[int]) -> bool:
    """Write a sorted, deduplicated list of keys to a wordlist file."""
    try:
        with open(path, "w", encoding="utf-8") as f:
            for k in sorted(set(keys)):
                f.write(f"{k}\n")
        return True
    except OSError:
        return False


class WordlistManager:
    """Manages shift-key wordlists for all built-in and custom lists."""

    def __init__(self) -> None:
        _ensure_dir()
        self._seed_defaults()

    def _seed_defaults(self) -> None:
        """Create default wordlist files with common keys if they don't exist."""
        defaults = {
            "common":   [3, 7, 13, 17, 19],
            "advanced": [],
            "custom":   [],
        }
        for name, keys in defaults.items():
            path = FILES[name]
            if not os.path.exists(path):
                _write_file(path, keys)

    # ── Read ──────────────────────────────────────────────────────────────

    def list_names(self) -> List[str]:
        """Return names of all known wordlists."""
        return list(FILES.keys())

    def get(self, name: str) -> List[int]:
        """Return the keys in a named wordlist."""
        path = FILES.get(name)
        if path is None:
            return []
        return _read_file(path)

    def get_path(self, name: str) -> Optional[str]:
        return FILES.get(name)

    # ── Write ─────────────────────────────────────────────────────────────

    def add_key(self, name: str, key: int) -> bool:
        """Add a key to a named wordlist. Returns False if already present or invalid."""
        if name not in FILES or not (1 <= key <= 25):
            return False
        keys = _read_file(FILES[name])
        if key in keys:
            return False
        keys.append(key)
        return _write_file(FILES[name], keys)

    def remove_key(self, name: str, key: int) -> bool:
        """Remove a key from a named wordlist."""
        if name not in FILES:
            return False
        keys = _read_file(FILES[name])
        if key not in keys:
            return False
        keys.remove(key)
        return _write_file(FILES[name], keys)

    def auto_save_key(self, key: int) -> None:
        """Automatically add a new shift key to advanced.txt if not already there."""
        self.add_key("advanced", key)

    # ── Import / Export ───────────────────────────────────────────────────

    def import_from_file(self, name: str, src_path: str) -> int:
        """
        Import keys from a plain-text file (one key per line) into a named wordlist.
        Returns the number of keys added.
        """
        if name not in FILES or not os.path.exists(src_path):
            return 0
        imported = _read_file(src_path)
        existing = _read_file(FILES[name])
        merged = sorted(set(existing) | set(imported))
        added = len(merged) - len(existing)
        _write_file(FILES[name], merged)
        return added

    def export_to_file(self, name: str, dest_path: str) -> bool:
        """Export a named wordlist to an arbitrary file path."""
        if name not in FILES:
            return False
        keys = _read_file(FILES[name])
        return _write_file(dest_path, keys)

    def create_custom(self, name: str) -> bool:
        """
        Register and create a new custom wordlist file.
        Currently mirrors to 'custom.txt'; extendable in future versions.
        """
        path = os.path.join(WORDLISTS_DIR, f"{name}.txt")
        if os.path.exists(path):
            return False
        FILES[name] = path
        return _write_file(path, [])
