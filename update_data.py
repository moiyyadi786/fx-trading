#!/usr/bin/env python3
"""
Incremental Data Update Script
Fetch only new data since last update and append to database
"""

from datetime import datetime, timedelta
import pandas as pd
from utils.database import ForexDatabase
from utils.data_fetcher import ForexDataFetcher

def update_data():
    """
    Update database with latest data
    Fetches only data from last stored date to today
    """
    print("=" * 70)
    print("EUR/USD Data Updater - Incremental Update")
    print("=" * 70)
    print()
    
    # Initialize database and fetcher
    db = ForexDatabase()
    fetcher = ForexDataFetcher()
    
    # Get current status
    print("📊 Checking database status...")
    metadata = db.get_metadata()
    
    if not metadata:
        print("⚠️  No data found in database!")
        print("💡 Run load_historical_data.py first to initialize the database")
        db.close()
        return
    
    print()
    
    # Update daily data
    print("🔄 Updating DAILY data...")
    latest_daily = db.get_latest_date(timeframe='1d')
    
    if latest_daily:
        days_behind = (datetime.now() - latest_daily).days
        print(f"   Last stored date: {latest_daily.strftime('%Y-%m-%d')}")
        print(f"   Days behind: {days_behind}")
        
        if days_behind > 0:
            # Fetch data from last date to today
            # Add a few extra days to account for gaps
            start_date = latest_daily - timedelta(days=5)
            
            print(f"   Fetching data from {start_date.strftime('%Y-%m-%d')} to today...")
            
            try:
                # Fetch recent data
                df_daily = fetcher.fetch_yfinance(timeframe='1d', period='1mo')
                
                if df_daily is not None and not df_daily.empty:
                    # Filter to only new data
                    df_daily['Date'] = pd.to_datetime(df_daily['Date'])
                    new_data = df_daily[df_daily['Date'] > latest_daily]
                    
                    if not new_data.empty:
                        print(f"   ✅ Found {len(new_data)} new daily records")
                        count = db.insert_data(new_data, timeframe='1d')
                        print(f"   💾 Added {count} records to database")
                    else:
                        print(f"   ✅ Database is already up to date")
                else:
                    print("   ❌ Failed to fetch daily data")
            except Exception as e:
                print(f"   ❌ Error updating daily data: {e}")
        else:
            print("   ✅ Daily data is already up to date")
    else:
        print("   ⚠️  No daily data found in database")
    
    print()
    
    # Update weekly data
    print("🔄 Updating WEEKLY data...")
    latest_weekly = db.get_latest_date(timeframe='1wk')
    
    if latest_weekly:
        days_behind = (datetime.now() - latest_weekly).days
        print(f"   Last stored date: {latest_weekly.strftime('%Y-%m-%d')}")
        print(f"   Days behind: {days_behind}")
        
        if days_behind > 7:  # Only update if more than a week behind
            print(f"   Fetching data from last 3 months...")
            
            try:
                # Fetch recent data
                df_weekly = fetcher.fetch_yfinance(timeframe='1wk', period='3mo')
                
                if df_weekly is not None and not df_weekly.empty:
                    # Filter to only new data
                    df_weekly['Date'] = pd.to_datetime(df_weekly['Date'])
                    new_data = df_weekly[df_weekly['Date'] > latest_weekly]
                    
                    if not new_data.empty:
                        print(f"   ✅ Found {len(new_data)} new weekly records")
                        count = db.insert_data(new_data, timeframe='1wk')
                        print(f"   💾 Added {count} records to database")
                    else:
                        print(f"   ✅ Database is already up to date")
                else:
                    print("   ❌ Failed to fetch weekly data")
            except Exception as e:
                print(f"   ❌ Error updating weekly data: {e}")
        else:
            print("   ✅ Weekly data is already up to date")
    else:
        print("   ⚠️  No weekly data found in database")
    
    print()
    
    # Show updated statistics
    print("📊 Updated Database Statistics:")
    print("-" * 70)
    metadata = db.get_metadata()
    
    for table_name, meta in metadata.items():
        print(f"\n{table_name.upper()}")
        print(f"  Last Update: {meta['last_update']}")
        print(f"  Total Records: {meta['record_count']}")
        print(f"  Date Range: {meta['date_range']['start']} to {meta['date_range']['end']}")
    
    print()
    print("=" * 70)
    print("✅ Data update complete!")
    print("=" * 70)
    
    # Close database
    db.close()

def check_status():
    """Quick status check without updating"""
    db = ForexDatabase()
    
    print("\n📊 Database Status:")
    print("-" * 50)
    
    for timeframe, label in [('1d', 'DAILY'), ('1wk', 'WEEKLY')]:
        latest = db.get_latest_date(timeframe)
        if latest:
            days_behind = (datetime.now() - latest).days
            status = "✅ Up to date" if days_behind <= 1 else f"⚠️  {days_behind} days behind"
            print(f"{label}: {latest.strftime('%Y-%m-%d')} - {status}")
        else:
            print(f"{label}: ❌ No data")
    
    print("-" * 50)
    db.close()

if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == 'status':
        check_status()
    else:
        update_data()
