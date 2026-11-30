
@echo off
title CrowdPulse AI Pro v2.0
cd /d "%~dp0"

echo Starting CrowdPulse AI Pro...

call venv\Scripts\activate.bat

ollama list >nul 2>&1
if errorlevel 1 (
    start "" ollama serve
    timeout /t 5 /nobreak >nul
)

echo Launching AI Dashboard...

python -m streamlit run app.py --server.address 127.0.0.1

pause
