"""Запуск: python -m src -o result.toml < input.conf"""

import sys

from cli import main

if __name__ == "__main__":
    sys.exit(main())