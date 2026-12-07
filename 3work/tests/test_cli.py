"""Тесты интерфейса командной строки."""

import contextlib
import io
import os
import tempfile
import unittest

from cli import EXIT_ERROR, EXIT_OK, main


class CliTests(unittest.TestCase):
    """Запуск main() с подменой stdin и stderr."""

    def setUp(self):
        """Создаёт временную папку для выходных файлов."""
        self._dir = tempfile.TemporaryDirectory()
        self.addCleanup(self._dir.cleanup)
        self.path = os.path.join(self._dir.name, "out.toml")

    def run_cli(self, text, argv=None):
        """Запускает main и возвращает (код, текст stderr)."""
        err = io.StringIO()
        argv = ["-o", self.path] if argv is None else argv
        code = main(argv, stdin=io.StringIO(text), stderr=err)
        return code, err.getvalue()

    def test_success_writes_file(self):
        """Успешное преобразование записывает файл."""
        code, err = self.run_cli("var a = .5;")
        self.assertEqual(code, EXIT_OK)
        self.assertEqual(err, "")
        with open(self.path, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "a = 0.5\n")

    def test_long_option(self):
        """Длинная форма ключа --output."""
        code, _ = self.run_cli("var a = .5;", ["--output", self.path])
        self.assertEqual(code, EXIT_OK)
        self.assertTrue(os.path.exists(self.path))

    def test_unicode_comments(self):
        """Кириллица в комментариях не мешает."""
        code, _ = self.run_cli("NB. привет\n(* мир *) var a = .5;")
        self.assertEqual(code, EXIT_OK)

    def test_syntax_error_message(self):
        """Синтаксическая ошибка: сообщение с позицией и код ошибки."""
        code, err = self.run_cli("var a = ;")
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("Ошибка", err)
        self.assertIn("строка 1", err)

    def test_no_file_on_error(self):
        """При ошибке выходной файл не создаётся."""
        self.run_cli("var a = ;")
        self.assertFalse(os.path.exists(self.path))

    def test_unwritable_output(self):
        """Недоступный путь вывода — сообщение и код ошибки."""
        bad = os.path.join(self._dir.name, "no", "such", "dir", "out.toml")
        code, err = self.run_cli("var a = .5;", ["-o", bad])
        self.assertEqual(code, EXIT_ERROR)
        self.assertIn("Не удалось записать файл", err)

    def test_missing_output_option(self):
        """Без ключа -o argparse завершает работу с кодом 2."""
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as context:
                self.run_cli("var a = .5;", [])
        self.assertNotEqual(context.exception.code, EXIT_OK)


if __name__ == "__main__":
    unittest.main()
