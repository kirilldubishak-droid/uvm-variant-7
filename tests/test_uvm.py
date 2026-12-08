"""Тесты Этапов 1-3: копирование массива и JSON-дамп памяти."""

from pathlib import Path
from src.assembler import assemble_source, format_hex_bytes
from src.dump import save_json_dump
from src.vm import UvmMachine

SPEC_SOURCE = """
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


def test_copy_array_and_dump(tmp_path: Path) -> None:
    """Проверяет копирование массива с адреса 100 на адрес 200."""
    source = (
        "r6 = 100\n"
        "r1 = mem[r6 + 0]\n"
        "mem[200] = r1\n"
        "r1 = mem[r6 + 1]\n"
        "mem[201] = r1\n"
        "r1 = mem[r6 + 2]\n"
        "mem[202] = r1\n"
    )
    _, binary = assemble_source(source)
    machine = UvmMachine()
    machine.data_memory[100] = 11
    machine.data_memory[101] = 22
    machine.data_memory[102] = 33
    machine.run(binary)

    assert machine.data_memory[200:203] == [11, 22, 33]
    dump_path = tmp_path / "copy_dump.json"
    save_json_dump(machine.read_dump(200, 202), str(dump_path))
    assert dump_path.exists()
