#!/usr/bin/env python3
"""
Initial Data Load Script
Fetch last 6 years of EUR/USD data and store in SQLite database
"""

import sys
from datetime import datetime, timedelta
import pandas as pd
from utils.database import ForexDatabase
from utils.data_fetcher import ForexDataFetcher

def load_historical_data(years=6):
    """
    Load historical data for specified number of years
    
    Args:
        years: Number of years of historical data to fetch
    """
    print("=" * 70)
    print(f"EUR/USD Historical Data Loader - Loading {years} years of data")
    print("=" * 70)
    print()
    
    # Initialize database
    db = ForexDatabase()
    fetcher = ForexDataFetcher()
    
    # Check existing data
    print("📊 Checking existing data...")
    stats = db.get_stats()
    
    print(f"\n📁 Database: {stats['database_path']}")
    print(f"💾 Size: {stats['database_size'] / 1024:.2f} KB")
    print()
    
    for table, info in stats['tables'].items():
        timeframe = '1d' if table == 'daily_data' else '1wk'
        print(f"📈 {table.upper()}")
        print(f"   Records: {info['record_count']}")
        if info['record_count'] > 0:
            print(f"   Date Range: {info['date_range']['start']} to {info['date_range']['end']}")
            print(f"   Price Range: ${info['price_stats']['min']:.5f} - ${info['price_stats']['max']:.5f}")
        print()
    
    # Fetch and store daily data
    print(f"🔄 Fetching DAILY data for last {years} years...")
    try:
        df_daily = fetcher.fetch_yfinance(timeframe='1d', period=f'{years}y')
        
        if df_daily is not None and not df_daily.empty:
            print(f"✅ Fetched {len(df_daily)} daily records")
            print(f"   Date range: {df_daily['Date'].min()} to {df_daily['Date'].max()}")
            print(f"   Price range: ${df_daily['Close'].min():.5f} - ${df_daily['Close'].max():.5f}")
            
            # Store in database
            count = db.insert_data(df_daily, timeframe='1d')
            print(f"💾 Stored {count} daily records in database")
        else:
            print("❌ Failed to fetch daily data")
    except Exception as e:
        print(f"❌ Error fetching daily data: {e}")
    
    print()
    
    # Fetch and store weekly data
    print(f"🔄 Fetching WEEKLY data for last {years} years...")
    try:
        df_weekly = fetcher.fetch_yfinance(timeframe='1wk', period=f'{years}y')
        
        if df_weekly is not None and not df_weekly.empty:
            print(f"✅ Fetched {len(df_weekly)} weekly records")
            print(f"   Date range: {df_weekly['Date'].min()} to {df_weekly['Date'].max()}")
            print(f"   Price range: ${df_weekly['Close'].min():.5f} - ${df_weekly['Close'].max():.5f}")
            
            # Store in database
            count = db.insert_data(df_weekly, timeframe='1wk')
            print(f"💾 Stored {count} weekly records in database")
        else:
            print("❌ Failed to fetch weekly data")
    except Exception as e:
        print(f"❌ Error fetching weekly data: {e}")
    
    print()
    
    # Show final statistics
    print("📊 Final Database Statistics:")
    print("-" * 70)
    metadata = db.get_metadata()
    
    for table_name, meta in metadata.items():
        print(f"\n{table_name.upper()}")
        print(f"  Last Update: {meta['last_update']}")
        print(f"  Total Records: {meta['record_count']}")
        print(f"  Date Range: {meta['date_range']['start']} to {meta['date_range']['end']}")
    
    print()
    print("=" * 70)
    print("✅ Historical data load complete!")
    print("=" * 70)
    
    # Close database
    db.close()

if __name__ == '__main__':
    # Get years from command line argument or use default
    years = 6
    if len(sys.argv) > 1:
        try:
            years = int(sys.argv[1])
        except ValueError:
            print(f"Invalid years argument: {sys.argv[1]}, using default: 6 years")
    
    load_historical_data(years)
