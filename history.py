"""
PxCipher - History Module
Logs every operation to history/history.log and provides
commands to view, clear, and export history.
"""

import json
import csv
import os
from datetime import datetime
from typing import List, Dict, Any, Optional

HISTORY_DIR = os.path.join(os.path.dirname(__file__), "history")
HISTORY_FILE = os.path.join(HISTORY_DIR, "history.log")


def _ensure_dir() -> None:
    """Create the history directory if it doesn't exist."""
    os.makedirs(HISTORY_DIR, exist_ok=True)


class HistoryEntry:
    """Represents a single history record."""

    def __init__(
        self,
        mode: str,
        message: str,
        shift: int,
        output: str,
        timestamp: Optional[datetime] = None,
    ) -> None:
        self.timestamp = timestamp or datetime.now()
        self.mode = mode
        self.message = message
        self.shift = shift
        self.output = output

    def to_dict(self) -> Dict[str, Any]:
        return {
            "date": self.timestamp.strftime("%Y-%m-%d"),
            "time": self.timestamp.strftime("%H:%M:%S"),
            "mode": self.mode,
            "message": self.message,
            "shift": self.shift,
            "output": self.output,
        }

    def to_log_line(self) -> str:
        d = self.to_dict()
        return (
            f"[{d['date']} {d['time']}] "
            f"MODE={d['mode']} | SHIFT={d['shift']} | "
            f"IN={d['message']!r} | OUT={d['output']!r}"
        )

    @classmethod
    def from_log_line(cls, line: str) -> Optional["HistoryEntry"]:
        """Parse a log line back into a HistoryEntry. Returns None on failure."""
        try:
            line = line.strip()
            if not line:
                return None
            ts_end = line.index("]")
            ts_str = line[1:ts_end]
            dt = datetime.strptime(ts_str, "%Y-%m-%d %H:%M:%S")
            rest = line[ts_end + 2:]
            parts = dict(p.split("=", 1) for p in rest.split(" | "))
            return cls(
                mode=parts.get("MODE", ""),
                message=parts.get("IN", "").strip("'\""),
                shift=int(parts.get("SHIFT", 0)),
                output=parts.get("OUT", "").strip("'\""),
                timestamp=dt,
            )
        except Exception:
            return None


class HistoryManager:
    """Manages reading and writing of operation history."""

    def __init__(self, auto_save: bool = True) -> None:
        self.auto_save = auto_save
        _ensure_dir()

    def log(self, mode: str, message: str, shift: int, output: str) -> None:
        """Append an entry to the history log (if auto_save is enabled)."""
        if not self.auto_save:
            return
        entry = HistoryEntry(mode, message, shift, output)
        try:
            with open(HISTORY_FILE, "a", encoding="utf-8") as f:
                f.write(entry.to_log_line() + "\n")
        except OSError:
            pass

    def load(self) -> List[HistoryEntry]:
        """Load and parse all history entries."""
        if not os.path.exists(HISTORY_FILE):
            return []
        entries: List[HistoryEntry] = []
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    entry = HistoryEntry.from_log_line(line)
                    if entry:
                        entries.append(entry)
        except OSError:
            pass
        return entries

    def clear(self) -> bool:
        """Delete all history. Returns True on success."""
        try:
            if os.path.exists(HISTORY_FILE):
                os.remove(HISTORY_FILE)
            return True
        except OSError:
            return False

    def export(self, path: str, fmt: str = "txt") -> bool:
        """
        Export history to a file.

        Args:
            path: Destination file path.
            fmt:  One of 'txt', 'json', 'csv'.

        Returns:
            True on success.
        """
        entries = self.load()
        if not entries:
            return False
        try:
            fmt = fmt.lower()
            if fmt == "json":
                data = [e.to_dict() for e in entries]
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=2)
            elif fmt == "csv":
                with open(path, "w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(
                        f,
                        fieldnames=["date", "time", "mode", "message", "shift", "output"],
                    )
                    writer.writeheader()
                    for e in entries:
                        writer.writerow(e.to_dict())
            else:
                with open(path, "w", encoding="utf-8") as f:
                    for e in entries:
                        f.write(e.to_log_line() + "\n")
            return True
        except OSError:
            return False
