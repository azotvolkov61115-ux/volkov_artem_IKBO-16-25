try:
    from .common import (
        ArrayExpr,
        ConfigError,
        Declaration,
        ExpressionExpr,
        NameExpr,
        NumberExpr,
        Token,
    )
except ImportError:
    from common import (
        ArrayExpr,
        ConfigError,
        Declaration,
        ExpressionExpr,
        NameExpr,
        NumberExpr,
        Token,
    )


class Parser:
    """Проверяет токены и строит объявления и AST-подобные узлы."""

    def __init__(self, tokens: list[Token]):
        """Сохраняет токены и устанавливает курсор на первый токен."""
        self.tokens = tokens
        self.index = 0

    def _current(self) -> Token:
        """Возвращает токен, на который сейчас указывает курсор."""
        return self.tokens[self.index]

    def _advance(self) -> Token:
        """Возвращает текущий токен и сдвигает курсор на следующий."""
        token = self._current()
        self.index += 1
        return token

    def _error(self, message: str, token: Token | None = None) -> ConfigError:
        """Создает ConfigError с координатами указанного или текущего токена."""
        token = token or self._current()
        return ConfigError(message, token.line, token.column)

    def _check(self, kind: str) -> bool:
        """Проверяет, имеет ли текущий токен указанный тип."""
        return self._current().kind == kind

    def _expect(self, kind: str, message: str) -> Token:
        """Требует текущий тип токена и сдвигает курсор либо сообщает ошибку."""
        if not self._check(kind):
            raise self._error(message)
        return self._advance()

    def parse(self) -> list[Declaration]:
        """Разбирает все объявления констант до конечного токена EOF."""
        declarations: list[Declaration] = []
        if self._check("EOF"):
            return declarations

        while not self._check("EOF"):
            name = self._expect("NAME", "ожидалось имя константы")
            if name.text == "is":
                raise self._error(
                    "ключевое слово is не может быть именем константы", name
                )

            self._expect("NAME", "после имени ожидалось ключевое слово is")
            is_token = self.tokens[self.index - 1]
            if is_token.text != "is":
                raise self._error(
                    "после имени константы ожидалось is", is_token
                )

            value = self._parse_value()
            self._expect("SEMICOLON", "отсутствует точка с запятой ;")
            declarations.append(Declaration(name.text, value))
        return declarations

    def _parse_value(self):
        """Разбирает число, имя, массив или префиксное выражение."""
        token = self._current()
        if token.kind == "NUMBER":
            self._advance()
            return NumberExpr(int(token.text))
        if token.kind == "NAME":
            self._advance()
            return NameExpr(token.text)
        if token.kind == "LBRACE":
            return self._parse_array()
        if token.kind == "QUESTION":
            return self._parse_expression()
        raise self._error(
            "ожидалось число, массив, имя константы или выражение"
        )

    def _parse_array(self) -> ArrayExpr:
        """Рекурсивно разбирает массив в фигурных скобках и его элементы."""
        opening = self._advance()
        items = []
        if self._check("RBRACE"):
            self._advance()
            return ArrayExpr(tuple(items))

        while True:
            if self._check("COMMA"):
                raise self._error("лишний разделитель запятая", self._current())
            if self._check("RBRACE"):
                raise self._error("лишний разделитель запятая перед ] или }")
            items.append(self._parse_value())

            if self._check("COMMA"):
                self._advance()
                if self._check("RBRACE"):
                    raise self._error("лишний разделитель запятая перед }")
                continue
            if self._check("RBRACE"):
                self._advance()
                break
            raise self._error("в массиве ожидаются запятая или }")
        return ArrayExpr(tuple(items))

    def _parse_expression(self) -> ExpressionExpr:
        """Разбирает префиксную конструкцию вида ?(оператор аргументы)."""
        self._expect("QUESTION", "ожидалось ?")
        self._expect("LPAREN", "после ? ожидалась (")

        operator_token = self._current()
        if operator_token.kind == "PLUS":
            operator = "+"
            self._advance()
        elif operator_token.kind == "NAME" and operator_token.text in (
            "len",
            "sort",
        ):
            operator = operator_token.text
            self._advance()
        else:
            raise self._error("неизвестная операция или функция")

        operands = []
        while not self._check("RPAREN"):
            if self._check("EOF") or self._check("SEMICOLON"):
                raise self._error("незакрытая скобка выражения", operator_token)
            operands.append(self._parse_expression_operand())

        self._advance()
        return ExpressionExpr(operator, tuple(operands))

    def _parse_expression_operand(self):
        """Разбирает один аргумент выражения или вложенную конструкцию."""
        if self._check("NUMBER"):
            token = self._advance()
            return NumberExpr(int(token.text))
        if self._check("NAME"):
            token = self._advance()
            return NameExpr(token.text)
        if self._check("QUESTION"):
            return self._parse_expression()
        if self._check("LBRACE"):
            return self._parse_array()
        raise self._error(
            "в выражении ожидалось число, массив, имя константы "
            "или вложенное выражение"
        )
