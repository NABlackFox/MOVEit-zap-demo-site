#!/usr/bin/env sh
# Starts the FIXED edition on http://127.0.0.1:5001 (localhost only).
# Uses a private virtual environment (.venv) so it works on Kali Linux,
# which blocks "pip install" into the system Python.
set -e
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
  .venv/bin/pip install -q -r requirements.txt
fi
exec .venv/bin/python fixed_app.py
