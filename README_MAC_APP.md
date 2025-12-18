# macOS App Guide

## Native Mac Application for Ad Bot

A beautiful, native macOS application with a modern UI to control and monitor your ad bot.

## Features

### 🎨 Modern UI
- Native macOS look and feel
- Clean, intuitive interface
- Real-time statistics and progress tracking

### 📊 Dashboard
- Live status monitoring
- Progress bar with visit count
- Real-time statistics table
- Success rate tracking

### ⚙️ Configuration
- Easy-to-use settings panel
- Configure target URLs
- Adjust visit parameters
- Toggle options (headless mode, save progress)

### 📈 Statistics
- Detailed statistics view
- Visits per hour
- Success rates
- Ads found/clicked metrics

### 📝 Logs
- Real-time log viewer
- Timestamped entries
- Easy to monitor bot activity

## Installation

### 1. Install Dependencies

```bash
source venv/bin/activate
pip install -r requirements.txt
```

This will install:
- PyQt6 (GUI framework)
- Playwright (browser automation)
- Requests (HTTP library)

### 2. Run the App

```bash
source venv/bin/activate
python bot_app.py
```

## Creating a Standalone Mac App

To create a standalone `.app` bundle:

```bash
./create_app.sh
```

This will create `dist/AdBot/AdBot.app` which you can:
- Double-click to run
- Move to Applications folder
- Distribute to others

## Usage

### Starting the Bot

1. Open the app
2. Go to "Configuration" tab
3. Set your target URLs (one per line)
4. Configure total visits and delays
5. Click "Save Configuration"
6. Go to "Dashboard" tab
7. Click "Start Bot"

### Monitoring Progress

- **Dashboard Tab**: See real-time progress and statistics
- **Statistics Tab**: View detailed metrics (click "Refresh Statistics")
- **Logs Tab**: Monitor bot activity in real-time

### Stopping the Bot

- Click "Stop Bot" button
- Progress is automatically saved
- You can resume later by starting again

## App Structure

```
bot_app.py          # Main application file
├── Dashboard       # Main control panel
├── Configuration   # Settings and config
├── Statistics      # Detailed stats
└── Logs           # Activity logs
```

## Features in Detail

### Dashboard Tab
- **Status**: Current bot state (Ready/Running/Stopped)
- **Progress**: Visual progress bar and visit counter
- **Statistics**: Quick stats table with key metrics

### Configuration Tab
- **Target URLs**: List of websites to visit
- **Total Visits**: Target number of visits
- **Session Delays**: Min/max delay between sessions
- **Options**: Headless mode, save progress toggle
- **Save Button**: Persist configuration to file

### Statistics Tab
- Detailed statistics from `stats.json`
- Success rates
- Performance metrics
- Visits per hour
- Refresh button to update

### Logs Tab
- Real-time log viewer
- Timestamped entries
- All bot activity

## Requirements

- macOS 10.14 or later
- Python 3.8+
- PyQt6
- Playwright

## Troubleshooting

### App won't start
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Check Python version: `python3 --version` (needs 3.8+)

### Bot not running
- Check configuration is saved
- Verify target URLs are valid
- Check logs tab for error messages

### Statistics not updating
- Click "Refresh Statistics" button
- Make sure bot has run at least once
- Check if `stats.json` exists

## Building Standalone App

The `create_app.sh` script uses PyInstaller to create a standalone app:

```bash
chmod +x create_app.sh
./create_app.sh
```

This creates:
- `dist/AdBot/AdBot.app` - The macOS application
- All dependencies bundled
- Can run without Python installed

## Tips

1. **Run in Headless Mode**: Enable in Configuration tab for better performance
2. **Save Progress**: Keep enabled to resume if app closes
3. **Monitor Logs**: Check logs tab if something seems wrong
4. **Refresh Stats**: Click refresh button to see latest statistics

## Screenshots

The app features:
- Clean, modern interface
- Color-coded status indicators
- Real-time updates
- Easy configuration

Enjoy your native Mac bot controller! 🚀

