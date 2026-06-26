"""
PxCipher - CLI Module
Implements the interactive shell: command dispatch, prompting, and
all user-facing Rich-rendered output for every command.
"""

import os
import sys
import time
from typing import Optional

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.prompt import Prompt, Confirm
from rich.text import Text
from rich import box

from banner import print_banner, print_mini_banner, VERSION, DEVELOPER, GITHUB, LICENSE
from cipher import CaesarCipher
from bruteforce import BruteForce
from history import HistoryManager
from wordlists import WordlistManager
from settings import Settings
from stats import compute_stats
from export import export_result, export_bruteforce
from parser import ShellCommandParser
from themes import ThemeManager
from utils import parse_shift, read_file, format_ms, python_version


class PxCipherShell:
    """
    Main interactive shell controller.
    Owns the REPL loop, dispatches commands, and renders all output.
    """

    COMMANDS = [
        "help", "encrypt", "decrypt", "bruteforce",
        "history", "wordlists", "settings", "banner",
        "about", "clear", "exit", "version", "stats", "benchmark",
    ]

    def __init__(
        self,
        settings: Settings,
        quiet: bool = False,
        no_banner: bool = False,
        theme_override: Optional[str] = None,
    ) -> None:
        self._settings = settings
        self._quiet = quiet
        self._no_banner = no_banner

        # Initialise sub-systems
        theme_name = theme_override or settings.theme
        self._theme = ThemeManager(theme_name)
        self._console = Console()
        self._cipher = CaesarCipher()
        self._bf = BruteForce()
        self._history = HistoryManager(auto_save=settings.auto_save_history)
        self._wordlists = WordlistManager()
        self._cmd_parser = ShellCommandParser()

        # Last result cache for inline export
        self._last_output: Optional[str] = None
        self._last_mode: str = ""
        self._last_message: str = ""
        self._last_shift: int = 0
        self._last_elapsed: float = 0.0
        self._last_bf_results: list = []

    # ── Entry point ───────────────────────────────────────────────────────

    def run(self) -> None:
        """Start the interactive shell REPL."""
        self._startup()
        self._repl()

    def _startup(self) -> None:
        show_banner = (
            self._settings.show_banner
            and not self._quiet
            and not self._no_banner
        )
        if show_banner:
            print_banner(self._console, self._theme)

    def _repl(self) -> None:
        accent = self._theme.color("prompt")
        while True:
            try:
                raw = Prompt.ask(
                    f"[bold {accent}]PxCipher[/bold {accent}]"
                    f"[{self._theme.color('muted')}] >[/{self._theme.color('muted')}]",
                    console=self._console,
                    default="",
                ).strip()
            except (KeyboardInterrupt, EOFError):
                self._cmd_exit()
                break

            if not raw:
                continue

            parsed = self._cmd_parser.parse(raw)
            self._dispatch(parsed.cmd, raw, parsed)

    # ── Dispatcher ────────────────────────────────────────────────────────

    def _dispatch(self, cmd: str, raw: str, parsed) -> None:
        """Route a command to its handler."""
        dispatch_table = {
            "help":       self._cmd_help,
            "h":          self._cmd_help,
            "?":          self._cmd_help,
            "encrypt":    lambda: self._cmd_encrypt(parsed),
            "enc":        lambda: self._cmd_encrypt(parsed),
            "decrypt":    lambda: self._cmd_decrypt(parsed),
            "dec":        lambda: self._cmd_decrypt(parsed),
            "bruteforce": lambda: self._cmd_bruteforce(parsed),
            "brute":      lambda: self._cmd_bruteforce(parsed),
            "bf":         lambda: self._cmd_bruteforce(parsed),
            "history":    lambda: self._cmd_history(raw),
            "hist":       lambda: self._cmd_history(raw),
            "wordlists":  self._cmd_wordlists,
            "wl":         self._cmd_wordlists,
            "settings":   self._cmd_settings,
            "set":        self._cmd_settings,
            "banner":     self._cmd_banner,
            "about":      self._cmd_about,
            "clear":      self._cmd_clear,
            "cls":        self._cmd_clear,
            "exit":       self._cmd_exit,
            "quit":       self._cmd_exit,
            "q":          self._cmd_exit,
            "version":    self._cmd_version,
            "ver":        self._cmd_version,
            "stats":      lambda: self._cmd_stats(parsed),
            "benchmark":  lambda: self._cmd_benchmark(parsed),
            "bench":      lambda: self._cmd_benchmark(parsed),
        }
        handler = dispatch_table.get(cmd)
        if handler:
            try:
                handler()
            except Exception as e:
                self._error(f"Unexpected error in '{cmd}': {e}")
        else:
            self._warn(
                f"Unknown command: [bold]{cmd}[/bold]  "
                f"— type [bold]help[/bold] to see available commands."
            )

    # ── Helpers ───────────────────────────────────────────────────────────

    def _print(self, *args, **kwargs) -> None:
        self._console.print(*args, **kwargs)

    def _success(self, msg: str) -> None:
        self._print(f"[{self._theme.color('success')}]✓ {msg}[/{self._theme.color('success')}]")

    def _error(self, msg: str) -> None:
        self._print(f"[{self._theme.color('error')}]✗ {msg}[/{self._theme.color('error')}]")

    def _warn(self, msg: str) -> None:
        self._print(f"[{self._theme.color('warning')}]⚠ {msg}[/{self._theme.color('warning')}]")

    def _info(self, msg: str) -> None:
        self._print(f"[{self._theme.color('info')}]ℹ {msg}[/{self._theme.color('info')}]")

    def _section(self, title: str) -> None:
        accent = self._theme.color("accent")
        self._print(f"\n[bold {accent}]{'─' * 4} {title} {'─' * (40 - len(title))}[/bold {accent}]")

    def _ask(self, prompt: str, default: str = "") -> str:
        accent = self._theme.color("accent")
        return Prompt.ask(
            f"  [{accent}]{prompt}[/{accent}]",
            console=self._console,
            default=default,
        ).strip()

    def _confirm(self, prompt: str) -> bool:
        accent = self._theme.color("accent")
        return Confirm.ask(
            f"  [{accent}]{prompt}[/{accent}]",
            console=self._console,
        )

    def _render_result_panel(
        self, mode: str, original: str, result: str, shift: int, elapsed: float
    ) -> None:
        accent = self._theme.color("panel_border")
        muted = self._theme.color("muted")
        success = self._theme.color("success")

        table = Table(show_header=False, box=box.SIMPLE, padding=(0, 1))
        table.add_column("Key", style=muted, width=12)
        table.add_column("Value", style=self._theme.color("primary"))
        table.add_row("Mode", mode.upper())
        table.add_row("Shift Key", str(shift))
        table.add_row("Input", original[:80] + ("…" if len(original) > 80 else ""))
        table.add_row(
            "Output",
            f"[bold {success}]{result[:80]}{'…' if len(result) > 80 else ''}[/bold {success}]",
        )
        table.add_row("Time", format_ms(elapsed))

        self._print(
            Panel(table, title=f"[bold {accent}] Result [/bold {accent}]",
                  border_style=accent, expand=False)
        )

    def _prompt_export(self, mode: str, message: str, output: str, shift: int, elapsed: float) -> None:
        """Optionally prompt the user to save output."""
        if self._confirm("Save result to file?"):
            fmt = self._ask("Format (txt / json / csv)", "txt").lower()
            if fmt not in ("txt", "json", "csv"):
                fmt = "txt"
            custom_path = self._ask("Output path (leave blank = auto)", "")
            path = export_result(
                mode, message, output, shift, elapsed,
                fmt=fmt, path=custom_path or None,
            )
            self._success(f"Saved to: {path}")

    # ── Commands ──────────────────────────────────────────────────────────

    def _cmd_help(self) -> None:
        accent = self._theme.color("accent")
        muted = self._theme.color("muted")
        header = self._theme.color("table_header")

        table = Table(
            title=f"[bold {accent}]PxCipher Commands[/bold {accent}]",
            box=box.ROUNDED,
            border_style=self._theme.color("panel_border"),
            header_style=f"bold {header}",
            show_lines=True,
        )
        table.add_column("Command", style=f"bold {accent}", width=18)
        table.add_column("Description", style=self._theme.color("primary"))
        table.add_column("Example", style=muted)

        rows = [
            ("help / h / ?", "Show this help page", "help"),
            ("encrypt / enc", "Encrypt a message with Caesar Cipher", "encrypt"),
            ("decrypt / dec", "Decrypt a message with Caesar Cipher", "decrypt"),
            ("bruteforce / bf", "Try all 25 shift keys on a ciphertext", "bruteforce"),
            ("history", "View operation history", "history"),
            ("history clear", "Clear all history", "history clear"),
            ("history export", "Export history to file", "history export"),
            ("wordlists / wl", "Manage shift-key wordlists", "wordlists"),
            ("settings / set", "View and change settings", "settings"),
            ("stats", "Analyse character statistics of a text", "stats"),
            ("benchmark / bench", "Benchmark encryption speed", "benchmark"),
            ("banner", "Redisplay the startup banner", "banner"),
            ("about", "About PxCipher", "about"),
            ("version / ver", "Show version info", "version"),
            ("clear / cls", "Clear the terminal", "clear"),
            ("exit / quit / q", "Exit PxCipher", "exit"),
        ]
        for cmd, desc, ex in rows:
            table.add_row(cmd, desc, ex)

        self._print()
        self._print(table)
        self._print()
        self._print(
            f"[{muted}]Flags usable with encrypt/decrypt: "
            f"-o FILE  (save output)  |  -f txt|json|csv  (format)[/{muted}]"
        )
        self._print()

    def _cmd_encrypt(self, parsed=None) -> None:
        self._section("Encrypt")
        raw_input = self._ask("Message or file path")
        if not raw_input:
            self._warn("No message provided.")
            return

        # File mode
        if os.path.exists(raw_input):
            content, err = read_file(raw_input)
            if err:
                self._error(err)
                return
            message = content
            self._info(f"Loaded {len(message)} characters from '{raw_input}'")
        else:
            message = raw_input

        key_str = self._ask("Shift key (0–25)")
        key, err = parse_shift(key_str)
        if err:
            self._error(err)
            return

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            transient=True,
            console=self._console,
        ) as progress:
            progress.add_task("Encrypting…", total=None)
            time.sleep(0.1)
            result, elapsed = self._cipher.encrypt(message, key)

        self._render_result_panel("encrypt", message, result, key, elapsed)
        self._history.log("encrypt", message, key, result)

        if self._settings.auto_save_keys:
            self._wordlists.auto_save_key(key)

        self._last_output = result
        self._last_mode = "encrypt"
        self._last_message = message
        self._last_shift = key
        self._last_elapsed = elapsed

        # Honour -o flag
        if parsed and parsed.get("output"):
            fmt = parsed.get("format", "txt")
            path = export_result("encrypt", message, result, key, elapsed,
                                 fmt=fmt, path=parsed.get("output"))
            self._success(f"Saved to: {path}")
        else:
            self._prompt_export("encrypt", message, result, key, elapsed)

    def _cmd_decrypt(self, parsed=None) -> None:
        self._section("Decrypt")
        raw_input = self._ask("Ciphertext or file path")
        if not raw_input:
            self._warn("No ciphertext provided.")
            return

        if os.path.exists(raw_input):
            content, err = read_file(raw_input)
            if err:
                self._error(err)
                return
            message = content
            self._info(f"Loaded {len(message)} characters from '{raw_input}'")
        else:
            message = raw_input

        key_str = self._ask("Shift key (0–25)")
        key, err = parse_shift(key_str)
        if err:
            self._error(err)
            return

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            transient=True,
            console=self._console,
        ) as progress:
            progress.add_task("Decrypting…", total=None)
            time.sleep(0.1)
            result, elapsed = self._cipher.decrypt(message, key)

        self._render_result_panel("decrypt", message, result, key, elapsed)
        self._history.log("decrypt", message, key, result)

        if self._settings.auto_save_keys:
            self._wordlists.auto_save_key(key)

        self._last_output = result
        self._last_mode = "decrypt"
        self._last_message = message
        self._last_shift = key
        self._last_elapsed = elapsed

        if parsed and parsed.get("output"):
            fmt = parsed.get("format", "txt")
            path = export_result("decrypt", message, result, key, elapsed,
                                 fmt=fmt, path=parsed.get("output"))
            self._success(f"Saved to: {path}")
        else:
            self._prompt_export("decrypt", message, result, key, elapsed)

    def _cmd_bruteforce(self, parsed=None) -> None:
        self._section("Brute Force")
        raw_input = self._ask("Ciphertext or file path")
        if not raw_input:
            self._warn("No ciphertext provided.")
            return

        if os.path.exists(raw_input):
            content, err = read_file(raw_input)
            if err:
                self._error(err)
                return
            message = content
            self._info(f"Loaded {len(message)} characters from '{raw_input}'")
        else:
            message = raw_input

        results = []
        elapsed = 0.0

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeElapsedColumn(),
            console=self._console,
            transient=True,
        ) as progress:
            task = progress.add_task("Brute-forcing…", total=25)
            t0 = time.perf_counter()
            for key in range(1, 26):
                pt, _ = self._cipher.decrypt(message, key)
                results.append((key, pt))
                progress.advance(task)
                time.sleep(0.015)
            elapsed = (time.perf_counter() - t0) * 1000

        # Score and display
        bf = BruteForce()
        scored = bf.score_results(results)

        accent = self._theme.color("accent")
        header = self._theme.color("table_header")
        muted = self._theme.color("muted")
        success = self._theme.color("success")

        table = Table(
            title=f"[bold {accent}]Brute-Force Results[/bold {accent}]",
            box=box.ROUNDED,
            border_style=self._theme.color("panel_border"),
            header_style=f"bold {header}",
            show_lines=True,
        )
        table.add_column("Key", style=f"bold {accent}", justify="right", width=5)
        table.add_column("Plaintext Candidate", style=self._theme.color("primary"))
        table.add_column("Score", style=muted, justify="right", width=8)
        table.add_column("Rank", style=muted, justify="right", width=5)

        rank_map = {k: i + 1 for i, (k, _, _) in enumerate(scored)}

        for key, pt in results:
            sc = next(s for k, _, s in scored if k == key)
            rank = rank_map[key]
            row_style = f"bold {success}" if rank == 1 else ""
            table.add_row(
                str(key),
                pt[:70] + ("…" if len(pt) > 70 else ""),
                f"{sc:.3f}",
                f"#{rank}",
                style=row_style,
            )

        self._print()
        self._print(table)
        self._print(
            f"[{muted}]Completed {25} attempts in {format_ms(elapsed)}  "
            f"| Best guess: Key {scored[0][0]} (score {scored[0][2]:.3f})[/{muted}]"
        )
        self._print()

        self._last_bf_results = results
        self._history.log("bruteforce", message, 0, f"{len(results)} candidates")

        if parsed and parsed.get("output"):
            fmt = parsed.get("format", "txt")
            path = export_bruteforce(message, results, fmt=fmt, path=parsed.get("output"))
            self._success(f"Saved to: {path}")
        elif self._confirm("Save brute-force results to file?"):
            fmt = self._ask("Format (txt / json / csv)", "txt")
            path = export_bruteforce(message, results, fmt=fmt)
            self._success(f"Saved to: {path}")

    def _cmd_history(self, raw: str) -> None:
        parts = raw.strip().split()
        sub = parts[1].lower() if len(parts) > 1 else ""

        if sub == "clear":
            if self._confirm("Clear all history? This cannot be undone."):
                ok = self._history.clear()
                self._success("History cleared.") if ok else self._error("Failed to clear history.")
            return

        if sub == "export":
            fmt = self._ask("Format (txt / json / csv)", "txt")
            path = self._ask("Output path (leave blank = auto)", "")
            ok = self._history.export(path or None, fmt=fmt)  # type: ignore[arg-type]
            if ok:
                self._success(f"History exported.")
            else:
                self._warn("No history to export, or export failed.")
            return

        entries = self._history.load()
        if not entries:
            self._warn("No history recorded yet.")
            return

        accent = self._theme.color("accent")
        header = self._theme.color("table_header")
        muted = self._theme.color("muted")

        table = Table(
            title=f"[bold {accent}]Operation History[/bold {accent}]",
            box=box.ROUNDED,
            border_style=self._theme.color("panel_border"),
            header_style=f"bold {header}",
            show_lines=True,
        )
        table.add_column("Date", style=muted, width=12)
        table.add_column("Time", style=muted, width=10)
        table.add_column("Mode", style=f"bold {accent}", width=12)
        table.add_column("Shift", style=accent, width=6, justify="right")
        table.add_column("Input", style=self._theme.color("primary"), max_width=30)
        table.add_column("Output", style=self._theme.color("success"), max_width=30)

        for entry in entries[-50:]:  # Show last 50
            d = entry.to_dict()
            table.add_row(
                d["date"], d["time"], d["mode"], str(d["shift"]),
                d["message"][:28], d["output"][:28],
            )

        self._print()
        self._print(table)
        self._print(f"[{muted}]Showing last {min(50, len(entries))} of {len(entries)} entries[/{muted}]")
        self._print()

    def _cmd_wordlists(self) -> None:
        self._section("Wordlist Manager")
        accent = self._theme.color("accent")
        muted = self._theme.color("muted")

        while True:
            self._print(f"\n  [{accent}]1[/{accent}] View keys      "
                        f"[{accent}]2[/{accent}] Add key        "
                        f"[{accent}]3[/{accent}] Remove key\n"
                        f"  [{accent}]4[/{accent}] Import file    "
                        f"[{accent}]5[/{accent}] Export list    "
                        f"[{accent}]6[/{accent}] Create list\n"
                        f"  [{accent}]b[/{accent}] Back")
            choice = self._ask("Choice").lower()

            if choice == "1":
                name = self._ask("Wordlist name (common / advanced / custom)", "advanced")
                keys = self._wordlists.get(name)
                if not keys:
                    self._warn(f"'{name}' is empty or does not exist.")
                else:
                    header = self._theme.color("table_header")
                    t = Table(
                        title=f"[bold {accent}]{name}[/bold {accent}]",
                        box=box.SIMPLE,
                        header_style=f"bold {header}",
                    )
                    t.add_column("Key", style=f"bold {accent}", justify="right")
                    for k in keys:
                        t.add_row(str(k))
                    self._print(t)

            elif choice == "2":
                name = self._ask("Wordlist name", "advanced")
                key_str = self._ask("Shift key to add (1–25)")
                key, err = parse_shift(key_str)
                if err:
                    self._error(err)
                else:
                    ok = self._wordlists.add_key(name, key)
                    if ok:
                        self._success(f"Key {key} added to '{name}'.")
                    else:
                        self._warn(f"Key {key} already in '{name}' or invalid list.")

            elif choice == "3":
                name = self._ask("Wordlist name", "advanced")
                key_str = self._ask("Shift key to remove")
                key, err = parse_shift(key_str)
                if err:
                    self._error(err)
                else:
                    ok = self._wordlists.remove_key(name, key)
                    if ok:
                        self._success(f"Key {key} removed from '{name}'.")
                    else:
                        self._warn(f"Key {key} not found in '{name}'.")

            elif choice == "4":
                name = self._ask("Target wordlist", "custom")
                src = self._ask("Source file path")
                added = self._wordlists.import_from_file(name, src)
                self._success(f"Imported {added} new keys into '{name}'.")

            elif choice == "5":
                name = self._ask("Wordlist to export", "advanced")
                dest = self._ask("Destination file path")
                ok = self._wordlists.export_to_file(name, dest)
                self._success(f"Exported to '{dest}'.") if ok else self._error("Export failed.")

            elif choice == "6":
                name = self._ask("New wordlist name")
                ok = self._wordlists.create_custom(name)
                self._success(f"Created '{name}'.") if ok else self._warn("List already exists.")

            elif choice in ("b", "back", ""):
                break
            else:
                self._warn("Invalid choice.")

    def _cmd_settings(self) -> None:
        self._section("Settings")
        accent = self._theme.color("accent")
        muted = self._theme.color("muted")
        header = self._theme.color("table_header")

        current = self._settings.all()
        t = Table(
            title=f"[bold {accent}]Current Settings[/bold {accent}]",
            box=box.ROUNDED,
            border_style=self._theme.color("panel_border"),
            header_style=f"bold {header}",
        )
        t.add_column("Setting", style=f"bold {accent}", width=20)
        t.add_column("Value", style=self._theme.color("success"))
        t.add_column("Options / Notes", style=muted)

        meta = {
            "theme":             ("classic | hacker | blue | purple | red", ),
            "show_banner":       ("true | false", ),
            "show_timestamps":   ("true | false", ),
            "auto_save_history": ("true | false", ),
            "auto_save_keys":    ("true | false — auto-saves shift keys to advanced.txt", ),
            "accent_color":      ("override accent (Rich color name, blank = theme default)", ),
            "default_cipher":    ("caesar — future: vigenere | rot13 | affine", ),
        }

        for key, val in current.items():
            note = meta.get(key, ("",))[0]
            t.add_row(key, str(val), note)

        self._print()
        self._print(t)
        self._print()

        change = self._confirm("Change a setting?")
        if not change:
            return

        key = self._ask("Setting name")
        if key not in current:
            self._error(f"Unknown setting: '{key}'")
            return

        if key == "theme":
            from themes import THEME_NAMES
            self._info(f"Available themes: {', '.join(THEME_NAMES)}")

        value = self._ask(f"New value for '{key}'")
        ok = self._settings.set(key, value)
        if ok:
            self._success(f"'{key}' updated to '{value}'.")
            if key == "theme":
                self._theme.set_theme(value)
                self._info("Theme changed — re-launch for full effect.")
        else:
            self._error(f"Invalid setting key: '{key}'")

    def _cmd_stats(self, parsed=None) -> None:
        self._section("Text Statistics")

        if parsed and parsed.args:
            text = " ".join(parsed.args)
        else:
            text = self._ask("Text to analyse")

        if not text:
            self._warn("No text provided.")
            return

        if os.path.exists(text):
            content, err = read_file(text)
            if err:
                self._error(err)
                return
            text = content

        s = compute_stats(text)
        accent = self._theme.color("accent")
        header = self._theme.color("table_header")
        muted = self._theme.color("muted")

        table = Table(
            title=f"[bold {accent}]Character Statistics[/bold {accent}]",
            box=box.ROUNDED,
            border_style=self._theme.color("panel_border"),
            header_style=f"bold {header}",
        )
        table.add_column("Metric", style=f"bold {accent}", width=22)
        table.add_column("Value", style=self._theme.color("primary"), justify="right")

        rows = s.as_dict()
        for metric, val in rows.items():
            label = metric.replace("_", " ").title()
            table.add_row(label, str(val))

        self._print()
        self._print(table)

        # Top 5 chars
        freq_sorted = sorted(s.char_freq.items(), key=lambda x: x[1], reverse=True)[:5]
        if freq_sorted:
            self._print(
                f"\n[{muted}]Top chars: "
                + "  ".join(
                    f"[bold {accent}]{repr(ch)}[/bold {accent}]={cnt}"
                    for ch, cnt in freq_sorted
                )
                + f"[/{muted}]"
            )
        self._print()

    def _cmd_benchmark(self, parsed=None) -> None:
        self._section("Benchmark")

        if parsed and parsed.args:
            text = " ".join(parsed.args)
        else:
            text = self._ask("Text to benchmark (leave blank = 1000-char sample)")

        if not text:
            text = "The quick brown fox jumps over the lazy dog. " * 22
            self._info(f"Using {len(text)}-character sample text.")

        accent = self._theme.color("accent")
        muted = self._theme.color("muted")
        header = self._theme.color("table_header")

        table = Table(
            title=f"[bold {accent}]Benchmark Results — {len(text)} chars[/bold {accent}]",
            box=box.ROUNDED,
            border_style=self._theme.color("panel_border"),
            header_style=f"bold {header}",
        )
        table.add_column("Key", style=f"bold {accent}", justify="right", width=6)
        table.add_column("Operation", style=muted, width=12)
        table.add_column("Time", style=self._theme.color("success"), justify="right")

        samples = [3, 7, 13, 17, 25]
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            transient=True,
            console=self._console,
        ) as progress:
            task = progress.add_task("Benchmarking…", total=len(samples) * 2)
            for k in samples:
                _, enc_ms = self._cipher.encrypt(text, k)
                progress.advance(task)
                _, dec_ms = self._cipher.decrypt(text, k)
                progress.advance(task)
                table.add_row(str(k), "encrypt", format_ms(enc_ms))
                table.add_row(str(k), "decrypt", format_ms(dec_ms))

        self._print()
        self._print(table)
        self._print()

    def _cmd_banner(self) -> None:
        self._console.clear()
        print_banner(self._console, self._theme)

    def _cmd_clear(self) -> None:
        self._console.clear()
        print_mini_banner(self._console, self._theme)

    def _cmd_about(self) -> None:
        accent = self._theme.color("accent")
        muted = self._theme.color("muted")
        primary = self._theme.color("primary")

        table = Table(show_header=False, box=box.SIMPLE, padding=(0, 2))
        table.add_column("Key", style=muted, width=20)
        table.add_column("Value", style=primary)

        rows = [
            ("Tool",        "PxCipher"),
            ("Version",     VERSION),
            ("Developer",   DEVELOPER),
            ("License",     LICENSE),
            ("Python",      python_version()),
            ("GitHub",      GITHUB),
            ("Libraries",   "rich, argparse, json, csv, dataclasses"),
            ("Description", "Professional Caesar Cipher toolkit"),
        ]
        for k, v in rows:
            table.add_row(k, v)

        self._print(
            Panel(
                table,
                title=f"[bold {accent}] About PxCipher [/bold {accent}]",
                border_style=self._theme.color("panel_border"),
                expand=False,
            )
        )

    def _cmd_version(self) -> None:
        accent = self._theme.color("accent")
        muted = self._theme.color("muted")
        self._print(
            f"\n  [{accent}]PxCipher[/{accent}] "
            f"[bold]v{VERSION}[/bold]  "
            f"[{muted}]| Python {python_version()}[/{muted}]\n"
        )

    def _cmd_exit(self) -> None:
        accent = self._theme.color("accent")
        muted = self._theme.color("muted")
        self._print(
            f"\n[{accent}]Goodbye from PxCipher.[/{accent}] "
            f"[{muted}]Stay sharp.[/{muted}]\n"
        )
        sys.exit(0)
