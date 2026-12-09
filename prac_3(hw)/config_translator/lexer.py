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
        """Проходит текст, пропускает пробелы и комментарии и возвращает токены."""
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
            if char.isdigit() or char in "+-" and self._peek(1).isdigit():
                tokens.append(self._number(line, column))
            elif char.isalpha() or char == "_":
                text = ""
                while self._peek().isalpha() or self._peek() == "_":
                    text += self._advance()
                tokens.append(Token("NAME", text, line, column))
            elif char == "?":
                self._advance()
                tokens.append(Token("QUESTION", "?", line, column))
            elif char == "(":
                self._advance()
                tokens.append(Token("LPAREN", "(", line, column))
            elif char == ")":
                self._advance()
                tokens.append(Token("RPAREN", ")", line, column))
            elif char == "{":
                self._advance()
                tokens.append(Token("LBRACE", "{", line, column))
            elif char == "}":
                self._advance()
                tokens.append(Token("RBRACE", "}", line, column))
            elif char == "[":
                self._advance()
                tokens.append(Token("LBRACKET", "[", line, column))
            elif char == "]":
                self._advance()
                tokens.append(Token("RBRACKET", "]", line, column))
            elif char == ",":
                self._advance()
                tokens.append(Token("COMMA", ",", line, column))
            elif char == ";":
                self._advance()
                tokens.append(Token("SEMICOLON", ";", line, column))
            elif char == "+":
                self._advance()
                tokens.append(Token("PLUS", "+", line, column))
            else:
                raise ConfigError(f"недопустимый символ {char!r}", line, column)

        tokens.append(Token("EOF", "", self.line, self.column))
        return tokens

    def _skip_comment(self) -> None:
        """Пропускает символы однострочного комментария до конца строки."""
        self._advance()
        while self._peek() and self._peek() != "\n":
            self._advance()

    def _number(self, line: int, column: int) -> Token:
        """Читает, проверяет и преобразует целое число в токен NUMBER."""
        start = self.index
        sign = ""
        if self._peek() in "+-":
            sign = self._advance()

        digits = ""
        while self._peek().isdigit():
            digits += self._advance()

        if len(digits) > 1 and digits.startswith("0"):
            raise ConfigError("некорректное число: ведущий ноль недопустим", line, column)

        text = sign + digits
        value = int(text)
        if value < MIN_INT or value > MAX_INT:
            raise ConfigError("переполнение целого числа", line, column)
        if self._peek().isalpha() or self._peek() == "_":
            raise ConfigError("некорректный идентификатор рядом с числом", line, column)
        if self._peek() and self._peek().isdigit():
            raise ConfigError("некорректное число", line, column)
        return Token("NUMBER", text, line, column)
