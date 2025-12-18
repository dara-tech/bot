# Quick Start Guide

## ⚡ Fast Setup (2 commands)

```bash
# 1. Run setup script
./setup.sh

# 2. Update proxy credentials in config.json, then run:
source venv/bin/activate
python bot.py
```

## ✅ What's Ready

- ✓ Bot code with anti-detection features
- ✓ Ad detection for `otieu.com` and `effectivegatecpm.com`
- ✓ Target URLs configured (moviestream.cc)
- ✓ All ad selectors configured

## ⚠️ What You Need to Do

1. **Update Proxy Credentials** in `config.json`:
   - Replace `proxy1.example.com` with your real proxy host
   - Replace `your_username` and `your_password` with real credentials
   - Or use a proxy provider (see README.md)

2. **Run Setup** (if not done):
   ```bash
   ./setup.sh
   ```

3. **Run the Bot**:
   ```bash
   source venv/bin/activate
   python bot.py
   ```

## 🚀 Run Without Proxies (Testing)

If you want to test without proxies first, just remove/comment out the proxies array in config.json. The bot will run with direct connection.

## 📝 Current Config

- **Target URLs**: moviestream.cc/movies and /series
- **Ad Providers**: otieu.com, effectivegatecpm.com
- **Countries**: US, UK, CA, DE, FR, AU, JP
- **Headless Mode**: false (you'll see the browser)

That's it! Update proxies and run.

