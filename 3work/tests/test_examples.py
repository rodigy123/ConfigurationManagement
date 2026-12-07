"""Тесты трёх примеров конфигураций из разных предметных областей."""

import tomllib
import unittest
from pathlib import Path

from converter import convert

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def load_example(name):
    """Переводит файл примера в TOML и разбирает результат."""
    text = (EXAMPLES / name).read_text(encoding="utf-8")
    return tomllib.loads(convert(text))


class ExampleTests(unittest.TestCase):
    """Каждый пример переводится и содержит подставленные константы."""

    def test_server(self):
        """Пример 1: веб-сервер."""
        data = load_example("server.conf")
        self.assertEqual(data["port"], 8080.0)
        self.assertEqual(data["server"]["port"], 8080.0)
        self.assertEqual(data["server"]["limits"]["readtimeout"], 30.5)
        self.assertEqual(data["server"]["cache"]["limits"]["maxbody"], 16.0)

    def test_greenhouse(self):
        """Пример 2: теплица."""
        data = load_example("greenhouse.conf")
        zones = data["watering"]["zones"]
        self.assertEqual(zones["north"]["day"], 22.5)
        self.assertEqual(zones["north"]["tolerance"], 0.5)
        self.assertEqual(zones["north"]["humidity"]["max"], 80.0)
        self.assertEqual(zones["south"]["humidity"]["max"], 90.0)
        self.assertEqual(zones["south"]["night"], 18.5)

    def test_physics(self):
        """Пример 3: физический эксперимент."""
        data = load_example("physics.conf")
        body = data["experiment"]["body"]
        self.assertEqual(body["gravity"], 9.81)
        self.assertEqual(body["start"]["speed"], 0.0)
        self.assertEqual(data["experiment"]["step"], 0.01)
        self.assertEqual(data["experiment"]["noise"]["level"], 0.001)


if __name__ == "__main__":
    unittest.main()
