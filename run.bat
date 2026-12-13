@echo off
REM Start the Special Days Discord bot.
REM All the code lives in the "src" folder.

cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [ERROR] Virtual environment not found at .venv\Scripts\python.exe
    echo         Create it with:  python -m venv .venv
    echo         Then install:     .venv\Scripts\python.exe -m pip install -r src\requirements.txt
    pause
    exit /b 1
)

echo Starting Special Days bot...
echo.
".venv\Scripts\python.exe" src\bot.py

echo.
echo Bot stopped (exit code %ERRORLEVEL%).
pause
