"""Проверки циклического сдвига влево в УВМ."""

import unittest
from pathlib import Path

from src.prac_3.assembler import parse_source
from src.prac_3.decoder import decode_program
from src.prac_3.interpreter import execute_program, rotate_left
from src.prac_3.machine_code import encode_program


class RotateTests(unittest.TestCase):
    """Проверяет разрядность операции и сохранение результата."""

    def test_rotate_program_saves_result(self):
        """Сохраняет результат rol(13, 4) в ячейку памяти 20."""
        project_path = Path(__file__).resolve().parents[2]
        source_path = project_path / "src/prac_3/examples/rotate_test.asm"
        instructions = parse_source(source_path.read_text(encoding="utf-8"))
        decoded = decode_program(encode_program(instructions))
        state = execute_program(decoded)
        self.assertEqual(state.read_memory(20), 208)

    def test_rotation_wraps_and_normalizes_count(self):
        """Проверяет перенос старшего бита и кратность ширине слова."""
        self.assertEqual(rotate_left(0x80000001, 1), 3)
        self.assertEqual(rotate_left(13, 32), 13)


if __name__ == "__main__":
    unittest.main()