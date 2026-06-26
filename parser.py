"""
PxCipher - Parser Module
Handles command-line argument parsing for both interactive shell
commands and pre-launch CLI flags (sys.argv).
"""

import argparse
import sys
from typing import List, Optional


def build_cli_parser() -> argparse.ArgumentParser:
    """
    Build the top-level argument parser for direct CLI invocation.
    Example: python main.py -v  or  PxCipher --no-banner
    """
    parser = argparse.ArgumentParser(
        prog="PxCipher",
        description="PxCipher — Professional Caesar Cipher Toolkit",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  PxCipher                     Launch interactive shell\n"
            "  PxCipher -v                  Show version and exit\n"
            "  PxCipher --no-banner         Skip the startup banner\n"
            "  PxCipher --theme hacker      Launch with Hacker theme\n"
            "  PxCipher --history           Print history and exit\n"
            "  PxCipher --clear-history     Wipe history and exit\n"
            "  PxCipher --stats 'Hello'     Print text stats and exit\n"
            "  PxCipher --benchmark 'Hello' Benchmark encrypt speeds\n"
            "  PxCipher -q                  Quiet mode (no banner)\n"
        ),
    )

    parser.add_argument(
        "-v", "--version", action="store_true",
        help="Print version information and exit",
    )
    parser.add_argument(
        "--no-banner", action="store_true",
        help="Skip the startup ASCII art banner",
    )
    parser.add_argument(
        "-q", "--quiet", action="store_true",
        help="Quiet mode — suppress banner and non-essential output",
    )
    parser.add_argument(
        "--theme", metavar="THEME",
        help="Set the UI theme (classic|hacker|blue|purple|red)",
    )
    parser.add_argument(
        "--history", action="store_true",
        help="Print the last N history entries and exit",
    )
    parser.add_argument(
        "--clear-history", action="store_true",
        help="Clear all history and exit",
    )
    parser.add_argument(
        "--stats", metavar="TEXT",
        help="Print character statistics for TEXT and exit",
    )
    parser.add_argument(
        "--benchmark", metavar="TEXT",
        help="Run encryption benchmark on TEXT and exit",
    )
    parser.add_argument(
        "-o", "--output", metavar="FILE",
        help="Write last result to FILE (use inside the shell or with --stats)",
    )
    return parser


class ShellCommandParser:
    """
    Lightweight parser for interactive shell commands.

    Parses lines like:
      encrypt -o out.txt
      decrypt -k 13
      bruteforce -o result.json
      history export -f csv
    """

    def parse(self, line: str) -> "ParsedCommand":
        tokens = line.strip().split()
        if not tokens:
            return ParsedCommand(cmd="", args=[], flags={})

        cmd = tokens[0].lower()
        remaining = tokens[1:]

        flags: dict = {}
        args: List[str] = []
        i = 0
        while i < len(remaining):
            tok = remaining[i]
            if tok in ("-o", "--output") and i + 1 < len(remaining):
                flags["output"] = remaining[i + 1]
                i += 2
            elif tok in ("-f", "--format") and i + 1 < len(remaining):
                flags["format"] = remaining[i + 1]
                i += 2
            elif tok in ("-k", "--key") and i + 1 < len(remaining):
                flags["key"] = remaining[i + 1]
                i += 2
            elif tok in ("-q", "--quiet"):
                flags["quiet"] = True
                i += 1
            elif tok.startswith("-"):
                i += 1  # unknown flag — skip
            else:
                args.append(tok)
                i += 1

        return ParsedCommand(cmd=cmd, args=args, flags=flags)


class ParsedCommand:
    """Result of a parsed shell command line."""

    def __init__(self, cmd: str, args: List[str], flags: dict) -> None:
        self.cmd = cmd
        self.args = args
        self.flags = flags

    def get(self, flag: str, default=None):
        return self.flags.get(flag, default)
