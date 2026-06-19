#!/bin/bash
echo "==========================================="
echo "  Emotion Jukebox v2 - Setup & Launcher    "
echo "==========================================="


if ! command -v python3 &> /dev/null
then
    echo "[!] Error: python3 could not be found. Please install Python 3."
    exit 1
fi

if [ ! -d "venv" ]; then
    echo "[*] Creating virtual environment..."
    python3 -m venv venv
fi

echo "[*] Activating virtual environment..."
source venv/bin/activate


echo "[*] Installing dependencies (this may take a few minutes on first run)..."
pip install --upgrade pip -q
pip install -r requirements.txt -q


echo "[*] Launching Emotion Jukebox..."
python app.py
