"""Создаёт CSV-дамп заданного диапазона памяти данных."""

import csv
from pathlib import Path

from .constants import MINIMUM_VALUE
from .memory import MachineState


def write_memory_dump(
    state: MachineState, output_path: Path, start: int, end: int
) -> None:
    """Записывает включительный диапазон адресов и значений в CSV."""
    if start < MINIMUM_VALUE or end < start:
        raise ValueError("ожидается диапазон адресов 0 <= начало <= конец")
    with output_path.open("w", encoding="utf-8", newline="") as output_file:
        writer = csv.writer(output_file, lineterminator="\n")
        writer.writerow(("address", "value"))
        for address in range(start, end + 1):
            writer.writerow((address, state.read_memory(address)))