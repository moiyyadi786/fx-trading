#!/usr/bin/env python3
"""
Quick Data Reload with EST Timezone (Auto-confirm)
"""

from utils.database import ForexDatabase
from utils.data_fetcher import ForexDataFetcher

print("=" * 80)
print("🔄 Clearing and reloading data with EST timezone...")
print("=" * 80)

# Clear database
db = ForexDatabase()
cursor = db.conn.cursor()
cursor.execute('DELETE FROM daily_data')
cursor.execute('DELETE FROM weekly_data')
cursor.execute('DELETE FROM metadata')
db.conn.commit()
print("✅ Database cleared")

# Reload data
fetcher = ForexDataFetcher()

print("\n📈 Fetching 6 years of daily data (EST timezone)...")
df_daily = fetcher.fetch_yfinance(timeframe='1d', period='6y')
if df_daily is not None and not df_daily.empty:
    count = db.insert_data(df_daily, timeframe='1d')
    print(f"✅ Stored {count} daily records")
    print(f"   Latest: {df_daily['Date'].max().strftime('%Y-%m-%d')}")
    
print("\n📈 Fetching 6 years of weekly data (EST timezone)...")
df_weekly = fetcher.fetch_yfinance(timeframe='1wk', period='6y')
if df_weekly is not None and not df_weekly.empty:
    count = db.insert_data(df_weekly, timeframe='1wk')
    print(f"✅ Stored {count} weekly records")
    print(f"   Latest: {df_weekly['Date'].max().strftime('%Y-%m-%d')}")

print("\n" + "=" * 80)
print("✅ Reload complete! Data now in EST timezone")
print("=" * 80)

# Verify
info = db.get_data_range_info('1d')
print(f"\n📊 Database Stats:")
print(f"   Records: {info['count']}")
print(f"   Range: {info['min_date']} to {info['max_date']}")
print(f"   Timezone: EST/EDT (America/New_York)")
