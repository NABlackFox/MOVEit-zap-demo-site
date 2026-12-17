#!/usr/bin/env sh
# Starts the ShareBox UPLOAD edition on http://127.0.0.1:5002 (localhost only).
# Uses a private virtual environment (.venv), because Kali blocks
# "pip install" into the system Python.
set -e
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
  .venv/bin/pip install -q -r requirements.txt
fi
exec .venv/bin/python upload_app.py
