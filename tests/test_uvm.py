"""Тесты Этапа 1: разбор программы в промежуточное представление."""

from src.assembler import parse_program

SPEC_SOURCE = """
# Тесты спецификации Варианта 7
r2 = 442
r5 = mem[r6 + 112]
mem[899] = r6
mem[r0] = sgn(r1)
"""


def test_parse_spec_fields() -> None:
    """Проверяет соответствие полей и значений тестам спецификации."""
    ir_list = parse_program(SPEC_SOURCE)
    assert ir_list == [
        {"A": 12, "B": 2, "C": 442},
        {"A": 15, "B": 5, "C": 6, "D": 112},
        {"A": 24, "B": 899, "C": 6},
        {"A": 3, "B": 0, "C": 1},
    ]
