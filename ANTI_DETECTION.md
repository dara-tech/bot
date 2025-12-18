# Anti-Detection Features

This document explains the anti-detection measures implemented to avoid detection by ad providers and websites.

## Stealth Features Implemented

### 1. **WebDriver Property Removal**
- Removes `navigator.webdriver` property that identifies automated browsers
- Makes the browser appear as a normal user browser

### 2. **Fingerprint Randomization**
- **Canvas Fingerprinting Protection**: Adds random noise to canvas operations to prevent fingerprinting
- **WebGL Fingerprint Spoofing**: Overrides WebGL parameters to appear as standard hardware
- **Screen Properties**: Standardizes screen dimensions to common values
- **Hardware Properties**: Randomizes CPU cores and device memory

### 3. **Browser Automation Flags**
- Removes Chrome DevTools Protocol (CDP) automation flags
- Disables automation-controlled features
- Hides automation indicators in browser console

### 4. **Navigator Properties Override**
- **Plugins**: Returns realistic plugin list
- **Languages**: Sets appropriate language preferences
- **Connection**: Simulates realistic network conditions
- **Battery API**: Returns realistic battery status
- **Permissions**: Overrides permission queries

### 5. **Human-like Mouse Movement**
- Uses Bezier curves for natural mouse movement
- Random control points create realistic paths
- Slight random offsets before clicking
- Variable hover times before clicks

### 6. **Timing Randomization**
- Random delays between actions
- Variable scroll speeds
- Human-like reading times
- Random wait periods between sessions

### 7. **HTTP Headers**
- Realistic browser headers
- Proper Accept-Language settings
- Standard browser request headers
- No automation-specific headers

### 8. **User Agent Rotation**
- Multiple realistic user agents
- Rotates between different browsers and OS
- Matches user agent with other browser properties

### 9. **Browser Arguments**
- Disables automation detection features
- Removes infobars and automation indicators
- Standard browser flags

### 10. **Ad Detection for Specific Providers**
- Detects ads from `otieu.com` and `effectivegatecpm.com`
- Searches for links containing ad provider domains
- Multiple selector strategies for finding ads

## Configuration Tips

### To Maximize Stealth:

1. **Use Residential Proxies**: Residential proxies are harder to detect than datacenter proxies
2. **Rotate Countries**: Use different countries for each session
3. **Increase Delays**: Longer delays make behavior more human-like
4. **Limit Sessions**: Don't run too many sessions from the same IP
5. **Vary Timing**: Use wide ranges for timing to avoid patterns

### Recommended Settings:

```json
{
  "visit_duration_min": 10,
  "visit_duration_max": 30,
  "click_delay_min": 5,
  "click_delay_max": 15,
  "headless": false
}
```

## Detection Risks

Even with these measures, detection is still possible through:

1. **Behavioral Analysis**: Unusual click patterns
2. **IP Reputation**: Known proxy/VPN IPs
3. **Session Patterns**: Too many sessions from same IP
4. **Advanced Fingerprinting**: Server-side analysis
5. **Machine Learning**: ML-based bot detection

## Best Practices

1. **Use Quality Proxies**: Invest in residential proxies with good reputation
2. **Limit Frequency**: Don't click too many ads in short time
3. **Vary Behavior**: Randomize all timing and actions
4. **Monitor Success**: Track if ads are being detected/blocked
5. **Rotate Everything**: IPs, user agents, timing, behavior

## Testing Stealth

To test if your bot is being detected:

1. Visit a bot detection test site (e.g., https://bot.sannysoft.com/)
2. Check browser console for automation flags
3. Monitor if ads are loading and clickable
4. Check if sessions are being blocked

## Notes

- No anti-detection method is 100% foolproof
- Ad providers continuously improve detection
- Always comply with terms of service
- Use responsibly and ethically

