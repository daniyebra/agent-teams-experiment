#!/bin/bash
cd "$(dirname "$0")" || exit 1
if ! command -v python3 >/dev/null; then echo "Python 3 is missing. Install it from python.org, then run this again."; read -r -p "Press Return to close."; exit 1; fi
if command -v caffeinate >/dev/null; then caffeinate -i python3 run.py; else python3 run.py; fi
read -r -p "Press Return to close."
