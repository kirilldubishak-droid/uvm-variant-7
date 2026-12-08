"""Парсер алгебраического языка ассемблера и кодировщик машинного кода."""

import re
from typing import Dict, List, Tuple
from src.spec import (
    BYTE_ORDER,
    BYTE_WIDTH_HEX,
    MASK_3_BIT,
    MASK_5_BIT,
    MASK_7_BIT,
    MASK_13_BIT,
    MASK_18_BIT,
    OP_LOAD_CONST,
    OP_LOAD_MEM,
    OP_SGN,
    OP_STORE_MEM,
    SHIFT_B_5,
    SHIFT_C_8,
    SHIFT_C_23,
    SHIFT_D_11,
    SIZE_LOAD_CONST,
    SIZE_LOAD_MEM,
    SIZE_SGN,
    SIZE_STORE_MEM,
)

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
    """Преобразует одну инструкцию в промежуточное представление."""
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


def _pack_word(instr: Dict[str, int]) -> Tuple[int, int]:
    """Собирает целочисленное битовое слово и размер команды в байтах."""
    opcode = instr["A"]
    if opcode == OP_LOAD_CONST:
        word = (
            (opcode & MASK_5_BIT)
            | ((instr["B"] & MASK_3_BIT) << SHIFT_B_5)
            | ((instr["C"] & MASK_13_BIT) << SHIFT_C_8)
        )
        return word, SIZE_LOAD_CONST
    if opcode == OP_LOAD_MEM:
        word = (
            (opcode & MASK_5_BIT)
            | ((instr["B"] & MASK_3_BIT) << SHIFT_B_5)
            | ((instr["C"] & MASK_3_BIT) << SHIFT_C_8)
            | ((instr["D"] & MASK_7_BIT) << SHIFT_D_11)
        )
        return word, SIZE_LOAD_MEM
    if opcode == OP_STORE_MEM:
        word = (
            (opcode & MASK_5_BIT)
            | ((instr["B"] & MASK_18_BIT) << SHIFT_B_5)
            | ((instr["C"] & MASK_3_BIT) << SHIFT_C_23)
        )
        return word, SIZE_STORE_MEM
    if opcode == OP_SGN:
        word = (
            (opcode & MASK_5_BIT)
            | ((instr["B"] & MASK_3_BIT) << SHIFT_B_5)
            | ((instr["C"] & MASK_3_BIT) << SHIFT_C_8)
        )
        return word, SIZE_SGN
    raise ValueError(f"Неподдерживаемый код операции: {opcode}")


def encode_instruction(instr: Dict[str, int]) -> bytes:
    """Кодирует инструкцию промежуточного представления в байты."""
    word, byte_len = _pack_word(instr)
    return word.to_bytes(byte_len, byteorder=BYTE_ORDER)


def assemble_source(source: str) -> Tuple[List[Dict[str, int]], bytes]:
    """Выполняет полный цикл ассемблирования: текст -> IR -> байты."""
    ir_list = parse_program(source)
    binary = b"".join(encode_instruction(item) for item in ir_list)
    return ir_list, binary


def format_hex_bytes(binary: bytes) -> str:
    """Форматирует последовательность байтов в виде 0x4C, 0xBA, 0x01."""
    parts = [f"0x{val:0{BYTE_WIDTH_HEX}X}" for val in binary]
    return ", ".join(parts)
