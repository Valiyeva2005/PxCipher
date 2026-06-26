# PxCipher — Professional Caesar Cipher Toolkit

```
██████╗ ██╗  ██╗ ██████╗██╗██████╗ ██╗  ██╗███████╗██████╗
██╔══██╗╚██╗██╔╝██╔════╝██║██╔══██╗██║  ██║██╔════╝██╔══██╗
██████╔╝ ╚███╔╝ ██║     ██║██████╔╝███████║█████╗  ██████╔╝
██╔═══╝  ██╔██╗ ██║     ██║██╔═══╝ ██╔══██║██╔══╝  ██╔══██╗
██║     ██╔╝ ██╗╚██████╗██║██║     ██║  ██║███████╗██║  ██║
╚═╝     ╚═╝  ╚═╝ ╚═════╝╚═╝╚═╝     ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
```

**PxCipher v1.0** | Developed by Pixel | MIT License

---

## Overview

PxCipher is a professional terminal-based Caesar Cipher toolkit designed to look and feel like real cybersecurity tools such as Nmap, Metasploit, and Hashcat.

Features a rich interactive shell with colored output, tables, panels, progress bars, brute-force analysis, wordlist management, operation history, multi-format export, and a fully themeable UI.

---

## Requirements

- Python 3.11+
- `rich` library

---

## Installation

### 1. Clone or download

```bash
git clone https://github.com/pixel/PxCipher.git
cd PxCipher
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. (Optional) Make globally accessible

```bash
# Linux / macOS
alias PxCipher="python /path/to/PxCipher/main.py"

# Or create a wrapper script in /usr/local/bin:
echo '#!/bin/bash
python3 /path/to/PxCipher/main.py "$@"' | sudo tee /usr/local/bin/PxCipher
sudo chmod +x /usr/local/bin/PxCipher
```

---

## Usage

### Launch the interactive shell

```bash
python main.py
```

You will see the banner and enter the shell:

```
PxCipher >
```

### CLI flags (one-shot mode)

| Flag | Description |
|---|---|
| `-h`, `--help` | Show help and exit |
| `-v`, `--version` | Print version and exit |
| `--no-banner` | Skip the ASCII art banner |
| `-q`, `--quiet` | Quiet mode (no banner) |
| `--theme THEME` | Start with a specific theme |
| `--history` | Print last 50 history entries and exit |
| `--clear-history` | Wipe all history and exit |
| `--stats "TEXT"` | Print character statistics for TEXT and exit |
| `--benchmark "TEXT"` | Run encryption benchmark and exit |
| `-o FILE` | Save output to FILE |

```bash
python main.py -v
python main.py --no-banner
python main.py --theme hacker
python main.py --stats "Hello World"
python main.py --benchmark "The quick brown fox"
python main.py --history
python main.py --clear-history
```

---

## Shell Commands

| Command | Aliases | Description |
|---|---|---|
| `help` | `h`, `?` | Show help with examples |
| `encrypt` | `enc` | Encrypt a message |
| `decrypt` | `dec` | Decrypt a message |
| `bruteforce` | `bf`, `brute` | Try all 25 shift keys |
| `history` | `hist` | View operation history |
| `history clear` | | Delete all history |
| `history export` | | Export history to txt/json/csv |
| `wordlists` | `wl` | Manage shift-key wordlists |
| `settings` | `set` | View and change settings |
| `stats` | | Character statistics |
| `benchmark` | `bench` | Benchmark encryption speed |
| `banner` | | Redisplay the startup banner |
| `about` | | Developer and library info |
| `version` | `ver` | Show version |
| `clear` | `cls` | Clear the terminal |
| `exit` | `quit`, `q` | Exit PxCipher |

### Inline flags (encrypt / decrypt)

```
encrypt -o output.txt -f json
decrypt -o result.csv -f csv
bruteforce -o candidates.txt
```

---

## Features

### Encryption / Decryption
- Caesar Cipher with shift keys 0–25
- Uppercase and lowercase letters rotate independently
- Digits, symbols, and whitespace are preserved
- Supports reading from files: `encrypt input.txt`

### Brute Force
- Tries all 25 shift keys automatically
- Heuristic English-language scoring highlights the most likely candidate
- Results displayed in a ranked table
- Exportable to txt / json / csv

### History
- Every operation is logged to `history/history.log`
- Stores date, time, mode, input, shift, and output
- Commands: `history`, `history clear`, `history export`

### Wordlist Manager
- Three built-in lists: `common.txt`, `advanced.txt`, `custom.txt`
- Shift keys used during encrypt/decrypt are auto-saved to `advanced.txt`
- No duplicates, auto-sorted, invalid values ignored
- Import/export wordlists, create custom lists

### Export
- Supports `txt`, `json`, and `csv` formats
- Results saved to `exports/` with timestamps (auto-naming)
- Custom paths supported via `-o` flag

### Statistics
- Total characters, letters, uppercase, lowercase, digits, symbols, spaces
- Unique character count, top character frequency

### Benchmark
- Measures encryption/decryption time in microseconds or milliseconds
- Tests multiple shift keys in one run

### Themes
| Theme | Description |
|---|---|
| `classic` | Cyan — the default |
| `hacker` | Bright green — Matrix style |
| `blue` | Blue/cyan — cool and crisp |
| `purple` | Magenta — elegant |
| `red` | Red — aggressive |

Change theme: `settings` → change `theme` → restart, or use `--theme` flag.

### Settings

| Key | Default | Description |
|---|---|---|
| `theme` | classic | UI color theme |
| `show_banner` | true | Show ASCII art on startup |
| `show_timestamps` | true | Log timestamps in history |
| `auto_save_history` | true | Auto-log operations |
| `auto_save_keys` | true | Save used shift keys to advanced.txt |
| `accent_color` | (empty) | Override accent color |
| `default_cipher` | caesar | Active cipher algorithm |

Settings are persisted to `.pxcipher_settings.json`.

---

## Project Structure

```
PxCipher/
├── main.py          Entry point — CLI arg parsing, shell launch
├── cli.py           Interactive shell — command dispatch, Rich UI
├── banner.py        ASCII art banner and version info
├── cipher.py        Caesar Cipher core (encrypt/decrypt), cipher registry
├── bruteforce.py    Brute-force engine + English-language scorer
├── history.py       History logging, reading, clearing, exporting
├── wordlists.py     Shift-key wordlist CRUD and import/export
├── settings.py      Settings persistence (JSON)
├── parser.py        CLI argument parser + shell command parser
├── export.py        Multi-format result export (txt/json/csv)
├── stats.py         Character statistics engine
├── themes.py        Theme definitions and ThemeManager
├── utils.py         Shared helpers (parse_shift, read_file, format_ms…)
├── wordlists/
│   ├── common.txt   Built-in common shift keys
│   ├── advanced.txt Auto-populated from used keys
│   └── custom.txt   User-defined keys
├── history/
│   └── history.log  Operation log
├── exports/         Auto-named export files
├── requirements.txt Python dependencies
└── README.md        This file
```

---

## Extending PxCipher

The architecture is designed to make adding new cipher algorithms trivial:

1. Create a new class implementing `encrypt(text, key)` and `decrypt(text, key)`.
2. Register it in `cipher.py`'s `CIPHER_REGISTRY`.
3. Expose it via the `settings` command (`default_cipher`).

Planned future algorithms:
- Vigenère Cipher
- ROT13
- Affine Cipher
- Playfair Cipher
- AES / DES / RSA
- SHA utilities
- Base64 encoder/decoder

---

## License

MIT License — © Pixel 2024
