"""
PxCipher - Export Module
Handles saving cipher results to txt, json, and csv formats.
"""

import json
import csv
import os
from datetime import datetime
from typing import Any, Dict, Optional

EXPORTS_DIR = os.path.join(os.path.dirname(__file__), "exports")


def _ensure_dir() -> None:
    os.makedirs(EXPORTS_DIR, exist_ok=True)


def _auto_path(fmt: str) -> str:
    """Generate a timestamped filename in the exports/ directory."""
    _ensure_dir()
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(EXPORTS_DIR, f"pxcipher_{ts}.{fmt}")


def export_result(
    mode: str,
    message: str,
    output: str,
    shift: int,
    elapsed_ms: float,
    fmt: str = "txt",
    path: Optional[str] = None,
) -> str:
    """
    Export a cipher result to a file.

    Args:
        mode:       'encrypt' | 'decrypt' | 'bruteforce'
        message:    Original input text.
        output:     Processed output text.
        shift:      Shift key used.
        elapsed_ms: Processing time in milliseconds.
        fmt:        Output format — 'txt', 'json', or 'csv'.
        path:       Custom output path; auto-generated if None.

    Returns:
        The path of the written file.
    """
    fmt = fmt.lower().lstrip(".")
    if fmt not in ("txt", "json", "csv"):
        fmt = "txt"
    dest = path or _auto_path(fmt)

    data: Dict[str, Any] = {
        "timestamp": datetime.now().isoformat(),
        "mode": mode,
        "shift": shift,
        "input": message,
        "output": output,
        "elapsed_ms": round(elapsed_ms, 4),
    }

    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)

    if fmt == "json":
        with open(dest, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    elif fmt == "csv":
        with open(dest, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(data.keys()))
            writer.writeheader()
            writer.writerow(data)

    else:  # txt
        with open(dest, "w", encoding="utf-8") as f:
            f.write(f"PxCipher Export — {data['timestamp']}\n")
            f.write("=" * 50 + "\n")
            f.write(f"Mode     : {mode.upper()}\n")
            f.write(f"Shift    : {shift}\n")
            f.write(f"Input    : {message}\n")
            f.write(f"Output   : {output}\n")
            f.write(f"Time     : {elapsed_ms:.4f} ms\n")

    return dest


def export_bruteforce(
    ciphertext: str,
    results: list,
    fmt: str = "txt",
    path: Optional[str] = None,
) -> str:
    """
    Export brute-force results to a file.

    Args:
        ciphertext: The input ciphertext.
        results:    List of (key, plaintext) tuples.
        fmt:        'txt', 'json', or 'csv'.
        path:       Custom output path.

    Returns:
        The path of the written file.
    """
    fmt = fmt.lower().lstrip(".")
    if fmt not in ("txt", "json", "csv"):
        fmt = "txt"
    dest = path or _auto_path(fmt)
    os.makedirs(os.path.dirname(os.path.abspath(dest)), exist_ok=True)
    ts = datetime.now().isoformat()

    if fmt == "json":
        data = {
            "timestamp": ts,
            "mode": "bruteforce",
            "input": ciphertext,
            "results": [{"key": k, "plaintext": p} for k, p in results],
        }
        with open(dest, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    elif fmt == "csv":
        with open(dest, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["key", "plaintext"])
            for k, p in results:
                writer.writerow([k, p])

    else:
        with open(dest, "w", encoding="utf-8") as f:
            f.write(f"PxCipher Brute-Force Export — {ts}\n")
            f.write(f"Input: {ciphertext}\n")
            f.write("=" * 50 + "\n")
            for k, p in results:
                f.write(f"Key {k:>2}: {p}\n")

    return dest
