@echo off
rem Запуск: run.bat -o result.toml < examples\server.conf
set PYTHONPATH=%~dp0src
python "%~dp0src\__main__.py" %*