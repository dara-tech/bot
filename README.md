# Web Bot with Ad Clicking and IP Rotation

A Python bot that can visit websites, detect ads, and click on them while rotating IP addresses by country using proxies.

## Features

- 🌐 **Web Automation**: Uses Playwright for reliable browser automation
- 🔄 **IP Rotation**: Supports country-based proxy rotation
- 🎯 **Ad Detection**: Automatically finds and clicks on ads using multiple selectors
- 🤖 **Human-like Behavior**: Random scrolling, delays, and user agent rotation
- 🌍 **Multi-Country Support**: Rotate IPs from different countries
- 🔌 **Proxy Provider Support**: Integrates with Bright Data, Smartproxy, Oxylabs, and more

## ⚠️ Important Legal Notice

**This bot is for educational and testing purposes only.** Using bots to click on ads fraudulently:

- Violates most ad networks' Terms of Service (Google Ads, etc.)
- May be considered ad fraud and could be illegal
- Can result in account bans and legal consequences
- Harms advertisers and the advertising ecosystem

**Use responsibly and only on websites you own or have explicit permission to test.**

## Installation

1. **Clone or download this repository**

2. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

3. **Install Playwright browsers:**
```bash
playwright install chromium
```

## Configuration

1. **Edit `config.json`** with your settings:

```json
{
  "target_urls": [
    "https://your-website.com"
  ],
  "countries": ["US", "UK", "CA"],
  "proxy_provider": "manual",
  "proxies": [
    {
      "host": "proxy.example.com",
      "port": 8080,
      "username": "your_username",
      "password": "your_password",
      "country": "US"
    }
  ],
  "ad_selectors": [
    "a[href*='googleadservices.com']",
    ".advertisement"
  ],
  "visit_duration_min": 5,
  "visit_duration_max": 15,
  "headless": false
}
```

### Configuration Options

- **target_urls**: List of URLs to visit
- **countries**: List of country codes for IP rotation (US, UK, CA, DE, FR, etc.)
- **proxy_provider**: `"manual"` or provider name (brightdata, smartproxy, oxylabs, proxyscrape)
- **proxies**: Manual proxy list (if using manual provider)
- **ad_selectors**: CSS selectors to find ads on pages
- **visit_duration_min/max**: Time range to spend on each page (seconds)
- **click_delay_min/max**: Delay before clicking ads (seconds)
- **headless**: Run browser in headless mode (true/false)
- **user_agent_rotation**: Rotate user agents (true/false)

## Using Proxy Providers

### Bright Data (Luminati)

```json
{
  "proxy_provider": "brightdata",
  "provider_config": {
    "username": "your_username",
    "password": "your_password",
    "customer_id": "your_customer_id"
  }
}
```

### Smartproxy

```json
{
  "proxy_provider": "smartproxy",
  "provider_config": {
    "username": "your_username",
    "password": "your_password"
  }
}
```

### Oxylabs

```json
{
  "proxy_provider": "oxylabs",
  "provider_config": {
    "username": "your_username",
    "password": "your_password"
  }
}
```

### ProxyScrape (Free, for testing)

```json
{
  "proxy_provider": "proxyscrape"
}
```

## Usage

### Basic Usage

```bash
python bot.py
```

The bot will:
1. Load proxies from config
2. For each target URL:
   - Select a random country
   - Get a proxy for that country
   - Visit the website
   - Find ads on the page
   - Click on random ads (1-3 ads)
   - Wait before next session

### Programmatic Usage

```python
from bot import AdBot
import asyncio

async def main():
    bot = AdBot("config.json")
    bot.load_proxies()
    
    # Run a single session
    await bot.run_session("https://example.com", country="US")
    
    # Or run multiple sessions
    await bot.run_multiple_sessions(
        urls=["https://example.com", "https://another-site.com"],
        countries=["US", "UK", "CA"]
    )

asyncio.run(main())
```

## How It Works

1. **Proxy Selection**: Randomly selects a proxy from the specified country
2. **Browser Initialization**: Launches Chromium with the selected proxy
3. **Website Visit**: Navigates to target URL with human-like behavior
4. **Ad Detection**: Searches for ads using configured CSS selectors
5. **Ad Clicking**: Clicks on randomly selected ads with delays
6. **Cleanup**: Closes browser and rotates to next session

## Ad Detection Selectors

The bot uses multiple CSS selectors to find ads:

- Google Ads: `a[href*='googleadservices.com']`
- DoubleClick: `a[href*='doubleclick.net']`
- Generic: `.advertisement`, `[class*='ad']`, `[id*='ad']`
- Iframes: `iframe[src*='ads']`

You can customize these in `config.json`.

## Troubleshooting

### No proxies available
- Check your proxy configuration in `config.json`
- Verify proxy credentials are correct
- Test proxy connection manually

### Ads not found
- Add more specific ad selectors to `config.json`
- Check if ads are loaded dynamically (may need to wait longer)
- Inspect the page HTML to find ad element selectors

### Browser errors
- Make sure Playwright browsers are installed: `playwright install chromium`
- Check if proxy is working: test connection manually
- Try running with `headless: false` to see what's happening

### Proxy connection failed
- Verify proxy host, port, username, and password
- Check if proxy supports HTTP (not just SOCKS)
- Some proxies may require specific authentication methods

## Advanced Features

### Custom Ad Selectors

Add your own CSS selectors to detect ads:

```json
{
  "ad_selectors": [
    ".my-custom-ad-class",
    "#specific-ad-id",
    "div[data-ad-type='banner']"
  ]
}
```

### Human-like Behavior

The bot includes:
- Random scrolling patterns
- Variable wait times
- User agent rotation
- Natural click delays

## Requirements

- Python 3.8+
- Playwright
- Valid proxy service (or manual proxies)

## License

This project is provided as-is for educational purposes. Use responsibly and in compliance with all applicable laws and terms of service.

## Disclaimer

This tool is for educational and authorized testing purposes only. The authors are not responsible for any misuse of this software. Always ensure you have permission to automate interactions with websites and comply with all applicable laws and terms of service.

