# 📊 Data Sync Guide - Keeping Your Dashboard Up-to-Date

## ✅ Issue Resolved: December 19, 2025 Data

### Problem
The dashboard was showing old data (December 12, 2025) when viewing on December 19, 2025.

### Root Cause
The SQLite database hadn't been synced since December 18. The application fetches data from the local database (not the internet), so it showed the last available data.

### Solution Applied
```bash
python3 update_data.py
```

**Result**: Database now contains data up to **December 19, 2025** with 1,569 total daily records.

---

## 🔄 How to Keep Data Current

### Method 1: Use the Sync Button (Recommended)
1. Open the dashboard at http://localhost:9000
2. Click the **"🔄 Sync Latest"** button in the UI
3. Wait for success message
4. Refresh the page (F5 or Cmd+R)

### Method 2: Run Update Script
```bash
cd /Users/moiyyadi786/fx-trading
python3 update_data.py
```

### Method 3: Use Cron Job (Automated Daily Updates)
Set up a daily cron job to automatically update data:

```bash
# Edit crontab
crontab -e

# Add this line to run update every day at 6 PM (after market close)
0 18 * * 1-5 cd /Users/moiyyadi786/fx-trading && /usr/bin/python3 update_data.py >> logs/sync.log 2>&1
```

---

## 📅 Understanding Forex Data Timing

### Market Hours (Eastern Time)
- **Opens**: Sunday 5:00 PM ET
- **Closes**: Friday 5:00 PM ET
- **24/5 Trading**: Continuous trading Mon-Fri

### Data Availability
- **Real-time**: During market hours
- **Daily Close**: Available after 5:00 PM ET
- **Weekend**: No new data (market closed)

### When to Sync
- ✅ **Best time**: After 6:00 PM ET on weekdays
- ✅ **Before trading**: Morning before market analysis
- ⚠️ **Avoid**: During weekend (no new data available)

---

## 🔍 Checking Data Freshness

### Quick Check Script
```bash
cd /Users/moiyyadi786/fx-trading
python3 << 'EOF'
from utils.database import ForexDatabase
import sqlite3
from datetime import datetime

db = ForexDatabase()
conn = sqlite3.connect('data/forex_data.db')
cursor = conn.cursor()

latest = cursor.execute('SELECT MAX(date) FROM daily_data').fetchone()[0]
today = datetime.now().strftime('%Y-%m-%d')
days_old = (datetime.now() - datetime.strptime(latest, "%Y-%m-%d")).days

print(f'📅 Today: {today}')
print(f'📊 Latest data: {latest}')
print(f'⏰ Age: {days_old} day(s) old')

if days_old == 0:
    print('✅ Data is up-to-date!')
elif days_old == 1:
    print('⚠️  Data is 1 day old - consider syncing')
else:
    print(f'❌ Data is {days_old} days old - SYNC REQUIRED')

conn.close()
db.close()
EOF
```

### Expected Output
```
📅 Today: 2025-12-19
📊 Latest data: 2025-12-19
⏰ Age: 0 day(s) old
✅ Data is up-to-date!
```

---

## 🛠️ Troubleshooting

### Problem: Sync button doesn't update data
**Solution**: 
1. Check if Flask server is running
2. Open browser console (F12) for error messages
3. Run manual update: `python3 update_data.py`

### Problem: "No data for today yet"
**Possible Causes**:
- Market hasn't closed yet (data not available)
- Weekend (no trading)
- Holiday (market closed)
- yfinance API delay

**Solution**: Wait until after market close (5:00 PM ET)

### Problem: Database locked error
**Solution**: 
```bash
# Close all Python processes
ps aux | grep python | grep fx-trading | awk '{print $2}' | xargs kill -9

# Restart Flask server
python3 app.py
```

### Problem: yfinance fetch fails
**Check internet connection**:
```bash
ping -c 3 query1.finance.yahoo.com
```

**Manual test**:
```bash
python3 << 'EOF'
import yfinance as yf
ticker = yf.Ticker("EURUSD=X")
df = ticker.history(period="5d")
print(df)
EOF
```

---

## 📊 Data Update Strategy

### Daily Workflow
```
1. Morning: Check data freshness
2. If old: Run update_data.py
3. Open dashboard
4. Analyze with latest data
5. Before EOD: Sync again for final prices
```

### Weekend Handling
- ❌ No new data on Saturday/Sunday
- ✅ Last data will be from Friday
- ⏰ Sync on Monday morning for fresh data

### Holiday Schedule
Check Forex market holiday calendar:
- Major holidays may have no trading
- Database will show last trading day
- Normal for data to be 1-3 days old during holidays

---

## 🔧 Advanced: Automatic Background Sync

### Option 1: Systemd Timer (Linux/macOS)
Create a service file:

```bash
# Create service
sudo nano /Library/LaunchDaemons/com.fx-trading.sync.plist

# Add content:
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.fx-trading.sync</string>
    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>/Users/moiyyadi786/fx-trading/update_data.py</string>
    </array>
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>18</integer>
        <key>Minute</key>
        <integer>0</integer>
    </dict>
</dict>
</plist>

# Load the service
sudo launchctl load /Library/LaunchDaemons/com.fx-trading.sync.plist
```

### Option 2: Python Script with Scheduler
Create `auto_sync.py`:

```python
import schedule
import time
from utils.data_fetcher import ForexDataFetcher

def sync_job():
    print(f"🔄 Auto-sync triggered at {time.strftime('%Y-%m-%d %H:%M:%S')}")
    fetcher = ForexDataFetcher(use_database=True)
    result = fetcher.sync_data(timeframe='1d')
    print(f"✅ Sync result: {result}")
    fetcher.close()

# Schedule sync every day at 6 PM
schedule.every().day.at("18:00").do(sync_job)

print("🚀 Auto-sync scheduler started")
print("⏰ Will sync daily at 6:00 PM")

while True:
    schedule.run_pending()
    time.sleep(60)  # Check every minute
```

Run in background:
```bash
nohup python3 auto_sync.py > logs/auto_sync.log 2>&1 &
```

---

## 📈 Monitoring Data Quality

### Check for Gaps
```python
from utils.database import ForexDatabase
import pandas as pd

db = ForexDatabase()
df = db.get_data('1d', limit=100)

# Check for missing dates (should only skip weekends)
df['Date'] = pd.to_datetime(df['Date'])
date_range = pd.date_range(start=df['Date'].min(), end=df['Date'].max(), freq='D')
missing_dates = date_range.difference(df['Date'])

# Filter out weekends (5=Saturday, 6=Sunday)
missing_weekdays = [d for d in missing_dates if d.weekday() < 5]

if missing_weekdays:
    print(f"⚠️  Missing data for {len(missing_weekdays)} weekdays:")
    for date in missing_weekdays[:10]:  # Show first 10
        print(f"   - {date.strftime('%Y-%m-%d')}")
else:
    print("✅ No gaps in data (weekends excluded)")
```

---

## 🎯 Best Practices

### Daily Checklist
- [ ] Check data age before analysis
- [ ] Sync if data is >1 day old
- [ ] Verify latest price matches market
- [ ] Refresh browser after sync

### Weekly Maintenance
- [ ] Run `python3 test_database.py` to verify integrity
- [ ] Check database size (should be ~40-50 KB)
- [ ] Clear browser cache if charts seem stuck
- [ ] Restart Flask server for clean state

### Monthly Tasks
- [ ] Backup database: `cp data/forex_data.db data/forex_data_backup_$(date +%Y%m).db`
- [ ] Check for yfinance updates: `pip3 install --upgrade yfinance`
- [ ] Review sync logs for errors

---

## 📞 Quick Reference

### Check Data Age
```bash
python3 -c "from utils.database import ForexDatabase; import sqlite3; from datetime import datetime; db = ForexDatabase(); conn = sqlite3.connect('data/forex_data.db'); latest = conn.execute('SELECT MAX(date) FROM daily_data').fetchone()[0]; print(f'Latest: {latest}'); conn.close()"
```

### Force Sync
```bash
python3 update_data.py
```

### View Latest Record
```bash
python3 -c "from utils.database import ForexDatabase; import sqlite3; db = ForexDatabase(); conn = sqlite3.connect('data/forex_data.db'); row = conn.execute('SELECT * FROM daily_data ORDER BY date DESC LIMIT 1').fetchone(); print(f'{row[1]}: ${row[5]:.5f}'); conn.close()"
```

---

## ✅ Current Status (December 19, 2025)

```
📊 Database Status: UP-TO-DATE
📅 Latest Date: 2025-12-19
💰 Latest Price: $1.17257
📈 Total Records: 1,569 daily records
🕐 Last Sync: Just completed
✅ Action Required: Refresh browser to see new data
```

---

## 🎓 Understanding the Data Flow

```
┌─────────────────────────────────────────────────────┐
│              Data Flow Diagram                       │
└─────────────────────────────────────────────────────┘

                    Yahoo Finance API
                           ↓
                    (Only on sync)
                           ↓
                   ┌───────────────┐
                   │ yfinance lib  │
                   └───────────────┘
                           ↓
                   ┌───────────────┐
                   │ update_data.py│
                   │   OR          │
                   │ Sync Button   │
                   └───────────────┘
                           ↓
                   ┌───────────────┐
                   │ SQLite DB     │ ← Normal Operation
                   │ forex_data.db │    (No internet)
                   └───────────────┘
                           ↓
                   ┌───────────────┐
                   │ Flask App     │
                   └───────────────┘
                           ↓
                   ┌───────────────┐
                   │ Browser UI    │
                   └───────────────┘
```

**Key Points**:
- Dashboard ALWAYS reads from SQLite
- No internet needed for normal viewing
- Sync updates the database from Yahoo
- Browser may cache old data (refresh needed)

---

## 🚀 Next Steps

1. **Refresh your browser** to see December 19 data
2. **Set up daily sync** using one of the methods above
3. **Check data age** before important trading decisions
4. **Bookmark this guide** for future reference

---

**Remember**: The dashboard is designed to work offline after initial data load. This means you need to manually sync or set up automatic syncing to keep data current. This is a feature, not a bug - it provides fast load times and offline capability!

📊 Happy Trading! 💰
