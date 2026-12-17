@echo off
REM Starts the FIXED edition on http://127.0.0.1:5001 (localhost only)
cd /d "%~dp0"
py -m pip install -q -r requirements.txt
py fixed_app.py
pause
