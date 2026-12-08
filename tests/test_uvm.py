"""Тесты Этапов 1-2: поля промежуточного кода и байтовый формат."""

from src.assembler import assemble_source, format_hex_bytes

SPEC_SOURCE = """
# Тесты спецификации Варианта 7
r2 = 442
r5 = mem[r6 + 112]
mem[899] = r6
mem[r0] = sgn(r1)
"""


def test_spec_fields_and_bytes() -> None:
    """Сверяет промежуточные поля и байты с примерами спецификации."""
    ir_list, binary = assemble_source(SPEC_SOURCE)
    assert ir_list == [
        {"A": 12, "B": 2, "C": 442},
        {"A": 15, "B": 5, "C": 6, "D": 112},
        {"A": 24, "B": 899, "C": 6},
        {"A": 3, "B": 0, "C": 1},
    ]
    expected = (
        "0x4C, 0xBA, 0x01, "
        "0xAF, 0x86, 0x03, "
        "0x78, 0x70, 0x00, 0x03, "
        "0x03, 0x01"
    )
    assert format_hex_bytes(binary) == expected
