"""Проверки парсера и промежуточного представления УВМ."""

import unittest

from src.prac_3.assembler import AssemblyError, parse_source
from src.prac_3.instructions import Instruction


class AssemblerParserTests(unittest.TestCase):
    """Проверяет четыре формы инструкций и границы полей."""

    def test_reference_instructions(self):
        """Проверяет команды из эталонных примеров спецификации."""
        instructions = parse_source(
            "r11 = 727\nr9 = mem[585]\n"
            "mem[r22] = r21\nr4 = rol(r30, mem[r13])"
        )
        self.assertEqual(
            instructions,
            [
                Instruction("load_constant", 13, 11, 727),
                Instruction("read_memory", 59, 9, 585),
                Instruction("write_memory", 2, 21, 22),
                Instruction("rotate_left", 24, 30, 13, 4),
            ],
        )

    def test_invalid_register_and_constant(self):
        """Отклоняет значения, не помещающиеся в поля команд."""
        for source in ("r32 = 1", "r0 = 8192", "r1 = mem[134217728]"):
            with self.subTest(source=source):
                with self.assertRaises(AssemblyError):
                    parse_source(source)

    def test_error_has_source_line(self):
        """Добавляет номер строки к диагностике парсера."""
        with self.assertRaisesRegex(AssemblyError, "строка 2"):
            parse_source("\nr2 = unknown")


if __name__ == "__main__":
    unittest.main()