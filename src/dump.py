"""Сохранение дампа памяти УВМ в формате JSON."""

import json
from pathlib import Path
from typing import Dict

INDENT_SPACES = 2


def save_json_dump(dump_map: Dict[str, int], file_path: str) -> None:
    """Записывает дамп памяти в JSON-файл."""
    target = Path(file_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(dump_map, indent=INDENT_SPACES, ensure_ascii=False)
    target.write_text(payload, encoding="utf-8")
