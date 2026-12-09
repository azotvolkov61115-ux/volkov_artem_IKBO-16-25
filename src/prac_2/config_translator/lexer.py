try:
    from .common import ConfigError, MIN_INT, MAX_INT, Token
except ImportError:
    from common import ConfigError, MIN_INT, MAX_INT, Token


class Lexer:
    """Разбивает исходный текст на токены и отслеживает координаты."""

    def __init__(self, text: str):
        """Сохраняет текст и устанавливает начальные номер строки и позиции."""
        self.text = text
        self.index = 0
        self.line = 1
        self.column = 1

    def _advance(self) -> str:
        """Читает текущий символ, сдвигает курсор и обновляет координаты."""
        char = self.text[self.index]
        self.index += 1
        if char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return char

    def _peek(self, offset: int = 0) -> str:
        """Показывает символ со смещением, не изменяя курсор лексера."""
        position = self.index + offset
        if position >= len(self.text):
            return ""
        return self.text[position]

    def tokenize(self) -> list[Token]:
        """Проходит текст и возвращает готовую последовательность токенов."""
        tokens: list[Token] = []
        while self.index < len(self.text):
            char = self._peek()
            if char in " \t\r\n":
                self._advance()
                continue
            if char == "*":
                self._skip_comment()
                continue

            line, column = self.line, self.column
            tokens.append(self._read_token(char, line, column))

        tokens.append(Token("EOF", "", self.line, self.column))
        return tokens

    def _read_token(self, char: str, line: int, column: int) -> Token:
        """Распознает одно число, имя или отдельный синтаксический символ."""
        if char.isdigit() or char in "+-" and self._peek(1).isdigit():
            return self._number(line, column)
        if char.isalpha() or char == "_":
            return self._read_name(line, column)
        return self._read_symbol(char, line, column)

    def _read_name(self, line: int, column: int) -> Token:
        """Собирает последовательность букв и символов подчеркивания."""
        text = ""
        while self._peek().isalpha() or self._peek() == "_":
            text += self._advance()
        return Token("NAME", text, line, column)

    def _read_symbol(self, char: str, line: int, column: int) -> Token:
        """Преобразует синтаксический символ в однотипный токен."""
        kinds = {
            "?": "QUESTION",
            "(": "LPAREN",
            ")": "RPAREN",
            "{": "LBRACE",
            "}": "RBRACE",
            "[": "LBRACKET",
            "]": "RBRACKET",
            ",": "COMMA",
            ";": "SEMICOLON",
            "+": "PLUS",
        }
        if char not in kinds:
            raise ConfigError(
                f"недопустимый символ {char!r}",
                line,
                column,
            )
        self._advance()
        return Token(kinds[char], char, line, column)

    def _skip_comment(self) -> None:
        """Пропускает символы однострочного комментария до конца строки."""
        self._advance()
        while self._peek() and self._peek() != "\n":
            self._advance()

    def _number(self, line: int, column: int) -> Token:
        """Читает, проверяет и преобразует целое число в токен NUMBER."""
        sign = self._read_sign()
        digits = self._read_digits()
        self._validate_digits(digits, line, column)

        text = sign + digits
        value = int(text)
        self._validate_integer(value, line, column)
        self._validate_number_tail(line, column)
        return Token("NUMBER", text, line, column)

    def _read_sign(self) -> str:
        """Возвращает знак числа или пустую строку для положительного числа."""
        if self._peek() in "+-":
            return self._advance()
        return ""

    def _read_digits(self) -> str:
        """Считывает подряд все десятичные цифры числа."""
        digits = ""
        while self._peek().isdigit():
            digits += self._advance()
        return digits

    def _validate_digits(
        self,
        digits: str,
        line: int,
        column: int,
    ) -> None:
        """Запрещает ведущий ноль в числе из нескольких цифр."""
        if len(digits) > 1 and digits.startswith("0"):
            raise ConfigError(
                "некорректное число: ведущий ноль недопустим", line, column
            )

    def _validate_integer(
        self,
        value: int,
        line: int,
        column: int,
    ) -> None:
        """Проверяет вхождение целого числа в допустимый диапазон."""
        if value < MIN_INT or value > MAX_INT:
            raise ConfigError("переполнение целого числа", line, column)

    def _validate_number_tail(self, line: int, column: int) -> None:
        """Проверяет, что после числа нет недопустимого идентификатора."""
        if self._peek().isalpha() or self._peek() == "_":
            raise ConfigError(
                "некорректный идентификатор рядом с числом", line, column
            )
        if self._peek() and self._peek().isdigit():
            raise ConfigError("некорректное число", line, column)
