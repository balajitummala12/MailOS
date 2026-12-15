#!/data/data/com.termux/files/usr/bin/bash
set -eu
cd "$(dirname "$0")"
exec .venv/bin/python start.py
