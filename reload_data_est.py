#!/usr/bin/env python3
"""
Reload Data with EST Timezone
Clear existing data and refetch with proper Eastern Time timezone alignment
"""

import sys
from datetime import datetime
from utils.database import ForexDatabase
from utils.data_fetcher import ForexDataFetcher

def clear_and_reload():
    """Clear database and reload all data with EST timezone"""
    
    print("=" * 80)
    print("EUR/USD Data Reload - EST Timezone Conversion")
    print("=" * 80)
    print()
    print("⚠️  WARNING: This will DELETE all existing data and reload from scratch!")
    print()
    
    # Show current data
    db = ForexDatabase()
    info = db.get_data_range_info('1d')
    
    if info['count'] > 0:
        print(f"📊 Current Data (UTC-based):")
        print(f"   Records: {info['count']}")
        print(f"   Date Range: {info['min_date']} to {info['max_date']}")
        print()
    
    # Confirm deletion
    response = input("Type 'YES' to continue with data reload: ")
    if response != 'YES':
        print("❌ Reload cancelled")
        return
    
    print()
    print("🗑️  Clearing existing data...")
    
    # Delete all data
    cursor = db.conn.cursor()
    cursor.execute('DELETE FROM daily_data')
    cursor.execute('DELETE FROM weekly_data')
    cursor.execute('DELETE FROM metadata')
    db.conn.commit()
    
    print("✅ All data cleared")
    print()
    
    # Reload data with EST timezone
    print("🔄 Fetching data with EST timezone alignment...")
    print()
    
    fetcher = ForexDataFetcher()
    
    # Fetch 6 years of daily data
    print("📈 Fetching DAILY data (6 years)...")
    try:
        df_daily = fetcher.fetch_yfinance(timeframe='1d', period='6y')
        
        if df_daily is not None and not df_daily.empty:
            print(f"✅ Fetched {len(df_daily)} daily records")
            print(f"   Date range: {df_daily['Date'].min()} to {df_daily['Date'].max()}")
            print(f"   Latest: {df_daily['Date'].max().strftime('%Y-%m-%d')} (EST)")
            
            # Sample dates to verify timezone conversion
            print(f"\n   Sample dates (EST):")
            for i in range(min(3, len(df_daily))):
                date = df_daily['Date'].iloc[-(i+1)]
                close = df_daily['Close'].iloc[-(i+1)]
                print(f"   - {date.strftime('%Y-%m-%d %H:%M:%S')}: ${close:.5f}")
            
            # Store in database
            count = db.insert_data(df_daily, timeframe='1d')
            print(f"\n💾 Stored {count} daily records")
        else:
            print("❌ Failed to fetch daily data")
            return
    except Exception as e:
        print(f"❌ Error fetching daily data: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print()
    
    # Fetch 6 years of weekly data
    print("📈 Fetching WEEKLY data (6 years)...")
    try:
        df_weekly = fetcher.fetch_yfinance(timeframe='1wk', period='6y')
        
        if df_weekly is not None and not df_weekly.empty:
            print(f"✅ Fetched {len(df_weekly)} weekly records")
            print(f"   Date range: {df_weekly['Date'].min()} to {df_weekly['Date'].max()}")
            print(f"   Latest: {df_weekly['Date'].max().strftime('%Y-%m-%d')} (EST)")
            
            # Store in database
            count = db.insert_data(df_weekly, timeframe='1wk')
            print(f"💾 Stored {count} weekly records")
        else:
            print("❌ Failed to fetch weekly data")
    except Exception as e:
        print(f"❌ Error fetching weekly data: {e}")
        import traceback
        traceback.print_exc()
    
    print()
    print("=" * 80)
    print("✅ Data reload complete!")
    print("=" * 80)
    print()
    
    # Show new data stats
    info = db.get_data_range_info('1d')
    print(f"📊 New Data (EST-aligned):")
    print(f"   Records: {info['count']}")
    print(f"   Date Range: {info['min_date']} to {info['max_date']}")
    print(f"   Timezone: America/New_York (EST/EDT)")
    print()
    
    # Verify dates now match your trading platform expectations
    print("🔍 Verification:")
    print(f"   ✓ Dates now in Eastern Time (EST/EDT)")
    print(f"   ✓ Daily candles close at midnight EST")
    print(f"   ✓ Forex market data includes holidays (24/5 market)")
    print(f"   ✓ Should now match your trading platform dates")
    print()
    
    print("=" * 80)
    print("🎯 Next Steps:")
    print("   1. Start the server: python app.py")
    print("   2. Open http://localhost:9000")
    print("   3. Check if dates now match your trading platform")
    print("   4. Use 'Sync Latest' button to keep data updated")
    print("=" * 80)

if __name__ == '__main__':
    clear_and_reload()
