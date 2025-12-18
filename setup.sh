#!/bin/bash
# Quick setup script for the bot

echo "Setting up bot environment..."

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Install Playwright browsers
echo "Installing Playwright browsers..."
playwright install chromium

echo ""
echo "✓ Setup complete!"
echo ""
echo "To run the bot:"
echo "  source venv/bin/activate"
echo "  python bot.py"
echo ""
echo "⚠ Don't forget to update proxy credentials in config.json!"

