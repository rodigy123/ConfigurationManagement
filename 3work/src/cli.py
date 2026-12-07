"""Интерфейс командной строки."""

import argparse
import sys

from converter import convert
from errors import ConfigSyntaxError

EXIT_OK = 0
EXIT_ERROR = 1


def build_arg_parser():
    """Создаёт разборщик аргументов командной строки."""
    parser = argparse.ArgumentParser(
        prog="confconv",
        description="Преобразует учебный конфигурационный язык (stdin) "
        "в TOML (файл).",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        metavar="FILE",
        help="путь к выходному файлу TOML",
    )
    return parser


def _read_input(stdin):
    """Читает весь входной текст, при возможности в кодировке UTF-8."""
    if hasattr(stdin, "reconfigure"):
        stdin.reconfigure(encoding="utf-8")
    return stdin.read()


def main(argv=None, stdin=None, stderr=None):
    """Точка входа; возвращает код завершения процесса."""
    args = build_arg_parser().parse_args(argv)
    stdin = sys.stdin if stdin is None else stdin
    stderr = sys.stderr if stderr is None else stderr
    try:
        result = convert(_read_input(stdin))
    except ConfigSyntaxError as error:
        print(f"Ошибка: {error}", file=stderr)
        return EXIT_ERROR
    try:
        with open(args.output, "w", encoding="utf-8", newline="\n") as out:
            out.write(result)
    except OSError as error:
        print(f"Не удалось записать файл: {error}", file=stderr)
        return EXIT_ERROR
    return EXIT_OK