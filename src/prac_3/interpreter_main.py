"""Командная строка интерпретатора учебной виртуальной машины."""

import argparse
import sys
from pathlib import Path

from .constants import MINIMUM_VALUE
from .decoder import decode_program
from .dump import write_memory_dump
from .interpreter import execute_program


def parse_address_range(value: str) -> tuple[int, int]:
    """Разбирает диапазон CSV в формате начало:конец."""
    try:
        start_text, end_text = value.split(":", maxsplit=1)
        start = int(start_text)
        end = int(end_text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            "диапазон должен иметь формат начало:конец"
        ) from error
    if start < MINIMUM_VALUE or end < start:
        raise argparse.ArgumentTypeError("некорректный диапазон адресов")
    return start, end


def main() -> int:
    """Читает машинный файл, выполняет его и сохраняет CSV-дамп."""
    argument_parser = argparse.ArgumentParser(description="Интерпретатор УВМ")
    argument_parser.add_argument("program", type=Path)
    argument_parser.add_argument("csv_dump", type=Path)
    argument_parser.add_argument("address_range", type=parse_address_range)
    arguments = argument_parser.parse_args()
    try:
        instructions = decode_program(arguments.program.read_bytes())
        state = execute_program(instructions)
        start, end = arguments.address_range
        write_memory_dump(state, arguments.csv_dump, start, end)
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1
    print(f"Выполнено команд: {len(instructions)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())