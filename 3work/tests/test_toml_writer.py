"""Тесты генератора TOML."""

import unittest

from toml_writer import format_number, to_toml


class FormatNumberTests(unittest.TestCase):
    """Запись чисел."""

    def test_fraction(self):
        """Дробное число."""
        self.assertEqual(format_number(0.5), "0.5")

    def test_whole_value_keeps_point(self):
        """Целое значение остаётся вещественным."""
        self.assertEqual(format_number(2.0), "2.0")


class ToTomlTests(unittest.TestCase):
    """Запись словарей."""

    def test_empty(self):
        """Пустые данные — пустой текст."""
        self.assertEqual(to_toml({}), "")

    def test_scalar(self):
        """Скаляр на верхнем уровне."""
        self.assertEqual(to_toml({"a": 0.5}), "a = 0.5\n")

    def test_several_scalars(self):
        """Несколько скаляров сохраняют порядок."""
        self.assertEqual(to_toml({"b": 1.5, "a": 2.5}), "b = 1.5\na = 2.5\n")

    def test_table(self):
        """Словарь превращается в таблицу."""
        self.assertEqual(to_toml({"t": {"x": 1.5}}), "[t]\nx = 1.5\n")

    def test_empty_table(self):
        """Пустой словарь — заголовок без ключей."""
        self.assertEqual(to_toml({"t": {}}), "[t]\n")

    def test_scalars_before_tables(self):
        """Скаляры верхнего уровня выводятся до таблиц."""
        data = {"t": {"x": 1.5}, "s": 2.0}
        self.assertEqual(to_toml(data), "s = 2.0\n\n[t]\nx = 1.5\n")

    def test_nested_tables(self):
        """Вложенные таблицы получают составные заголовки."""
        data = {"a": {"k": 1.0, "b": {"z": 2.0}}}
        expected = "[a]\nk = 1.0\n\n[a.b]\nz = 2.0\n"
        self.assertEqual(to_toml(data), expected)

    def test_table_with_only_tables(self):
        """Таблица, содержащая только таблицы."""
        data = {"a": {"b": {"c": 1.5}}}
        self.assertEqual(to_toml(data), "[a]\n\n[a.b]\nc = 1.5\n")

    def test_sibling_tables(self):
        """Соседние таблицы разделяются пустой строкой."""
        data = {"a": {"x": 1.5}, "b": {"y": 2.5}}
        self.assertEqual(to_toml(data), "[a]\nx = 1.5\n\n[b]\ny = 2.5\n")


if __name__ == "__main__":
    unittest.main()
