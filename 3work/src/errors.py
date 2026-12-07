"""Исключения транслятора."""


class ConfigSyntaxError(Exception):
    """Синтаксическая или семантическая ошибка во входном тексте."""

    def __init__(self, message, line, column):
        """Сохраняет сообщение об ошибке и её позицию в тексте."""
        super().__init__(f"строка {line}, столбец {column}: {message}")
        self.message = message
        self.line = line
        self.column = column