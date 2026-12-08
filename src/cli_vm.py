"""CLI-утилита интерпретатора УВМ для Варианта № 7."""

import argparse
import sys
from pathlib import Path
from src.dump import save_json_dump
from src.vm import UvmMachine

RANGE_PARTS_COUNT = 2


def parse_range(range_arg: str) -> tuple[int, int]:
    """Разбирает строку диапазона адресов вида start:end."""
    parts = range_arg.split(":", 1)
    if len(parts) != RANGE_PARTS_COUNT:
        raise ValueError("Диапазон адресов должен иметь вид start:end")
    return int(parts[0]), int(parts[1])


def build_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки интерпретатора."""
    parser = argparse.ArgumentParser(
        description="Интерпретатор УВМ (Вариант 7)"
    )
    parser.add_argument("binary_path", help="Путь к бинарному файлу")
    parser.add_argument("dump_path", help="Путь к JSON-файлу дампа памяти")
    parser.add_argument("addr_range", help="Диапазон адресов вида start:end")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Запускает интерпретатор и записывает дамп памяти в JSON."""
    args = build_parser().parse_args(argv)
    start_addr, end_addr = parse_range(args.addr_range)
    binary = Path(args.binary_path).read_bytes()

    machine = UvmMachine()
    machine.run(binary)
    dump_map = machine.read_dump(start_addr, end_addr)
    save_json_dump(dump_map, args.dump_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
