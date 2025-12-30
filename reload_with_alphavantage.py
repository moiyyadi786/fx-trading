#!/usr/bin/env python3
"""
Reload all EUR/USD historical data from Alpha Vantage
This will replace the current yfinance data with more accurate Alpha Vantage data

IMPORTANT: You must have Alpha Vantage API key in .env file
Get free key at: https://www.alphavantage.co/support/#api-key
"""

import os
import sys
import pandas as pd
import requests
from datetime import datetime
from dotenv import load_dotenv

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.database import ForexDatabase

load_dotenv()

def fetch_full_alphavantage_data():
    """
    Fetch all available historical EUR/USD data from Alpha Vantage
    Uses 'outputsize=full' to get 20+ years of data in one API call
    """
    
    api_key = os.getenv('ALPHA_VANTAGE_API_KEY')
    
    if not api_key or api_key == 'your_api_key_here':
        print("\n❌ ERROR: Alpha Vantage API key not found!")
        print("\n📝 To fix this:")
        print("1. Get free API key: https://www.alphavantage.co/support/#api-key")
        print("2. Add to .env file:")
        print("   cd /Users/moiyyadi786/fx-trading")
        print("   echo 'ALPHA_VANTAGE_API_KEY=your_key_here' > .env")
        print("3. Run this script again")
        return None
    
    print("\n" + "="*80)
    print("📡 FETCHING FULL HISTORICAL DATA FROM ALPHA VANTAGE")
    print("="*80)
    print(f"\nAPI Key: {api_key[:8]}...")
    print("This will fetch 20+ years of EUR/USD daily data in one API call")
    print("Please wait, this may take 10-30 seconds...")
    print()
    
    try:
        url = 'https://www.alphavantage.co/query'
        params = {
            'function': 'FX_DAILY',
            'from_symbol': 'EUR',
            'to_symbol': 'USD',
            'apikey': api_key,
            'outputsize': 'full'  # Get ALL available historical data
        }
        
        print("🔄 Connecting to Alpha Vantage API...")
        response = requests.get(url, params=params, timeout=30)
        
        print("✅ Response received, parsing data...")
        data = response.json()
        
        # Check for errors
        if 'Error Message' in data:
            print(f"\n❌ API Error: {data['Error Message']}")
            return None
        
        if 'Note' in data:
            print(f"\n⚠️  Rate Limit Warning:")
            print(data['Note'])
            print("\nYou've exceeded 25 API calls today.")
            print("Please wait 24 hours and try again, or use yfinance as fallback.")
            return None
        
        if 'Time Series FX (Daily)' not in data:
            print(f"\n❌ Unexpected response structure: {list(data.keys())}")
            if 'Information' in data:
                print(f"Info: {data['Information']}")
            return None
        
        time_series = data['Time Series FX (Daily)']
        
        print(f"✅ Received {len(time_series)} days of data from Alpha Vantage")
        
        # Convert to DataFrame
        records = []
        for date_str, values in time_series.items():
            records.append({
                'Date': pd.to_datetime(date_str),
                'Open': float(values['1. open']),
                'High': float(values['2. high']),
                'Low': float(values['3. low']),
                'Close': float(values['4. close']),
                'Volume': 0  # Forex doesn't have volume
            })
        
        df = pd.DataFrame(records)
        df = df.sort_values('Date').reset_index(drop=True)
        
        print(f"\n📊 Data Summary:")
        print(f"   Records: {len(df)}")
        print(f"   Date range: {df['Date'].min().date()} to {df['Date'].max().date()}")
        print(f"   Price range: ${df['Close'].min():.5f} - ${df['Close'].max():.5f}")
        print(f"   Latest Close: ${df.iloc[-1]['Close']:.5f} ({df.iloc[-1]['Date'].date()})")
        
        return df
        
    except requests.exceptions.Timeout:
        print("\n❌ Connection timeout. Please check your internet and try again.")
        return None
    except Exception as e:
        print(f"\n❌ Error fetching data: {e}")
        import traceback
        traceback.print_exc()
        return None


def reload_database(df, timeframe='1d'):
    """
    Replace all data in database with new Alpha Vantage data
    """
    
    print("\n" + "="*80)
    print("💾 UPDATING DATABASE")
    print("="*80)
    
    try:
        db = ForexDatabase()
        
        # Get current database info
        old_info = db.get_data_range_info(timeframe)
        
        print(f"\n📊 Current Database:")
        print(f"   Records: {old_info['count']}")
        if old_info['count'] > 0:
            print(f"   Date range: {old_info['min_date']} to {old_info['max_date']}")
        
        # Determine table name based on timeframe
        table_name = 'daily_data' if timeframe == '1d' else 'weekly_data'
        
        # Clear existing data
        print(f"\n🗑️  Clearing old {table_name}...")
        cursor = db.conn.cursor()
        cursor.execute(f"DELETE FROM {table_name}")
        db.conn.commit()
        deleted_count = cursor.rowcount
        print(f"✅ Deleted {deleted_count} old records")
        
        # Insert new data
        print(f"\n📥 Inserting {len(df)} new records from Alpha Vantage...")
        db.insert_data(df, timeframe)
        
        # Get new database info
        new_info = db.get_data_range_info(timeframe)
        
        print(f"\n✅ Database Updated!")
        print(f"\n📊 New Database:")
        print(f"   Records: {new_info['count']}")
        print(f"   Date range: {new_info['min_date']} to {new_info['max_date']}")
        print(f"   Source: Alpha Vantage (professional-grade)")
        
        db.close()
        return True
        
    except Exception as e:
        print(f"\n❌ Database update failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("\n" + "="*80)
    print("🔄 EUR/USD DATA RELOAD - ALPHA VANTAGE")
    print("="*80)
    print("\nThis script will:")
    print("1. Fetch ALL historical EUR/USD data from Alpha Vantage (20+ years)")
    print("2. Replace current database content with accurate Alpha Vantage data")
    print("3. Update your dashboard to show professional-grade prices")
    print()
    print("⚠️  REQUIREMENTS:")
    print("   • Alpha Vantage API key in .env file")
    print("   • Internet connection")
    print("   • ~30 seconds of time")
    print()
    
    # Check if API key exists
    api_key = os.getenv('ALPHA_VANTAGE_API_KEY')
    if not api_key or api_key == 'your_api_key_here':
        print("❌ Alpha Vantage API key not found in .env file")
        print("\n📝 Setup Instructions:")
        print("1. Get free API key: https://www.alphavantage.co/support/#api-key")
        print("2. Create/update .env file:")
        print("   echo 'ALPHA_VANTAGE_API_KEY=your_key_here' > .env")
        print("3. Run this script again")
        return
    
    print(f"✅ API Key found: {api_key[:8]}...")
    print()
    
    response = input("Ready to proceed? This will replace all data. (yes/no): ")
    
    if response.lower() not in ['yes', 'y']:
        print("\n❌ Cancelled by user")
        return
    
    # Fetch data from Alpha Vantage
    df = fetch_full_alphavantage_data()
    
    if df is None or df.empty:
        print("\n❌ Failed to fetch data from Alpha Vantage")
        print("\nYou can:")
        print("1. Check your API key is correct")
        print("2. Try again in a few minutes")
        print("3. Check if you've exceeded rate limits (25 calls/day)")
        print("4. Keep using yfinance (less accurate)")
        return
    
    # Reload database
    success = reload_database(df)
    
    if success:
        print("\n" + "="*80)
        print("✅ SUCCESS!")
        print("="*80)
        print("\nYour database now contains accurate Alpha Vantage data!")
        print()
        print("📋 Next Steps:")
        print("1. Restart your dashboard: python3 app.py")
        print("2. Open: http://localhost:9000")
        print("3. Compare prices with your trading platform")
        print("4. Verify accuracy has improved")
        print()
        print("💡 From now on, daily syncs will use Alpha Vantage automatically")
        print()
    else:
        print("\n❌ Database update failed")
        print("Your old data is still intact, nothing was changed.")


if __name__ == "__main__":
    main()
