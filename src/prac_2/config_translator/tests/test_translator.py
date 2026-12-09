import io
import subprocess
import sys
import unittest
from contextlib import redirect_stderr
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

try:
    from src.prac_2.config_translator.common import ConfigError
    from src.prac_2.config_translator.lexer import Lexer
    from src.prac_2.config_translator.main import translate
except ModuleNotFoundError:
    from common import ConfigError
    from lexer import Lexer
    from main import translate


class TranslationTests(unittest.TestCase):
    """Проверяет полный путь трансляции и текстовые ошибки."""

    def assert_error(self, source: str, text: str):
        """Проверяет ConfigError и наличие ожидаемого текста ошибки."""
        with self.assertRaises(ConfigError) as caught:
            translate(source)
        self.assertIn(text, str(caught.exception))

    def test_positive_negative_and_zero_numbers(self):
        """Проверяет положительные и отрицательные числа и ноль."""
        source = "a is 42; b is -7; c is +3; d is 0;"
        self.assertEqual(
            translate(source),
            "a = 42\nb = -7\nc = 3\nd = 0",
        )

    def test_bad_number_formats(self):
        """Проверяет ведущий ноль и неправильное соседство числа и букв."""
        self.assert_error("a is 01;", "ведущий ноль")
        self.assert_error("a is 12abc;", "некорректный идентификатор")
        self.assert_error("a is --1;", "недопустимый символ")

    def test_overflow(self):
        """Проверяет переполнение литерала 64-битного целого числа."""
        self.assert_error("a is 9223372036854775808;", "переполнение")

    def test_names_and_underscores(self):
        """Проверяет обычные имена, знак подчеркивания и недопустимый дефис."""
        self.assertEqual(
            translate("normal is 1; _private is 2; A_z is 3;"),
            "normal = 1\n_private = 2\nA_z = 3",
        )
        self.assert_error("bad-name is 1;", "недопустимый символ")

    def test_comments_at_start_between_and_empty(self):
        """Проверяет обычные и пустые однострочные комментарии."""
        source = "* start\n*\na is 1;\n* middle\nb is 2;\n"
        self.assertEqual(translate(source), "a = 1\nb = 2")

    def test_empty_number_and_nested_arrays(self):
        """Проверяет пустые и многоуровневые вложенные массивы."""
        self.assertEqual(translate("empty is {};"), "empty = []")
        self.assertEqual(
            translate("nested is {1, {2, 3}, {{4}, 5}};"),
            "nested = [1, [2, 3], [[4], 5]]",
        )

    def test_arrays_with_expressions(self):
        """Проверяет вычисление выражений непосредственно внутри массива."""
        source = "a is 2; arr is {?(+ a 3), ?(len {1, 2, 3}), 5};"
        self.assertEqual(translate(source), "a = 2\narr = [5, 3, 5]")

    def test_multiple_expression_nesting(self):
        """Проверяет вложенность нескольких префиксных выражений."""
        source = "a is 2; b is ?(+ ?(+ a 3) ?(+ 4 5));"
        self.assertEqual(translate(source), "a = 2\nb = 14")

    def test_repeated_declaration(self):
        """Проверяет обнаружение повторного объявления константы."""
        self.assert_error("a is 1; a is 2;", "повторное объявление")

    def test_unknown_constant(self):
        """Проверяет обращение к еще не объявленной константе."""
        self.assert_error("a is missing;", "неизвестная константа")

    def test_addition_and_nested_expression(self):
        """Проверяет сложение констант и вложенного выражения."""
        self.assertEqual(
            translate("a is 10; b is ?(+ a 5); c is ?(+ ?(+ b 1) 2);"),
            "a = 10\nb = 15\nc = 18",
        )

    def test_addition_overflow(self):
        """Проверяет переполнение после сложения двух целых чисел."""
        self.assert_error(
            "a is 9223372036854775807; b is ?(+ a 1);",
            "переполнение",
        )

    def test_addition_incompatible_types(self):
        """Проверяет сложение несовместимых типов массива и числа."""
        self.assert_error("a is {1}; b is ?(+ a 1);", "несовместимых")

    def test_len_arrays(self):
        """Проверяет len() для пустого и непустого массива."""
        self.assertEqual(
            translate(
                "empty is {}; a is {1, 2}; n is ?(len a); z is ?(len empty);"
            ),
            "empty = []\na = [1, 2]\nn = 2\nz = 0",
        )

    def test_len_wrong_type_and_arg_count(self):
        """Проверяет len() для числа и без требуемого аргумента."""
        self.assert_error("a is 1; n is ?(len a);", "неподдерживаемому типу")
        self.assert_error("n is ?(len);", "ровно один")

    def test_sort(self):
        """Проверяет sort() для именованного массива и массивного литерала."""
        source = "a is {3, 1, 2}; b is ?(sort a); c is ?(sort {4, 4, -1});"
        self.assertEqual(
            translate(source),
            "a = [3, 1, 2]\nb = [1, 2, 3]\nc = [-1, 4, 4]",
        )

    def test_sort_wrong_type_and_arg_count(self):
        """Проверяет sort() для неверного типа и числа аргументов."""
        self.assert_error("a is 3; b is ?(sort a);", "неподдерживаемому типу")
        self.assert_error("b is ?(sort);", "ровно один")
        self.assert_error("b is ?(sort {1, {2}});", "только массивы чисел")

    def test_missing_semicolon(self):
        """Проверяет обязательную точку с запятой после объявления."""
        self.assert_error("a is 1", "точка с запятой")

    def test_unclosed_braces_and_expressions(self):
        """Проверяет незакрытые скобки и лишнюю скобку выражения."""
        self.assert_error("a is {1, 2;", "ожидаются запятая или }")
        self.assert_error("a is ?(+ 1 2;", "незакрытая скобка")
        self.assert_error("a is ?(+ 1 2));", "точка с запятой")

    def test_extra_separators_and_wrong_order(self):
        """Проверяет лишние запятые и неверный порядок элементов объявления."""
        self.assert_error("a is {1,,2};", "лишний разделитель")
        self.assert_error("a is {1,};", "лишний разделитель")
        self.assert_error("1 is a;", "ожидалось имя")

    def test_unexpected_and_unknown_tokens(self):
        """Проверяет символы, неизвестные функции и сложение."""
        self.assert_error("a is @;", "недопустимый символ")
        self.assert_error("a is ?(unknown 1);", "неизвестная операция")
        self.assert_error("a is ?(+ 1);", "ровно два аргумента")

    def test_lone_plus_in_value(self):
        """Проверяет одиночный плюс в положении значения константы."""
        self.assert_error("a is +;", "ожидалось число")

    def test_comments_do_not_affect_line_number(self):
        """Проверяет номер строки при ошибке после однострочного комментария."""
        with self.assertRaises(ConfigError) as caught:
            translate("* comment\na is 1\n")
        self.assertIn("строка 3", str(caught.exception))


class LexerTests(unittest.TestCase):
    """Проверяет лексер отдельно от полного синтаксического анализа."""

    def test_number_tokens_and_positions(self):
        """Проверяет текст и координаты одного числового токена."""
        tokens = Lexer("x is -12;\n").tokenize()
        number = next(token for token in tokens if token.kind == "NUMBER")
        self.assertEqual(number.text, "-12")
        self.assertEqual((number.line, number.column), (1, 6))


class CliTests(unittest.TestCase):
    """Проверяет реальный запуск main.py как консольной программы."""

    def test_stdin_stdout_success_and_error(self):
        """Проверяет потоки и коды успешного и ошибочного запуска."""
        process = subprocess.run(
            [sys.executable, str(PROJECT_DIR / "main.py")],
            input="a is 7;\n",
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(process.returncode, 0)
        self.assertEqual(process.stdout, "a = 7\n")
        self.assertEqual(process.stderr, "")

        failed = subprocess.run(
            [sys.executable, str(PROJECT_DIR / "main.py")],
            input="a is 1",
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(failed.returncode, 1)
        self.assertEqual(failed.stdout, "")
        self.assertIn("точка с запятой", failed.stderr)


if __name__ == "__main__":
    unittest.main()
