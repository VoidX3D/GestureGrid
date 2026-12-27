#!/usr/bin/env bash
# Usage: bash run.sh [PIN] [extra options such as --mic --mic-device 14]
cd "$(dirname "$0")"
source .venv/bin/activate
pin="${1:-2468}"; shift
python3 main.py --esp 192.168.4.1 --pin "$pin" "$@" 2> >(grep -vE "^(INFO|WARNING)|Corrupt JPEG|XDG_SESSION" >&2)
