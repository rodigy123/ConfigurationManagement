"""Лексический анализатор учебного конфигурационного языка."""

import re
from dataclasses import dataclass

from errors import ConfigSyntaxError

EOF = "EOF"

TOKEN_SPEC = (
    ("COMMENT_ML", r"\(\*.*?\*\)"),
    ("COMMENT_OPEN", r"\(\*"),
    ("COMMENT", r"NB\.[^\n]*"),
    ("NUMBER", r"\d*\.\d+"),
    ("INTEGER", r"\d+"),
    ("REF", r"\$[a-z]+\$"),
    ("VAR", r"var(?![a-z])"),
    ("NAME", r"[a-z]+"),
    ("LBRACE", r"\{"),
    ("RBRACE", r"\}"),
    ("COLON", r":"),
    ("COMMA", r","),
    ("EQUALS", r"="),
    ("SEMI", r";"),
    ("SPACE", r"\s+"),
    ("MISMATCH", r"."),
)

IGNORED = {"COMMENT_ML", "COMMENT", "SPACE"}

ERROR_MESSAGES = {
    "COMMENT_OPEN": "не закрыт многострочный комментарий",
    "INTEGER": "число '{}' должно иметь вид \\d*\\.\\d+ (нужна точка)",
    "MISMATCH": "недопустимый символ '{}'",
}

MASTER_RE = re.compile(
    "|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_SPEC),
    re.DOTALL,
)


@dataclass(frozen=True)
class Token:
    """Лексема с её положением в исходном тексте."""

    kind: str
    value: str
    line: int
    column: int


def _position(text, offset):
    """Возвращает (строка, столбец) для смещения; нумерация с единицы."""
    line = text.count("\n", 0, offset) + 1
    column = offset - text.rfind("\n", 0, offset)
    return line, column


def tokenize(text):
    """Разбивает текст на токены и добавляет в конец токен EOF."""
    tokens = []
    for match in MASTER_RE.finditer(text):
        kind = match.lastgroup
        line, column = _position(text, match.start())
        if kind in ERROR_MESSAGES:
            message = ERROR_MESSAGES[kind].format(match.group())
            raise ConfigSyntaxError(message, line, column)
        if kind not in IGNORED:
            tokens.append(Token(kind, match.group(), line, column))
    line, column = _position(text, len(text))
    tokens.append(Token(EOF, "", line, column))
    return tokens