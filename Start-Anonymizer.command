#!/bin/bash
# ============================================================
# Legal Anonymizer - macOS one-click launcher
# Double-click this file to start the local web app.
# ============================================================

set -u

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR" || exit 1
clear

echo ""
echo "  ========================================"
echo "    Legal Anonymizer - Starting"
echo "    North American legal document edition"
echo "  ========================================"
echo ""

VENV_PYTHON="$SCRIPT_DIR/.venv/bin/python"
PYTHON_CMD=""

if [ -f "$VENV_PYTHON" ] && "$VENV_PYTHON" -c "import flask, fitz, docx" 2>/dev/null; then
    PYTHON_CMD="$VENV_PYTHON"
    echo "  [OK] Using local virtual environment."
else
    echo "  [..] Local environment is missing or incomplete."
    echo "  [..] Creating it now. This can take several minutes the first time."
    echo ""

    BASE_PYTHON=""
    for cmd in python3 python; do
        if command -v "$cmd" >/dev/null 2>&1 && "$cmd" -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)" 2>/dev/null; then
            BASE_PYTHON="$cmd"
            break
        fi
    done

    if [ -z "$BASE_PYTHON" ]; then
        echo "  [ERROR] Python 3.9 or newer was not found."
        echo "  Install it from https://www.python.org/downloads/ and run this launcher again."
        echo ""
        read -r -p "  Press Enter to exit..."
        exit 1
    fi

    "$BASE_PYTHON" -m venv "$SCRIPT_DIR/.venv"
    if [ ! -f "$VENV_PYTHON" ]; then
        echo "  [ERROR] Could not create the virtual environment."
        read -r -p "  Press Enter to exit..."
        exit 1
    fi

    "$VENV_PYTHON" -m pip install --upgrade pip -q
    "$VENV_PYTHON" -m pip install -r "$SCRIPT_DIR/requirements.txt" -q
    PYTHON_CMD="$VENV_PYTHON"
fi

if ! "$PYTHON_CMD" -c "import flask, fitz, docx" 2>/dev/null; then
    echo "  [ERROR] Required packages are still missing."
    echo "  Try running: $PYTHON_CMD -m pip install -r requirements.txt"
    echo ""
    read -r -p "  Press Enter to exit..."
    exit 1
fi

mkdir -p "$SCRIPT_DIR/inbox" "$SCRIPT_DIR/output" "$SCRIPT_DIR/uploads"

CONFIG_FILE="$SCRIPT_DIR/.user_config"
if [ ! -f "$CONFIG_FILE" ]; then
    echo ""
    echo "  ========================================"
    echo "    First-run configuration"
    echo "  ========================================"
    echo ""
    echo "  The built-in rule layer already detects common North American"
    echo "  legal PII: English names, romanized Chinese names, US/Canada"
    echo "  addresses, phone numbers, SSN/SIN/ITIN/EIN, driver licenses,"
    echo "  court numbers, routing numbers, and API tokens."
    echo ""
    echo "  Optional: enable the local English LLM detector"
    echo "  (openai/privacy-filter, about 2.6 GB download on first use)."
    echo "  This can help with unusual free-form English prose."
    echo ""
    read -r -p "  Enable optional English LLM detector? (y/N): " ENABLE_EN
    echo ""

    if [[ "$ENABLE_EN" =~ ^[Yy]([Ee][Ss])?$ ]]; then
        echo "ENABLE_OPENAI=1" > "$CONFIG_FILE"
        echo "  [OK] Optional English LLM detector enabled."
    else
        echo "ENABLE_OPENAI=0" > "$CONFIG_FILE"
        echo "  [OK] Optional English LLM detector disabled."
    fi
fi

source "$CONFIG_FILE" 2>/dev/null || true
export ENABLE_OPENAI="${ENABLE_OPENAI:-0}"

pkill -f "python.*web_app.py" 2>/dev/null || true
sleep 0.5

echo ""
echo "  [..] Starting local web app..."
"$PYTHON_CMD" "$SCRIPT_DIR/web_app.py" 2>&1 &
SERVER_PID=$!

PORT=""
for _ in $(seq 1 30); do
    sleep 1
    if ! kill -0 "$SERVER_PID" 2>/dev/null; then
        echo ""
        echo "  [ERROR] The web app failed to start."
        read -r -p "  Press Enter to exit..."
        exit 1
    fi
    if command -v lsof >/dev/null 2>&1; then
        PORT="$(lsof -nP -iTCP -sTCP:LISTEN -p "$SERVER_PID" 2>/dev/null | grep -oE '127\.0\.0\.1:[0-9]+' | head -1 | cut -d: -f2)"
    fi
    [ -n "$PORT" ] && break
done

PORT="${PORT:-8080}"

echo "  [OK] Web app is running."
echo ""
echo "  ========================================"
echo "    URL: http://127.0.0.1:$PORT"
echo "    Close this window to stop the app."
echo "  ========================================"
echo ""

wait "$SERVER_PID"
