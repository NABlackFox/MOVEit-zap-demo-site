@echo off
REM Starts the VULNERABLE edition on http://127.0.0.1:5000 (localhost only)
cd /d "%~dp0"
py -m pip install -q -r requirements.txt
py vulnerable_app.py
pause
