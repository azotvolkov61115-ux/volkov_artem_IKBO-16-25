#!/usr/bin/env python3
import sys

from common import ConfigError
from evaluator import Evaluator
from lexer import Lexer
from parser import Parser
from toml_generator import TomlGenerator


def translate(source: str) -> str:
    """Проводит весь путь преобразования текста в готовую строку TOML."""
    tokens = Lexer(source).tokenize()
    declarations = Parser(tokens).parse()
    values = Evaluator().evaluate(declarations)
    return TomlGenerator().generate(values)


def main() -> int:
    """Читает stdin, запускает трансляцию и печатает stdout или ошибку stderr."""
    source = sys.stdin.read()
    try:
        result = translate(source)
    except ConfigError as error:
        print(str(error), file=sys.stderr)
        return 1

    if result:
        sys.stdout.write(result + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
