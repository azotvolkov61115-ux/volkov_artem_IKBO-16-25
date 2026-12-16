"""Проверки трёх примеров поэлементного вращения векторов."""

import tempfile
import unittest
from pathlib import Path

from src.prac_3.assembler import parse_source
from src.prac_3.decoder import decode_program
from src.prac_3.dump import write_memory_dump
from src.prac_3.interpreter import execute_program
from src.prac_3.machine_code import encode_program


PROJECT_PATH = Path(__file__).resolve().parents[2]
EXAMPLES_PATH = PROJECT_PATH / "src/prac_3/examples"


class VectorRotationTests(unittest.TestCase):
    """Сравнивает все вычисленные векторы с CSV-образцами."""

    def test_three_vector_examples(self):
        """Собирает и выполняет каждый из трёх исходников."""
        for case_number in range(1, 4):
            with self.subTest(case=case_number):
                self.assert_example_matches_dump(case_number)

    def assert_example_matches_dump(self, case_number: int) -> None:
        """Проверяет машинное выполнение по ожидаемому CSV-дампу."""
        source_path = EXAMPLES_PATH / f"vector_case_{case_number}.asm"
        expected_path = EXAMPLES_PATH / (
            f"vector_case_{case_number}.expected.csv"
        )
        source = source_path.read_text(encoding="utf-8")
        instructions = parse_source(source)
        machine_code = encode_program(instructions)
        decoded = decode_program(machine_code)
        state = execute_program(decoded)
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_path = Path(temporary_directory) / "memory.csv"
            write_memory_dump(state, output_path, 200, 204)
            expected = expected_path.read_text(encoding="utf-8")
            actual_rows = output_path.read_text(encoding="utf-8").splitlines()
            expected_rows = expected.splitlines()
            self.assertEqual(actual_rows, expected_rows)


if __name__ == "__main__":
    unittest.main()