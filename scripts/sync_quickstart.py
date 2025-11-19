#!/usr/bin/env python3
"""
Synchronise README quick-start snippets with docs/QUICK_START_GUIDE.md.

Usage:
    python scripts/sync_quickstart.py
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "QUICK_START_GUIDE.md"
TARGET = ROOT / "README.md"

SECTIONS = {
    "users": "👩‍💻 Quick Start: Потребители на езика",
    "contributors": "🛠️ Quick Start: Контрибутори",
    "integrators": "🧩 Quick Start: Интегратори (IDE/LSP)",
}


def extract_section(markdown: str, heading: str) -> str:
    pattern = rf"^## {re.escape(heading)}\n(?P<body>.*?)(?=^## |\Z)"
    match = re.search(pattern, markdown, flags=re.MULTILINE | re.DOTALL)
    if not match:
        raise ValueError(f"Не е намерена секция '{heading}' в {SOURCE}")
    block = match.group(0).strip()
    # Понижи heading нивото (## -> ###) за README
    block = block.replace("##", "###", 1)
    return block + "\n"


def replace_between_markers(readme: str, key: str, content: str) -> str:
    pattern = (
        rf"(<!-- quickstart:{key}:start -->)(.*?)(<!-- quickstart:{key}:end -->)"
    )
    replacement = rf"\1\n{content}\3"
    new_readme, count = re.subn(pattern, replacement, readme, flags=re.DOTALL)
    if count != 1:
        raise ValueError(f"Не е намерен маркер за quickstart:{key} в README.md")
    return new_readme


def main() -> None:
    source_markdown = SOURCE.read_text(encoding="utf-8")
    readme_text = TARGET.read_text(encoding="utf-8")

    for key, heading in SECTIONS.items():
        block = extract_section(source_markdown, heading)
        readme_text = replace_between_markers(readme_text, key, block)

    TARGET.write_text(readme_text, encoding="utf-8")
    print("README Quick Start секцията е синхронизирана с docs/QUICK_START_GUIDE.md")


if __name__ == "__main__":
    main()

