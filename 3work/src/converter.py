"""Полный конвейер: текст языка -> токены -> значения -> TOML."""

from lexer import tokenize
from parser import Parser
from toml_writer import to_toml


def convert(text):
    """Переводит текст учебного конфигурационного языка в текст TOML."""
    return to_toml(Parser(tokenize(text)).parse())