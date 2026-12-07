"""Сквозные тесты: текст языка -> корректный TOML."""

import tomllib
import unittest

from converter import convert
from errors import ConfigSyntaxError


def load(text):
    """Переводит текст в TOML и разбирает его стандартным парсером."""
    return tomllib.loads(convert(text))


class ConvertTests(unittest.TestCase):
    """Все конструкции языка, включая вложенные."""

    def test_number(self):
        """Число."""
        self.assertEqual(load("var a = .5;"), {"a": 0.5})

    def test_dictionary(self):
        """Словарь."""
        self.assertEqual(load("var a = { x : .5 };"), {"a": {"x": 0.5}})

    def test_nested_dictionary(self):
        """Вложенные словари."""
        text = "var a = { b : { c : { d : 1.25 } }, e : .5 };"
        expected = {"a": {"b": {"c": {"d": 1.25}}, "e": 0.5}}
        self.assertEqual(load(text), expected)

    def test_constant_evaluation(self):
        """Вычисление констант во всех позициях."""
        text = (
            "var n = .5;"
            "var d = { x : $n$, y : { z : $n$ } };"
            "var e = { inner : $d$, top : $n$ };"
        )
        data = load(text)
        self.assertEqual(data["e"]["inner"], {"x": 0.5, "y": {"z": 0.5}})
        self.assertEqual(data["e"]["top"], 0.5)

    def test_comments_everywhere(self):
        """Комментарии обоих видов в разных местах."""
        text = (
            "NB. начало\n"
            "(* блок\n   на строки *)\n"
            "var a = { NB. внутри\n x : (* тут *) .5 };\n"
            "NB. конец"
        )
        self.assertEqual(load(text), {"a": {"x": 0.5}})

    def test_exact_output(self):
        """Точный вид результата."""
        text = "var a = .5; var b = { x : $a$, y : { z : 2.0 } };"
        expected = "a = 0.5\n\n[b]\nx = 0.5\n\n[b.y]\nz = 2.0\n"
        self.assertEqual(convert(text), expected)

    def test_empty_input(self):
        """Пустой ввод даёт пустой TOML."""
        self.assertEqual(convert(""), "")

    def test_syntax_error_propagates(self):
        """Ошибка разбора доходит до вызывающего кода."""
        with self.assertRaises(ConfigSyntaxError):
            convert("var a = ;")


if __name__ == "__main__":
    unittest.main()
