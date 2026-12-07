"""Запись вычисленных значений в формате TOML."""


def format_number(value):
    """Число в TOML: всегда вещественное, например 0.5 или 2.0."""
    return repr(float(value))


def _write_table(table, path, lines):
    """Выводит скаляры таблицы, затем вложенные таблицы с заголовками."""
    for key, value in table.items():
        if not isinstance(value, dict):
            lines.append(f"{key} = {format_number(value)}")
    for key, value in table.items():
        if isinstance(value, dict):
            sub_path = path + [key]
            if lines:
                lines.append("")
            lines.append("[" + ".".join(sub_path) + "]")
            _write_table(value, sub_path, lines)


def to_toml(data):
    """Преобразует вложенные словари в текст TOML."""
    lines = []
    _write_table(data, [], lines)
    return "\n".join(lines) + "\n" if lines else ""