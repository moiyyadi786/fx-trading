#!/usr/bin/env python3
"""
Test Alpha Vantage API connection and data quality
Run this after setting up your API key in .env file
"""

import os
import sys
import requests
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

def test_alpha_vantage():
    """Test Alpha Vantage API and show sample data"""
    
    print("\n" + "="*80)
    print("🔍 TESTING ALPHA VANTAGE API")
    print("="*80)
    
    # Check if API key is set
    api_key = os.getenv('ALPHA_VANTAGE_API_KEY')
    
    if not api_key or api_key == 'your_api_key_here':
        print("\n❌ ERROR: Alpha Vantage API key not found!")
        print("\nPlease follow these steps:")
        print("1. Get free API key: https://www.alphavantage.co/support/#api-key")
        print("2. Create .env file:")
        print("   cd /Users/moiyyadi786/fx-trading")
        print("   echo 'ALPHA_VANTAGE_API_KEY=YOUR_KEY_HERE' > .env")
        print("3. Run this script again")
        return False
    
    print(f"\n✅ API key found: {api_key[:8]}...")
    print("\n📡 Connecting to Alpha Vantage API...")
    
    try:
        # Test API call - get last 100 days of EUR/USD data
        url = 'https://www.alphavantage.co/query'
        params = {
            'function': 'FX_DAILY',
            'from_symbol': 'EUR',
            'to_symbol': 'USD',
            'apikey': api_key,
            'outputsize': 'compact'  # Last 100 days
        }
        
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        # Check for errors
        if 'Error Message' in data:
            print(f"\n❌ API Error: {data['Error Message']}")
            return False
        
        if 'Note' in data:
            print(f"\n⚠️  Rate Limit Warning: {data['Note']}")
            print("You may have exceeded the 25 calls/day limit.")
            print("Wait 24 hours and try again.")
            return False
        
        if 'Time Series FX (Daily)' not in data:
            print(f"\n❌ Unexpected response: {list(data.keys())}")
            print("Full response:", data)
            return False
        
        print("✅ Successfully connected to Alpha Vantage!")
        
        # Parse data
        time_series = data['Time Series FX (Daily)']
        
        # Convert to DataFrame
        records = []
        for date_str, values in time_series.items():
            records.append({
                'Date': pd.to_datetime(date_str),
                'Open': float(values['1. open']),
                'High': float(values['2. high']),
                'Low': float(values['3. low']),
                'Close': float(values['4. close'])
            })
        
        df = pd.DataFrame(records)
        df = df.sort_values('Date').reset_index(drop=True)
        
        print(f"✅ Received {len(df)} days of data")
        print(f"   Date range: {df['Date'].min().date()} to {df['Date'].max().date()}")
        
        # Show last 7 days
        print("\n" + "="*80)
        print("📊 EUR/USD DATA FROM ALPHA VANTAGE (Last 7 Days)")
        print("="*80)
        print("\nCompare these values with your trading platform:")
        print()
        
        for _, row in df.tail(7).iterrows():
            date_str = row['Date'].strftime('%Y-%m-%d %A')
            print(f"📅 {date_str}")
            print(f"   Open:  {row['Open']:.5f}")
            print(f"   High:  {row['High']:.5f}")
            print(f"   Low:   {row['Low']:.5f}")
            print(f"   Close: {row['Close']:.5f}")
            print()
        
        print("="*80)
        print("✅ TEST SUCCESSFUL!")
        print("="*80)
        print("\nAlpha Vantage is working correctly!")
        print()
        print("📋 Next Steps:")
        print("1. Compare the Close prices above with your trading platform")
        print("2. If they match better than yfinance, we'll switch to Alpha Vantage")
        print("3. Run: python3 reload_with_alphavantage.py (I'll create this)")
        print()
        
        return True
        
    except requests.exceptions.Timeout:
        print("\n❌ Connection timeout. Check your internet connection.")
        return False
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def compare_with_yfinance():
    """Compare Alpha Vantage data with yfinance data"""
    
    print("\n" + "="*80)
    print("🔄 COMPARING ALPHA VANTAGE vs YFINANCE")
    print("="*80)
    
    api_key = os.getenv('ALPHA_VANTAGE_API_KEY')
    if not api_key or api_key == 'your_api_key_here':
        print("\n⚠️  Skipping comparison - API key not set")
        return
    
    try:
        import yfinance as yf
        
        # Fetch from both sources
        print("\n📡 Fetching from Alpha Vantage...")
        url = 'https://www.alphavantage.co/query'
        params = {
            'function': 'FX_DAILY',
            'from_symbol': 'EUR',
            'to_symbol': 'USD',
            'apikey': api_key,
            'outputsize': 'compact'
        }
        response = requests.get(url, params=params, timeout=10)
        av_data = response.json()
        
        if 'Time Series FX (Daily)' not in av_data:
            print("⚠️  Could not fetch Alpha Vantage data")
            return
        
        print("📡 Fetching from yfinance...")
        ticker = yf.Ticker("EURUSD=X")
        yf_df = ticker.history(period='10d', interval='1d')
        yf_df.reset_index(inplace=True)
        yf_df['Date'] = pd.to_datetime(yf_df['Date']).dt.tz_convert('America/New_York').dt.tz_localize(None)
        
        # Parse Alpha Vantage data
        av_records = []
        for date_str, values in av_data['Time Series FX (Daily)'].items():
            av_records.append({
                'Date': pd.to_datetime(date_str),
                'Close': float(values['4. close'])
            })
        av_df = pd.DataFrame(av_records).sort_values('Date')
        
        # Find common dates
        common_dates = set(av_df['Date'].dt.date) & set(yf_df['Date'].dt.date)
        common_dates = sorted(list(common_dates))[-5:]  # Last 5 common dates
        
        print("\n📊 COMPARISON (Last 5 Common Dates):")
        print("="*80)
        print(f"{'Date':<15} {'Alpha Vantage':<15} {'yfinance':<15} {'Difference':<15}")
        print("-"*80)
        
        for date in common_dates:
            av_row = av_df[av_df['Date'].dt.date == date]
            yf_row = yf_df[yf_df['Date'].dt.date == date]
            
            if not av_row.empty and not yf_row.empty:
                av_close = av_row.iloc[0]['Close']
                yf_close = yf_row.iloc[0]['Close']
                diff = abs(av_close - yf_close)
                diff_pct = (diff / av_close) * 100
                
                print(f"{str(date):<15} {av_close:<15.5f} {yf_close:<15.5f} {diff:.5f} ({diff_pct:.3f}%)")
        
        print("="*80)
        print("\n💡 Compare both sources with your trading platform")
        print("   Which one is more accurate?")
        print()
        
    except Exception as e:
        print(f"\n⚠️  Comparison failed: {e}")


if __name__ == "__main__":
    print("\n🚀 Alpha Vantage API Test")
    print("="*80)
    
    success = test_alpha_vantage()
    
    if success:
        try:
            compare_with_yfinance()
        except:
            pass  # Comparison is optional
    
    print("\n" + "="*80)
    print("📝 Summary:")
    print("="*80)
    
    if success:
        print("✅ Alpha Vantage is working correctly")
        print("✅ You can now use it as your data source")
        print()
        print("Next: Tell me if these prices match your trading platform better!")
    else:
        print("❌ Alpha Vantage test failed")
        print()
        print("Please:")
        print("1. Get API key: https://www.alphavantage.co/support/#api-key")
        print("2. Add to .env file")
        print("3. Run this test again")
    
    print()
