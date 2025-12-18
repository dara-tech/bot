#!/usr/bin/env python3
"""
Setup verification script - Check if bot is ready to run
"""

import sys
import json
import os

def check_dependencies():
    """Check if required packages are installed"""
    print("Checking dependencies...")
    missing = []
    
    try:
        import playwright
        print("✓ playwright installed")
    except ImportError:
        missing.append("playwright")
        print("✗ playwright NOT installed")
    
    try:
        import requests
        print("✓ requests installed")
    except ImportError:
        missing.append("requests")
        print("✗ requests NOT installed")
    
    if missing:
        print(f"\n⚠ Missing dependencies: {', '.join(missing)}")
        print("Run: pip install -r requirements.txt")
        print("Then: playwright install chromium")
        return False
    
    return True

def check_playwright_browsers():
    """Check if Playwright browsers are installed"""
    print("\nChecking Playwright browsers...")
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True)
                browser.close()
                print("✓ Chromium browser installed")
                return True
            except Exception as e:
                print(f"✗ Chromium browser NOT installed: {e}")
                print("Run: playwright install chromium")
                return False
    except Exception as e:
        print(f"✗ Error checking browsers: {e}")
        return False

def check_config():
    """Check configuration file"""
    print("\nChecking configuration...")
    
    if not os.path.exists("config.json"):
        print("✗ config.json not found")
        return False
    
    try:
        with open("config.json", "r") as f:
            config = json.load(f)
        
        print("✓ config.json found and valid")
        
        # Check target URLs
        urls = config.get("target_urls", [])
        if not urls:
            print("⚠ No target URLs configured")
        else:
            print(f"✓ {len(urls)} target URL(s) configured")
            for url in urls:
                print(f"  - {url}")
        
        # Check proxies
        proxy_provider = config.get("proxy_provider", "manual")
        print(f"✓ Proxy provider: {proxy_provider}")
        
        if proxy_provider == "manual":
            proxies = config.get("proxies", [])
            if not proxies:
                print("⚠ No proxies configured")
                print("  The bot will run without proxy (direct connection)")
            else:
                placeholder_count = 0
                for proxy in proxies:
                    if "example.com" in proxy.get("host", "") or "your_username" in proxy.get("username", ""):
                        placeholder_count += 1
                
                if placeholder_count > 0:
                    print(f"⚠ {placeholder_count} proxy(ies) have placeholder values")
                    print("  Update config.json with real proxy credentials")
                else:
                    print(f"✓ {len(proxies)} proxy(ies) configured")
        
        # Check ad selectors
        selectors = config.get("ad_selectors", [])
        print(f"✓ {len(selectors)} ad selector(s) configured")
        
        # Check if specific ad providers are in selectors
        has_otieu = any("otieu.com" in s for s in selectors)
        has_effectivegate = any("effectivegatecpm.com" in s for s in selectors)
        
        if has_otieu:
            print("✓ otieu.com ad detection configured")
        if has_effectivegate:
            print("✓ effectivegatecpm.com ad detection configured")
        
        return True
        
    except json.JSONDecodeError as e:
        print(f"✗ config.json is invalid JSON: {e}")
        return False
    except Exception as e:
        print(f"✗ Error reading config.json: {e}")
        return False

def main():
    """Run all checks"""
    print("=" * 60)
    print("Bot Setup Verification")
    print("=" * 60)
    
    all_ok = True
    
    # Check dependencies
    if not check_dependencies():
        all_ok = False
    
    # Check browsers
    if not check_playwright_browsers():
        all_ok = False
    
    # Check config
    if not check_config():
        all_ok = False
    
    print("\n" + "=" * 60)
    if all_ok:
        print("✓ Setup looks good! Bot should be ready to run.")
        print("\nTo run the bot:")
        print("  python bot.py")
        print("\nNote: If proxies have placeholder values, update config.json first")
    else:
        print("⚠ Setup incomplete. Please fix the issues above.")
    print("=" * 60)
    
    return 0 if all_ok else 1

if __name__ == "__main__":
    sys.exit(main())

