"""CLI-утилита ассемблера для Варианта № 7 (Этап 1)."""

import argparse
import sys
from pathlib import Path
from src.assembler import parse_program


def build_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки ассемблера."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ (Вариант 7)")
    parser.add_argument("input_path", help="Путь к исходному файлу программы")
    parser.add_argument("output_path", help="Путь к двоичному файлу-результату")
    parser.add_argument(
        "--test",
        action="store_true",
        help="Режим тестирования: вывод промежуточного представления",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Запускает разбор программы в промежуточное представление."""
    args = build_parser().parse_args(argv)
    source = Path(args.input_path).read_text(encoding="utf-8")
    ir_list = parse_program(source)
    if args.test:
        for item in ir_list:
            print(item)
    return 0


if __name__ == "__main__":
    sys.exit(main())
