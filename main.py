"""
PxCipher - Main Entry Point
Parses CLI arguments and launches the interactive shell.
"""

import sys
import os

# Ensure the PxCipher directory is on the path when run as a script
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rich.console import Console

from settings import Settings
from themes import ThemeManager
from parser import build_cli_parser
from banner import print_banner, VERSION, DEVELOPER
from stats import compute_stats
from cipher import CaesarCipher
from history import HistoryManager
from utils import format_ms, python_version


def main() -> None:
    """Main entry point — parse argv, then hand off to the shell or run a one-shot command."""
    arg_parser = build_cli_parser()
    args = arg_parser.parse_args()

    settings = Settings()
    console = Console()

    # Apply theme from CLI flag or saved settings
    theme_name = args.theme or settings.theme
    theme = ThemeManager(theme_name)

    # ── One-shot flags (do not enter the shell) ────────────────────────

    if args.version:
        console.print(
            f"[bold {theme.color('accent')}]PxCipher[/bold {theme.color('accent')}] "
            f"v{VERSION}  |  Python {python_version()}  |  by {DEVELOPER}"
        )
        sys.exit(0)

    if args.history:
        hm = HistoryManager(auto_save=False)
        entries = hm.load()
        if not entries:
            console.print(f"[{theme.color('muted')}]No history recorded.[/{theme.color('muted')}]")
        else:
            for e in entries[-50:]:
                d = e.to_dict()
                console.print(
                    f"[{theme.color('muted')}][{d['date']} {d['time']}][/{theme.color('muted')}]  "
                    f"[{theme.color('accent')}]{d['mode'].upper()}[/{theme.color('accent')}]  "
                    f"shift={d['shift']}  {d['message'][:30]!r} → {d['output'][:30]!r}"
                )
        sys.exit(0)

    if args.clear_history:
        hm = HistoryManager(auto_save=False)
        ok = hm.clear()
        msg = "History cleared." if ok else "Nothing to clear."
        console.print(f"[{theme.color('success')}]{msg}[/{theme.color('success')}]")
        sys.exit(0)

    if args.stats:
        s = compute_stats(args.stats)
        from rich.table import Table
        from rich import box
        t = Table(box=box.SIMPLE)
        t.add_column("Metric", style=theme.color("accent"))
        t.add_column("Value", style=theme.color("primary"), justify="right")
        for k, v in s.as_dict().items():
            t.add_row(k.replace("_", " ").title(), str(v))
        console.print(t)
        if args.output:
            from export import export_result
            path = export_result("stats", args.stats, str(s.as_dict()), 0, 0.0,
                                 fmt="txt", path=args.output)
            console.print(f"[{theme.color('success')}]Saved to: {path}[/{theme.color('success')}]")
        sys.exit(0)

    if args.benchmark:
        text = args.benchmark
        cipher = CaesarCipher()
        console.print(f"[{theme.color('accent')}]Benchmarking on {len(text)} chars…[/{theme.color('accent')}]")
        for k in [3, 7, 13, 17, 25]:
            _, enc_ms = cipher.encrypt(text, k)
            _, dec_ms = cipher.decrypt(text, k)
            console.print(
                f"  Key {k:>2}  enc={format_ms(enc_ms)}  dec={format_ms(dec_ms)}"
            )
        sys.exit(0)

    # ── Launch interactive shell ────────────────────────────────────────

    # Import here to avoid circular deps at module load
    from cli import PxCipherShell

    shell = PxCipherShell(
        settings=settings,
        quiet=args.quiet,
        no_banner=args.no_banner or args.quiet,
        theme_override=args.theme,
    )
    shell.run()


if __name__ == "__main__":
    main()
