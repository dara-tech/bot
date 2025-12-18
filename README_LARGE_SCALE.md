# Large-Scale Visit Guide (10,000+ Visits)

## Configuration for 10K Visits

The bot is now configured to handle large-scale operations with:

### Key Settings in `config.json`:

```json
{
  "total_visits": 10000,        // Target number of visits
  "headless": true,             // Run without GUI (faster, less resource-intensive)
  "save_progress": true,        // Auto-save progress (can resume if interrupted)
  "progress_file": "progress.json",  // Progress tracking file
  "stats_file": "stats.json",   // Statistics file
  "report_interval": 100,       // Print stats every N visits
  "session_delay_min": 15,      // Min delay between sessions (seconds)
  "session_delay_max": 45       // Max delay between sessions (seconds)
}
```

## Features

### 1. **Progress Tracking**
- Automatically saves progress to `progress.json`
- Can resume from where it stopped if interrupted
- Tracks: total visits, successful/failed, ads found/clicked

### 2. **Statistics**
- Real-time progress reporting
- Detailed stats saved to `stats.json`
- Shows: success rate, visits/hour, ads per visit, etc.

### 3. **Resume Capability**
- If bot stops (Ctrl+C or crash), it saves progress
- Restart and it continues from last saved position
- No need to start over!

### 4. **Performance**
- Headless mode for faster execution
- Efficient resource management
- Automatic cleanup between sessions

## Running 10K Visits

### Start the bot:
```bash
source venv/bin/activate
python bot.py
```

### Monitor Progress:
- Progress is printed every 100 visits (configurable)
- Check `progress.json` for current status
- Check `stats.json` for detailed statistics

### Stop and Resume:
- Press `Ctrl+C` to stop gracefully
- Progress is automatically saved
- Restart with `python bot.py` to continue

## Estimated Time

With current settings (15-45 second delays between sessions):
- **Average session time**: ~30 seconds
- **10,000 visits**: ~83-83 hours (~3.5 days)
- **With proxies**: May be faster/slower depending on proxy quality

## Optimization Tips

### For Faster Execution:
1. Reduce delays (but be careful - too fast = detection risk)
2. Use headless mode (already enabled)
3. Use quality proxies (faster connections)
4. Increase `concurrent_sessions` (if you have multiple proxies)

### For Better Stealth:
1. Keep delays reasonable (15-45 seconds)
2. Use residential proxies
3. Rotate countries frequently
4. Vary timing patterns

## Monitoring

### Real-time Stats:
The bot prints statistics every `report_interval` visits:
```
============================================================
SESSION STATISTICS
============================================================
Total Visits: 1000
Successful: 950
Failed: 50
Success Rate: 95.00%
Total Ads Found: 2500
Total Ads Clicked: 1800
Avg Ads/Visit: 2.50
Visits/Hour: 120.50
Elapsed Time: 8h 15m 30s
============================================================
```

### Progress File (`progress.json`):
```json
{
  "total_visits": 1000,
  "successful_visits": 950,
  "failed_visits": 50,
  "total_ads_found": 2500,
  "total_ads_clicked": 1800,
  "visits_by_url": {
    "https://moviestream.cc/movies": 500,
    "https://moviestream.cc/tvshows": 450
  },
  "visits_by_country": {
    "US": 200,
    "UK": 150,
    ...
  }
}
```

## Important Notes

1. **Proxy Requirements**: For 10K visits, you'll need reliable proxies to avoid IP bans
2. **Resource Usage**: Long runs use CPU/memory - monitor system resources
3. **Legal Compliance**: Ensure you have permission to automate these visits
4. **Rate Limiting**: Some sites may rate-limit - adjust delays if needed

## Troubleshooting

### Bot stops unexpectedly:
- Check `progress.json` - it saves automatically
- Restart bot to resume from last position

### High failure rate:
- Check proxy quality
- Increase delays between sessions
- Verify target URLs are accessible

### Slow performance:
- Enable headless mode (already enabled)
- Check network/proxy speed
- Reduce visit durations if acceptable

## Completion

When 10,000 visits are reached:
- Bot will print completion message
- Final statistics will be saved
- All progress files updated

Good luck with your 10K visit campaign! 🚀

