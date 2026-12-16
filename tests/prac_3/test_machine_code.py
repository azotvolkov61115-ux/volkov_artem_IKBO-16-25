"""Проверки кодирования эталонных команд УВМ."""

import unittest

from src.prac_3.assembler import parse_source
from src.prac_3.machine_code import encode_program


class MachineCodeTests(unittest.TestCase):
    """Сверяет коды команд с последовательностями из спецификации."""

    def test_reference_machine_code(self):
        """Кодирует четыре эталонные инструкции в заданный little-endian."""
        instructions = parse_source(
            "r11 = 727\nr9 = mem[585]\n"
            "mem[r22] = r21\nr4 = rol(r30, mem[r13])"
        )
        self.assertEqual(
            encode_program(instructions),
            bytes.fromhex(
                "CD BA 16 00 00 "
                "7B 4A 12 00 00 "
                "42 B5 00 00 00 "
                "98 6F 04 00 00"
            ),
        )


if __name__ == "__main__":
    unittest.main()