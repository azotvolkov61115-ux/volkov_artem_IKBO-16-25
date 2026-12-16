"""Командная строка ассемблера учебной виртуальной машины."""

import argparse
import sys
from pathlib import Path

from .assembler import AssemblyError, parse_source


def format_fields(instruction) -> str:
    """Форматирует поля промежуточной команды для тестового режима."""
    fields = f"A={instruction.a} B={instruction.b} C={instruction.c}"
    if instruction.d is not None:
        fields += f" D={instruction.d}"
    return fields


def main() -> int:
    """Читает аргументы CLI и выводит разобранные поля команд."""
    argument_parser = argparse.ArgumentParser(description="Ассемблер УВМ")
    argument_parser.add_argument("source", type=Path)
    argument_parser.add_argument("output", type=Path)
    argument_parser.add_argument("--test", action="store_true")
    arguments = argument_parser.parse_args()
    try:
        source = arguments.source.read_text(encoding="utf-8")
        instructions = parse_source(source)
    except (OSError, AssemblyError) as error:
        print(str(error), file=sys.stderr)
        return 1

    if arguments.test:
        for instruction in instructions:
            print(format_fields(instruction))
    else:
        print(f"Разобрано команд: {len(instructions)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())