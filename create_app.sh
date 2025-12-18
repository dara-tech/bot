#!/bin/bash
# Script to create macOS app bundle

echo "Creating macOS app bundle..."

# Install PyInstaller if not installed
if ! command -v pyinstaller &> /dev/null; then
    echo "Installing PyInstaller..."
    pip install pyinstaller
fi

# Create app bundle
pyinstaller --name "AdBot" \
    --windowed \
    --onedir \
    --icon=NONE \
    --add-data "config.json:." \
    --add-data "proxy_providers.py:." \
    --hidden-import PyQt6 \
    --hidden-import playwright \
    bot_app.py

echo ""
echo "App bundle created in dist/AdBot/"
echo "To run: open dist/AdBot/AdBot.app"

