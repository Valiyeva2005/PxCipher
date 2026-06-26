"""
PxCipher - Stats Module
Computes and returns character-level statistics for a given text.
"""

from dataclasses import dataclass
from typing import Dict


@dataclass
class TextStats:
    """Holds statistical breakdown of a text string."""
    total: int
    letters: int
    uppercase: int
    lowercase: int
    digits: int
    symbols: int
    spaces: int
    unique_chars: int
    char_freq: Dict[str, int]

    def as_dict(self) -> dict:
        return {
            "total_characters": self.total,
            "letters": self.letters,
            "uppercase": self.uppercase,
            "lowercase": self.lowercase,
            "digits": self.digits,
            "symbols": self.symbols,
            "spaces": self.spaces,
            "unique_characters": self.unique_chars,
        }


def compute_stats(text: str) -> TextStats:
    """
    Analyse a string and return a TextStats object.

    Args:
        text: The string to analyse.

    Returns:
        A TextStats dataclass instance.
    """
    char_freq: Dict[str, int] = {}
    upper = lower = digits = symbols = spaces = 0

    for ch in text:
        char_freq[ch] = char_freq.get(ch, 0) + 1
        if ch.isupper():
            upper += 1
        elif ch.islower():
            lower += 1
        elif ch.isdigit():
            digits += 1
        elif ch == " ":
            spaces += 1
        else:
            symbols += 1

    letters = upper + lower
    return TextStats(
        total=len(text),
        letters=letters,
        uppercase=upper,
        lowercase=lower,
        digits=digits,
        symbols=symbols,
        spaces=spaces,
        unique_chars=len(char_freq),
        char_freq=char_freq,
    )
