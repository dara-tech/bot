#!/usr/bin/env python3
"""
Example usage of the AdBot
"""

import asyncio
from bot import AdBot

async def example_single_session():
    """Example: Run a single session"""
    bot = AdBot("config.json")
    bot.load_proxies()
    
    # Visit a website from US
    await bot.run_session("https://example.com", country="US")


async def example_multiple_sessions():
    """Example: Run multiple sessions with different countries"""
    bot = AdBot("config.json")
    bot.load_proxies()
    
    urls = [
        "https://example.com",
        "https://another-site.com"
    ]
    
    countries = ["US", "UK", "CA", "DE"]
    
    await bot.run_multiple_sessions(urls, countries)


async def example_custom_config():
    """Example: Use custom configuration"""
    # You can modify config programmatically
    import json
    
    custom_config = {
        "target_urls": ["https://example.com"],
        "countries": ["US"],
        "proxy_provider": "manual",
        "proxies": [
            {
                "host": "proxy.example.com",
                "port": 8080,
                "username": "user",
                "password": "pass",
                "country": "US"
            }
        ],
        "ad_selectors": [
            "a[href*='googleadservices.com']",
            ".advertisement"
        ],
        "visit_duration_min": 10,
        "visit_duration_max": 20,
        "headless": False
    }
    
    # Save to temporary config
    with open("temp_config.json", "w") as f:
        json.dump(custom_config, f, indent=2)
    
    bot = AdBot("temp_config.json")
    bot.load_proxies()
    await bot.run_session("https://example.com", country="US")


if __name__ == "__main__":
    # Run example
    asyncio.run(example_single_session())
    # asyncio.run(example_multiple_sessions())
    # asyncio.run(example_custom_config())

