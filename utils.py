"""
PxCipher - Utils Module
Shared helper functions used across modules.
"""

import os
import sys
from typing import Optional, Tuple


def parse_shift(value: str) -> Tuple[Optional[int], str]:
    """
    Parse and validate a shift key string.

    Returns:
        (shift_int, error_message) — error is empty string on success.
    """
    try:
        key = int(value.strip())
    except ValueError:
        return None, f"'{value}' is not a valid integer."

    if not (0 <= key <= 25):
        return None, f"Shift key must be between 0 and 25 (got {key})."

    return key, ""


def read_file(path: str) -> Tuple[Optional[str], str]:
    """
    Read the contents of a text file.

    Returns:
        (content, error_message) — error is empty string on success.
    """
    if not os.path.exists(path):
        return None, f"File not found: '{path}'"
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read(), ""
    except OSError as e:
        return None, str(e)


def write_file(path: str, content: str) -> Tuple[bool, str]:
    """
    Write content to a file, creating parent directories as needed.

    Returns:
        (success, error_message)
    """
    try:
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return True, ""
    except OSError as e:
        return False, str(e)


def is_valid_filename(name: str) -> bool:
    """Return True if `name` is a safe filename (no path separators or special chars)."""
    forbidden = set('/\\:*?"<>|')
    return bool(name) and not any(c in forbidden for c in name)


def format_ms(ms: float) -> str:
    """Format a millisecond value to a readable string."""
    if ms < 1:
        return f"{ms * 1000:.2f} μs"
    if ms < 1000:
        return f"{ms:.4f} ms"
    return f"{ms / 1000:.4f} s"


def python_version() -> str:
    """Return the current Python version string."""
    v = sys.version_info
    return f"{v.major}.{v.minor}.{v.micro}"


def clamp(value: int, lo: int, hi: int) -> int:
    """Clamp value between lo and hi (inclusive)."""
    return max(lo, min(hi, value))
