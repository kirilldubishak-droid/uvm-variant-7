"""Полный набор тестов (Этапы 1-5) для УВМ Варианта № 7."""

from pathlib import Path
from src.assembler import assemble_source, format_hex_bytes
from src.dump import save_json_dump
from src.vm import UvmMachine


def _build_vector10_program(base_addr: int, length: int) -> str:
    """Генерирует программу поэлементного sgn() для вектора."""
    lines = [f"r6 = {base_addr}"]
    for idx in range(length):
        lines.append(f"r1 = mem[r6 + {idx}]")
        lines.append(f"r0 = {base_addr + idx}")
        lines.append("mem[r0] = sgn(r1)")
    return "\n".join(lines) + "\n"


def test_spec_fields_and_bytes() -> None:
    """Сверяет промежуточные поля и байты с примерами спецификации."""
    source = (
        "r2 = 442\n"
        "r5 = mem[r6 + 112]\n"
        "mem[899] = r6\n"
        "mem[r0] = sgn(r1)\n"
    )
    ir_list, binary = assemble_source(source)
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


def test_vector10_sgn_in_place(tmp_path: Path) -> None:
    """Тестовая задача Этапа 5: sgn() над вектором длины 10."""
    base_addr = 100
    sample = [-15, 0, 42, -1, 99, 0, 7, -8, 12, 0]
    program = _build_vector10_program(base_addr, len(sample))
    _, binary = assemble_source(program)

    machine = UvmMachine()
    for idx, val in enumerate(sample):
        machine.data_memory[base_addr + idx] = val
    machine.run(binary)

    expected = [-1, 0, 1, -1, 1, 0, 1, -1, 1, 0]
    assert machine.data_memory[base_addr : base_addr + len(sample)] == expected

    dump_path = tmp_path / "vector10_dump.json"
    save_json_dump(machine.read_dump(100, 109), str(dump_path))
    assert dump_path.exists()


def test_three_additional_examples() -> None:
    """Проверяет три примера вычислений над различными наборами данных."""
    datasets = [
        ([5, 10, 15], [1, 1, 1]),
        ([0, 0, 0], [0, 0, 0]),
        ([-4, 0, 9], [-1, 0, 1]),
    ]
    for values, expected in datasets:
        program = _build_vector10_program(400, len(values))
        _, binary = assemble_source(program)
        machine = UvmMachine()
        for idx, val in enumerate(values):
            machine.data_memory[400 + idx] = val
        machine.run(binary)
        assert machine.data_memory[400 : 400 + len(values)] == expected
