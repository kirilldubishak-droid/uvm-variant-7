"""Парсер алгебраического языка ассемблера в промежуточное представление."""

import re
from typing import Dict, List
from src.spec import OP_LOAD_CONST, OP_LOAD_MEM, OP_SGN, OP_STORE_MEM

RE_CONST = re.compile(r"^r(\d+)\s*=\s*(-?\d+)$")
RE_LOAD = re.compile(r"^r(\d+)\s*=\s*mem\[r(\d+)\s*\+\s*(\d+)\]$")
RE_STORE = re.compile(r"^mem\[(\d+)\]\s*=\s*r(\d+)$")
RE_SGN = re.compile(r"^mem\[r(\d+)\]\s*=\s*sgn\(r(\d+)\)$")
COMMENT_TOKENS = ("#", "//")


def strip_comment(line: str) -> str:
    """Удаляет однострочный комментарий и краевые пробелы."""
    cleaned = line
    for token in COMMENT_TOKENS:
        if token in cleaned:
            cleaned = cleaned.split(token, 1)[0]
    return cleaned.strip()


def parse_statement(stmt: str, line_no: int) -> Dict[str, int]:
    """Преобразует одну инструкцию в словарь полей промежуточного кода."""
    if match := RE_CONST.match(stmt):
        return {
            "A": OP_LOAD_CONST,
            "B": int(match.group(1)),
            "C": int(match.group(2)),
        }
    if match := RE_LOAD.match(stmt):
        return {
            "A": OP_LOAD_MEM,
            "B": int(match.group(1)),
            "C": int(match.group(2)),
            "D": int(match.group(3)),
        }
    if match := RE_STORE.match(stmt):
        return {
            "A": OP_STORE_MEM,
            "B": int(match.group(1)),
            "C": int(match.group(2)),
        }
    if match := RE_SGN.match(stmt):
        return {
            "A": OP_SGN,
            "B": int(match.group(1)),
            "C": int(match.group(2)),
        }
    raise SyntaxError(f"Строка {line_no}: неверная команда '{stmt}'")


def parse_program(source: str) -> List[Dict[str, int]]:
    """Разбирает весь текст программы в список словарей команд."""
    program: List[Dict[str, int]] = []
    for idx, raw_line in enumerate(source.splitlines(), start=1):
        clean_line = strip_comment(raw_line)
        if clean_line:
            program.append(parse_statement(clean_line, idx))
    return program
