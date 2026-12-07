"""Синтаксический анализатор.

Константы вычисляются на этапе трансляции: ссылка $имя$ сразу заменяется
значением ранее объявленной константы.
"""

import copy

from errors import ConfigSyntaxError
from lexer import EOF


class Parser:
    """Рекурсивный спуск по токенам; результат — словарь констант."""

    def __init__(self, tokens):
        """Запоминает токены и создаёт пустую таблицу констант."""
        self._tokens = tokens
        self._pos = 0
        self._constants = {}

    def parse(self):
        """Разбирает программу и возвращает константы в порядке объявления."""
        while self._peek().kind != EOF:
            self._declaration()
        return self._constants

    def _peek(self):
        """Возвращает текущий токен, не сдвигая позицию."""
        return self._tokens[self._pos]

    def _advance(self):
        """Возвращает текущий токен и сдвигает позицию."""
        token = self._tokens[self._pos]
        self._pos += 1
        return token

    @staticmethod
    def _fail(token, message):
        """Бросает ошибку с позицией токена."""
        raise ConfigSyntaxError(message, token.line, token.column)

    def _expect(self, kind, what):
        """Проверяет вид текущего токена и потребляет его."""
        token = self._peek()
        if token.kind != kind:
            found = "конец текста" if token.kind == EOF else repr(token.value)
            self._fail(token, f"ожидалось {what}, найдено {found}")
        return self._advance()

    def _declaration(self):
        """var имя = значение;"""
        self._expect("VAR", "объявление 'var'")
        name = self._expect("NAME", "имя константы")
        if name.value in self._constants:
            self._fail(name, f"константа '{name.value}' уже объявлена")
        self._expect("EQUALS", "'='")
        value = self._value()
        self._expect("SEMI", "';'")
        self._constants[name.value] = value

    def _value(self):
        """Значение: число, словарь или вычисление константы."""
        handlers = {
            "NUMBER": self._number,
            "LBRACE": self._dictionary,
            "REF": self._reference,
        }
        token = self._peek()
        if token.kind not in handlers:
            found = "конец текста" if token.kind == EOF else repr(token.value)
            self._fail(token, f"ожидалось значение, найдено {found}")
        return handlers[token.kind]()

    def _number(self):
        """Число вида \\d*\\.\\d+."""
        return float(self._advance().value)

    def _reference(self):
        """Вычисление константы $имя$ на этапе трансляции."""
        token = self._advance()
        name = token.value[1:-1]
        if name not in self._constants:
            self._fail(token, f"константа '{name}' не объявлена")
        return copy.deepcopy(self._constants[name])

    def _dictionary(self):
        """{ имя : значение, имя : значение, ... }"""
        self._expect("LBRACE", "'{'")
        result = {}
        if self._peek().kind != "RBRACE":
            self._entry(result)
            while self._peek().kind == "COMMA":
                self._advance()
                self._entry(result)
        self._expect("RBRACE", "'}' или ','")
        return result

    def _entry(self, result):
        """Одна пара «имя : значение» внутри словаря."""
        key = self._expect("NAME", "имя ключа")
        if key.value in result:
            self._fail(key, f"ключ '{key.value}' повторяется в словаре")
        self._expect("COLON", "':'")
        result[key.value] = self._value()