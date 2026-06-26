"""
PxCipher - Themes Module
Manages color themes for the terminal UI.
"""

from typing import Dict, Any

# Theme definitions: each theme maps semantic roles to Rich color strings
THEMES: Dict[str, Dict[str, str]] = {
    "classic": {
        "primary":   "bright_white",
        "secondary": "white",
        "accent":    "cyan",
        "success":   "green",
        "warning":   "yellow",
        "error":     "red",
        "info":      "blue",
        "muted":     "grey50",
        "banner":    "cyan",
        "prompt":    "cyan",
        "highlight": "bold cyan",
        "panel_border": "cyan",
        "table_header": "cyan",
    },
    "hacker": {
        "primary":   "bright_green",
        "secondary": "green",
        "accent":    "bright_green",
        "success":   "bright_green",
        "warning":   "yellow",
        "error":     "red",
        "info":      "green",
        "muted":     "dark_green",
        "banner":    "bright_green",
        "prompt":    "bright_green",
        "highlight": "bold bright_green",
        "panel_border": "green",
        "table_header": "green",
    },
    "blue": {
        "primary":   "bright_blue",
        "secondary": "blue",
        "accent":    "bright_cyan",
        "success":   "bright_blue",
        "warning":   "yellow",
        "error":     "red",
        "info":      "bright_cyan",
        "muted":     "grey50",
        "banner":    "bright_blue",
        "prompt":    "bright_cyan",
        "highlight": "bold bright_blue",
        "panel_border": "bright_blue",
        "table_header": "bright_blue",
    },
    "purple": {
        "primary":   "bright_magenta",
        "secondary": "magenta",
        "accent":    "bright_magenta",
        "success":   "bright_green",
        "warning":   "yellow",
        "error":     "red",
        "info":      "bright_magenta",
        "muted":     "grey50",
        "banner":    "bright_magenta",
        "prompt":    "bright_magenta",
        "highlight": "bold bright_magenta",
        "panel_border": "magenta",
        "table_header": "magenta",
    },
    "red": {
        "primary":   "bright_red",
        "secondary": "red",
        "accent":    "bright_red",
        "success":   "bright_green",
        "warning":   "yellow",
        "error":     "bright_red",
        "info":      "red",
        "muted":     "grey50",
        "banner":    "bright_red",
        "prompt":    "bright_red",
        "highlight": "bold bright_red",
        "panel_border": "red",
        "table_header": "red",
    },
}

THEME_NAMES = list(THEMES.keys())
DEFAULT_THEME = "classic"


class ThemeManager:
    """Manages the active theme and provides color lookups."""

    def __init__(self, theme_name: str = DEFAULT_THEME) -> None:
        self._name = theme_name if theme_name in THEMES else DEFAULT_THEME
        self._theme = THEMES[self._name]

    @property
    def name(self) -> str:
        return self._name

    def set_theme(self, theme_name: str) -> bool:
        """Switch to a named theme. Returns True on success."""
        if theme_name not in THEMES:
            return False
        self._name = theme_name
        self._theme = THEMES[theme_name]
        return True

    def color(self, role: str) -> str:
        """Return the Rich color string for a semantic role."""
        return self._theme.get(role, "white")

    def styled(self, text: str, role: str) -> str:
        """Return a Rich markup string applying the given role's color."""
        return f"[{self.color(role)}]{text}[/{self.color(role)}]"

    def all_themes(self) -> list:
        return THEME_NAMES
