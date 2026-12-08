"""CLI-утилита ассемблера для Варианта № 7 (Этап 2)."""

import argparse
import sys
from pathlib import Path
from src.assembler import assemble_source, format_hex_bytes


def build_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки ассемблера."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ (Вариант 7)")
    parser.add_argument("input_path", help="Путь к исходному файлу программы")
    parser.add_argument("output_path", help="Путь к двоичному файлу-результату")
    parser.add_argument(
        "--test",
        action="store_true",
        help="Режим тестирования: вывод байтового формата",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Запускает ассемблер и сохраняет двоичный файл."""
    args = build_parser().parse_args(argv)
    source = Path(args.input_path).read_text(encoding="utf-8")
    ir_list, binary = assemble_source(source)

    out_file = Path(args.output_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_bytes(binary)

    print(f"Ассемблировано команд: {len(ir_list)}")
    if args.test:
        print(format_hex_bytes(binary))
    return 0


if __name__ == "__main__":
    sys.exit(main())
