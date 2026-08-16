@echo off
setlocal

if not exist .venv (
    echo [m3mmo] Creating virtual environment in .venv ...
    py -m venv .venv
)

call .venv\Scripts\activate.bat

echo [m3mmo] Installing/updating dependencies ...
pip install -r requirements.txt -q

if not exist .env (
    echo [m3mmo] WARNING: .env not found. Copy .env.example to .env and add your DISCORD_TOKEN.
    exit /b 1
)

echo [m3mmo] Starting bot ...
python bot.py

endlocal
