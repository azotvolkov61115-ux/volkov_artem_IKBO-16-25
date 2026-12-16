"""Проверки декодирования, исполнения и CSV-дампа УВМ."""

import tempfile
import unittest
from pathlib import Path

from src.prac_3.assembler import parse_source
from src.prac_3.decoder import decode_program
from src.prac_3.dump import write_memory_dump
from src.prac_3.interpreter import execute_program
from src.prac_3.machine_code import encode_program


class InterpreterTests(unittest.TestCase):
    """Проверяет копирование значений и формат дампа памяти."""

    def test_copy_array_and_csv_dump(self):
        """Копирует три элемента и сравнивает сформированный CSV."""
        project_path = Path(__file__).resolve().parents[2]
        source_path = project_path / "src/prac_3/examples/copy_array.asm"
        instructions = parse_source(source_path.read_text(encoding="utf-8"))
        decoded = decode_program(encode_program(instructions))
        state = execute_program(decoded)
        self.assertEqual(
            [state.read_memory(address) for address in range(20, 23)],
            [17, 34, 51],
        )
        with tempfile.TemporaryDirectory() as temporary_directory:
            dump_path = Path(temporary_directory) / "memory.csv"
            write_memory_dump(state, dump_path, 20, 22)
            self.assertEqual(
                dump_path.read_text(encoding="utf-8"),
                "address,value\n20,17\n21,34\n22,51\n",
            )

    def test_decoder_rejects_incomplete_word(self):
        """Не принимает машинный файл с неполной командой."""
        with self.assertRaisesRegex(ValueError, "кратен 5"):
            decode_program(b"\x00\x00")


if __name__ == "__main__":
    unittest.main()