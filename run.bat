@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" python -m venv .venv
if errorlevel 1 goto failed
.venv\Scripts\python.exe -c "import pyoxigraph" 2>nul
if errorlevel 1 .venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto failed
echo After startup, open http://127.0.0.1:5050/ in your browser.
.venv\Scripts\python.exe server.py
if not errorlevel 1 exit /b
:failed
pause
