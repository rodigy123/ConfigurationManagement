"""Тесты лексического анализатора."""

import unittest

from errors import ConfigSyntaxError
from lexer import tokenize


def kinds(text):
    """Виды токенов текста."""
    return [token.kind for token in tokenize(text)]


def values(text):
    """Значения токенов текста без EOF."""
    return [token.value for token in tokenize(text)][:-1]


class NumberTests(unittest.TestCase):
    """Числа \\d*\\.\\d+."""

    def test_with_integer_part(self):
        """Число с целой частью."""
        self.assertEqual(values("12.75"), ["12.75"])

    def test_without_integer_part(self):
        """Число без целой части."""
        self.assertEqual(kinds(".5"), ["NUMBER", "EOF"])

    def test_zero_integer_part(self):
        """Число с нулевой целой частью."""
        self.assertEqual(values("0.25"), ["0.25"])

    def test_integer_is_rejected(self):
        """Целое без точки недопустимо."""
        with self.assertRaises(ConfigSyntaxError):
            tokenize("12")

    def test_trailing_dot_is_rejected(self):
        """Точка без дробной части недопустима."""
        with self.assertRaises(ConfigSyntaxError):
            tokenize("12.")


class NameAndKeywordTests(unittest.TestCase):
    """Имена [a-z]+ и ключевое слово var."""

    def test_name(self):
        """Имя из строчных букв."""
        self.assertEqual(kinds("abc"), ["NAME", "EOF"])

    def test_var_keyword(self):
        """Слово var — ключевое."""
        self.assertEqual(kinds("var"), ["VAR", "EOF"])

    def test_name_starting_with_var(self):
        """Имя variable — не ключевое слово."""
        self.assertEqual(kinds("variable"), ["NAME", "EOF"])

    def test_uppercase_is_rejected(self):
        """Заглавные буквы в именах недопустимы."""
        with self.assertRaises(ConfigSyntaxError):
            tokenize("Abc")

    def test_digit_in_name_is_rejected(self):
        """Цифры в именах недопустимы."""
        with self.assertRaises(ConfigSyntaxError):
            tokenize("ab1c")


class ReferenceTests(unittest.TestCase):
    """Вычисление константы $имя$."""

    def test_reference(self):
        """Корректная ссылка — один токен."""
        self.assertEqual(kinds("$abc$"), ["REF", "EOF"])

    def test_unclosed_reference(self):
        """Ссылка без закрывающего $ недопустима."""
        with self.assertRaises(ConfigSyntaxError):
            tokenize("$abc")

    def test_empty_reference(self):
        """Ссылка без имени недопустима."""
        with self.assertRaises(ConfigSyntaxError):
            tokenize("$$")


class PunctuationTests(unittest.TestCase):
    """Знаки пунктуации."""

    def test_all_symbols(self):
        """Все знаки языка распознаются."""
        self.assertEqual(
            kinds("{ } : , = ;"),
            ["LBRACE", "RBRACE", "COLON", "COMMA", "EQUALS", "SEMI", "EOF"],
        )

    def test_unknown_symbol(self):
        """Неизвестный символ — ошибка."""
        with self.assertRaises(ConfigSyntaxError):
            tokenize("@")


class CommentTests(unittest.TestCase):
    """Однострочные и многострочные комментарии."""

    def test_single_line_comment(self):
        """Однострочный комментарий игнорируется до конца строки."""
        self.assertEqual(kinds("NB. текст 12 {\n.5"), ["NUMBER", "EOF"])

    def test_single_line_comment_at_end(self):
        """Комментарий в конце текста без перевода строки."""
        self.assertEqual(kinds(".5 NB. конец"), ["NUMBER", "EOF"])

    def test_multiline_comment_one_line(self):
        """Многострочный комментарий на одной строке."""
        self.assertEqual(kinds("(* текст *) .5"), ["NUMBER", "EOF"])

    def test_multiline_comment_many_lines(self):
        """Комментарий, занимающий несколько строк."""
        text = "(* первая\nвторая\nтретья *)\n.5"
        self.assertEqual(kinds(text), ["NUMBER", "EOF"])

    def test_nb_inside_multiline_comment(self):
        """NB. внутри многострочного комментария — просто текст."""
        self.assertEqual(kinds("(* NB. x *) .5"), ["NUMBER", "EOF"])

    def test_multiline_marker_inside_single_line(self):
        """(* внутри однострочного комментария — просто текст."""
        self.assertEqual(kinds("NB. (* x\n.5"), ["NUMBER", "EOF"])

    def test_comment_between_tokens(self):
        """Комментарий между токенами не мешает разбору."""
        self.assertEqual(
            kinds("var (* c *) a NB. c\n= .5;"),
            ["VAR", "NAME", "EQUALS", "NUMBER", "SEMI", "EOF"],
        )

    def test_unclosed_multiline_comment(self):
        """Незакрытый многострочный комментарий — ошибка."""
        with self.assertRaises(ConfigSyntaxError):
            tokenize("(* без конца")


class PositionTests(unittest.TestCase):
    """Позиции токенов и ошибок."""

    def test_token_position(self):
        """Строка и столбец токена нумеруются с единицы."""
        token = tokenize("var a =\n  .5;")[3]
        self.assertEqual((token.line, token.column), (2, 3))

    def test_error_position(self):
        """Ошибка указывает на строку и столбец символа."""
        with self.assertRaises(ConfigSyntaxError) as context:
            tokenize("var a = .5;\n  @")
        self.assertEqual(
            (context.exception.line, context.exception.column), (2, 3)
        )

    def test_empty_text(self):
        """Пустой текст даёт только EOF."""
        self.assertEqual(kinds(""), ["EOF"])


if __name__ == "__main__":
    unittest.main()
