#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

PYTHON=""
if command -v python3 &>/dev/null; then
    PYTHON="python3"
elif command -v python &>/dev/null; then
    PYTHON="python"
else
    echo "Error: Python 3 not found." >&2
    exit 1
fi

"$PYTHON" -c "import tkinter" 2>/dev/null || {
    echo "Error: tkinter not available. Install python3-tk." >&2
    exit 1
}

exec "$PYTHON" -u "$SCRIPT_DIR/src/main/main.py" gui
