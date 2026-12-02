#!/data/data/com.termux/files/usr/bin/bash
set -e

echo "Installing DANZYX X PANEL..."
pkg update -y
pkg install python -y
pip install requests colorama

cd "$(dirname "$0")"
python main.py
