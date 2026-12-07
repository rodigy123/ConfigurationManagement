#!/bin/sh
# Запуск: ./run.sh -o result.toml < examples/server.conf
DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHONPATH="$DIR/src" exec python3 "$DIR/src/__main__.py" "$@"