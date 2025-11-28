# -*- coding: utf-8 -*-
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict


class StdLoader:
    """
    Прост файлов loader за стандартната библиотека на ЖАР.
    Зарежда .zhar файлове като текстови модули и ги подава на компилатора.
    Имена на модули са на кирилица и съвпадат с имена на директории/файлове.
    """

    def __init__(self, std_path: Path):
        self.std_path = Path(std_path).resolve()
        self.cache: Dict[str, Any] = {}

    def _find_file(self, name: str) -> Path | None:
        # 1) std/<име>.zhar
        direct = self.std_path / f"{name}.zhar"
        if direct.exists():
            return direct
        # 2) std/<име>/модул.zhar
        nested = self.std_path / name / "модул.zhar"
        if nested.exists():
            return nested
        # 3) std/<папка>/index.zhar (ако решиш такъв стил)
        idx = self.std_path / name / "index.zhar"
        if idx.exists():
            return idx
        return None

    def load_source(self, name: str) -> str:
        """Връща сорс кода на модула като текст (UTF-8)."""
        if name in self.cache and isinstance(self.cache[name], str):
            return str(self.cache[name])  # вече компилиран/прочетен сорс
        path = self._find_file(name)
        if not path:
            raise FileNotFoundError(f"Няма std модул: {name!r} в {self.std_path}")
        src = path.read_text(encoding="utf-8")
        self.cache[name] = src
        return src
