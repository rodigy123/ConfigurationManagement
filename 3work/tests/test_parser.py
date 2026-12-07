"""Тесты синтаксического анализатора и вычисления констант."""

import unittest

from errors import ConfigSyntaxError
from lexer import tokenize
from parser import Parser


def parse(text):
    """Разбирает текст и возвращает таблицу констант."""
    return Parser(tokenize(text)).parse()


class NumberValueTests(unittest.TestCase):
    """Объявление констант-чисел."""

    def test_number(self):
        """Число с целой частью."""
        self.assertEqual(parse("var a = 1.5;"), {"a": 1.5})

    def test_number_without_integer_part(self):
        """Число без целой части."""
        self.assertEqual(parse("var a = .25;"), {"a": 0.25})

    def test_empty_program(self):
        """Пустая программа допустима."""
        self.assertEqual(parse(""), {})

    def test_only_comments(self):
        """Программа из одних комментариев пуста."""
        self.assertEqual(parse("NB. a\n(* b *)"), {})

    def test_declaration_order(self):
        """Порядок объявлений сохраняется."""
        result = parse("var b = .1; var a = .2; var c = .3;")
        self.assertEqual(list(result), ["b", "a", "c"])


class DictionaryTests(unittest.TestCase):
    """Словари и их вложенность."""

    def test_empty_dictionary(self):
        """Пустой словарь."""
        self.assertEqual(parse("var a = {};"), {"a": {}})

    def test_single_entry(self):
        """Словарь из одной пары."""
        self.assertEqual(parse("var a = { x : .5 };"), {"a": {"x": 0.5}})

    def test_many_entries(self):
        """Словарь из нескольких пар."""
        result = parse("var a = { x : .1, y : .2, z : 3.0 };")
        self.assertEqual(result, {"a": {"x": 0.1, "y": 0.2, "z": 3.0}})

    def test_nested_dictionary(self):
        """Словарь внутри словаря."""
        result = parse("var a = { x : { y : .5 } };")
        self.assertEqual(result, {"a": {"x": {"y": 0.5}}})

    def test_deep_nesting(self):
        """Три уровня вложенности."""
        result = parse("var a = { b : { c : { d : 1.5, e : {} } } };")
        self.assertEqual(result["a"]["b"]["c"], {"d": 1.5, "e": {}})

    def test_multiline_dictionary_with_comments(self):
        """Словарь на нескольких строках с комментариями внутри."""
        text = "var a = {\n NB. k\n x : .5, (* c *)\n y : .6\n};"
        self.assertEqual(parse(text), {"a": {"x": 0.5, "y": 0.6}})


class ReferenceTests(unittest.TestCase):
    """Вычисление констант $имя$."""

    def test_reference_to_number(self):
        """Ссылка на число."""
        result = parse("var a = .5; var b = $a$;")
        self.assertEqual(result, {"a": 0.5, "b": 0.5})

    def test_reference_to_dictionary(self):
        """Ссылка на словарь."""
        result = parse("var a = { x : .5 }; var b = $a$;")
        self.assertEqual(result["b"], {"x": 0.5})

    def test_reference_inside_dictionary(self):
        """Ссылка как значение внутри словаря."""
        result = parse("var a = .5; var b = { x : $a$, y : .1 };")
        self.assertEqual(result["b"], {"x": 0.5, "y": 0.1})

    def test_reference_in_nested_dictionary(self):
        """Ссылка внутри вложенных словарей."""
        result = parse("var a = .5; var b = { c : { d : $a$ } };")
        self.assertEqual(result["b"], {"c": {"d": 0.5}})

    def test_reference_chain(self):
        """Константа, вычисленная из другой константы."""
        result = parse("var a = .5; var b = $a$; var c = { x : $b$ };")
        self.assertEqual(result["c"], {"x": 0.5})

    def test_dictionary_reference_in_dictionary(self):
        """Словарь целиком подставляется внутрь другого словаря."""
        result = parse("var a = { x : .5 }; var b = { y : $a$ };")
        self.assertEqual(result["b"], {"y": {"x": 0.5}})

    def test_references_are_independent_copies(self):
        """Каждая подстановка словаря — отдельная копия."""
        result = parse("var a = { x : .5 }; var b = $a$; var c = $a$;")
        self.assertIsNot(result["b"], result["c"])
        self.assertIsNot(result["b"], result["a"])


class ErrorTests(unittest.TestCase):
    """Синтаксические и семантические ошибки."""

    def assert_error(self, text):
        """Проверяет, что разбор текста завершается ошибкой."""
        with self.assertRaises(ConfigSyntaxError):
            parse(text)

    def test_missing_semicolon(self):
        """Нет ';' после значения."""
        self.assert_error("var a = .5")

    def test_missing_equals(self):
        """Нет '=' в объявлении."""
        self.assert_error("var a .5;")

    def test_missing_name(self):
        """Нет имени константы."""
        self.assert_error("var = .5;")

    def test_missing_value(self):
        """Нет значения."""
        self.assert_error("var a = ;")

    def test_keyword_as_name(self):
        """Слово var нельзя использовать как имя."""
        self.assert_error("var var = .5;")

    def test_missing_var_keyword(self):
        """Объявление без var."""
        self.assert_error("a = .5;")

    def test_stray_value_at_top_level(self):
        """Значение вне объявления."""
        self.assert_error(".5;")

    def test_unclosed_dictionary(self):
        """Не закрыта фигурная скобка."""
        self.assert_error("var a = { x : .5;")

    def test_unclosed_dictionary_at_end(self):
        """Текст оборвался внутри словаря."""
        self.assert_error("var a = { x : .5")

    def test_trailing_comma(self):
        """Запятая перед закрывающей скобкой недопустима."""
        self.assert_error("var a = { x : .5, };")

    def test_missing_comma(self):
        """Пары словаря должны разделяться запятой."""
        self.assert_error("var a = { x : .5 y : .6 };")

    def test_missing_colon(self):
        """Нет ':' между именем и значением."""
        self.assert_error("var a = { x .5 };")

    def test_number_as_key(self):
        """Ключ должен быть именем."""
        self.assert_error("var a = { .5 : .5 };")

    def test_undefined_constant(self):
        """Ссылка на необъявленную константу."""
        self.assert_error("var a = $b$;")

    def test_self_reference(self):
        """Константа не может ссылаться на саму себя."""
        self.assert_error("var a = $a$;")

    def test_forward_reference(self):
        """Ссылка на константу, объявленную позже."""
        self.assert_error("var a = $b$; var b = .5;")

    def test_undefined_constant_in_dictionary(self):
        """Необъявленная константа внутри словаря."""
        self.assert_error("var a = { x : $zzz$ };")

    def test_redeclaration(self):
        """Повторное объявление константы."""
        self.assert_error("var a = .5; var a = .6;")

    def test_duplicate_key(self):
        """Повторяющийся ключ в словаре."""
        self.assert_error("var a = { x : .5, x : .6 };")

    def test_same_key_in_different_dictionaries(self):
        """Одинаковые ключи в разных словарях допустимы."""
        result = parse("var a = { x : { x : .5 }, y : { x : .6 } };")
        self.assertEqual(result["a"]["y"], {"x": 0.6})

    def test_error_position(self):
        """Ошибка указывает на проблемный токен."""
        with self.assertRaises(ConfigSyntaxError) as context:
            parse("var a = .5;\nvar b = $c$;")
        self.assertEqual(
            (context.exception.line, context.exception.column), (2, 9)
        )


if __name__ == "__main__":
    unittest.main()
