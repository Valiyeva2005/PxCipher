"""
PxCipher - Banner Module
Renders the startup ASCII art banner and version info.
"""

from rich.console import Console
from rich.text import Text
from rich.panel import Panel
from rich.align import Align

ASCII_ART = r"""
██████╗ ██╗  ██╗ ██████╗██╗██████╗ ██╗  ██╗███████╗██████╗
██╔══██╗╚██╗██╔╝██╔════╝██║██╔══██╗██║  ██║██╔════╝██╔══██╗
██████╔╝ ╚███╔╝ ██║     ██║██████╔╝███████║█████╗  ██████╔╝
██╔═══╝  ██╔██╗ ██║     ██║██╔═══╝ ██╔══██║██╔══╝  ██╔══██╗
██║     ██╔╝ ██╗╚██████╗██║██║     ██║  ██║███████╗██║  ██║
╚═╝     ╚═╝  ╚═╝ ╚═════╝╚═╝╚═╝     ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
"""

VERSION = "1.0"
DEVELOPER = "Pixel"
LICENSE = "MIT"
GITHUB = "https://github.com/pixel/PxCipher"


def print_banner(console: Console, theme: "ThemeManager") -> None:  # type: ignore[name-defined]
    """Display the full startup banner."""
    accent = theme.color("banner")
    highlight = theme.color("highlight")
    muted = theme.color("muted")

    art_text = Text(ASCII_ART, style=accent, justify="center")
    console.print(art_text)

    subtitle = Text(justify="center")
    subtitle.append(f"  PxCipher v{VERSION}", style=highlight)
    subtitle.append("  |  ", style=muted)
    subtitle.append(f"Developed by {DEVELOPER}", style=accent)
    subtitle.append("  |  ", style=muted)
    subtitle.append("Interactive Shell", style=muted)
    console.print(subtitle)
    console.print()


def print_mini_banner(console: Console, theme: "ThemeManager") -> None:  # type: ignore[name-defined]
    """Print a compact one-line banner (used after clear)."""
    accent = theme.color("accent")
    muted = theme.color("muted")
    console.print(
        f"[{accent}]PxCipher v{VERSION}[/{accent}]  "
        f"[{muted}]by {DEVELOPER} — type [bold]help[/bold] for commands[/{muted}]"
    )
    console.print()
