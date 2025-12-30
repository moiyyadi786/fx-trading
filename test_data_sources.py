#!/usr/bin/env python3
"""
Test and compare data from multiple forex data sources:
- yfinance (current source)
- Alpha Vantage (with user's API key)
- Twelve Data (with user's API key)

This will help identify which source provides the most accurate EUR/USD data.
"""

import os
import pandas as pd
import requests
import yfinance as yf
from datetime import datetime, timedelta
from dotenv import load_dotenv
from tabulate import tabulate

load_dotenv()

class DataSourceTester:
    def __init__(self):
        self.alpha_vantage_key = os.getenv('ALPHA_VANTAGE_API_KEY')
        self.twelve_data_key = os.getenv('TWELVE_DATA_API_KEY')
        
    def fetch_yfinance(self, days=10):
        """Fetch last N days from yfinance"""
        print("\n📊 Testing yfinance...")
        try:
            ticker = yf.Ticker("EURUSD=X")
            df = ticker.history(period=f"{days}d", interval='1d')
            
            if df.empty:
                print("❌ No data from yfinance")
                return None
            
            df.reset_index(inplace=True)
            # Convert from UTC to EST/EDT
            df['Date'] = pd.to_datetime(df['Date']).dt.tz_convert('America/New_York').dt.tz_localize(None)
            df = df[['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]
            
            print(f"✅ yfinance: {len(df)} records")
            print(f"   Date range: {df['Date'].min().date()} to {df['Date'].max().date()}")
            return df
            
        except Exception as e:
            print(f"❌ yfinance error: {e}")
            return None
    
    def fetch_alpha_vantage(self, days=10):
        """Fetch last N days from Alpha Vantage"""
        print("\n📊 Testing Alpha Vantage...")
        
        if not self.alpha_vantage_key or self.alpha_vantage_key == 'your_api_key_here':
            print("❌ Alpha Vantage API key not set")
            return None
        
        try:
            url = 'https://www.alphavantage.co/query'
            params = {
                'function': 'FX_DAILY',
                'from_symbol': 'EUR',
                'to_symbol': 'USD',
                'apikey': self.alpha_vantage_key,
                'outputsize': 'compact'  # Last 100 days
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            # Check for error messages
            if 'Error Message' in data:
                print(f"❌ Alpha Vantage error: {data['Error Message']}")
                return None
            
            if 'Note' in data:
                print(f"⚠️  Alpha Vantage rate limit: {data['Note']}")
                return None
            
            # Extract time series data
            if 'Time Series FX (Daily)' not in data:
                print(f"❌ Unexpected response: {list(data.keys())}")
                return None
            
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
            
            # Get last N days
            df = df.tail(days)
            
            print(f"✅ Alpha Vantage: {len(df)} records")
            print(f"   Date range: {df['Date'].min().date()} to {df['Date'].max().date()}")
            return df
            
        except Exception as e:
            print(f"❌ Alpha Vantage error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def fetch_twelve_data(self, days=10):
        """Fetch last N days from Twelve Data"""
        print("\n📊 Testing Twelve Data...")
        
        if not self.twelve_data_key or self.twelve_data_key == 'your_api_key_here':
            print("❌ Twelve Data API key not set")
            return None
        
        try:
            url = 'https://api.twelvedata.com/time_series'
            
            # Calculate end date (today) and start date
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days+5)  # Get extra days to ensure we have enough
            
            params = {
                'symbol': 'EUR/USD',
                'interval': '1day',
                'start_date': start_date.strftime('%Y-%m-%d'),
                'end_date': end_date.strftime('%Y-%m-%d'),
                'apikey': self.twelve_data_key,
                'format': 'JSON'
            }
            
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            
            # Check for errors
            if 'status' in data and data['status'] == 'error':
                print(f"❌ Twelve Data error: {data.get('message', 'Unknown error')}")
                return None
            
            if 'values' not in data:
                print(f"❌ Unexpected response: {list(data.keys())}")
                return None
            
            # Convert to DataFrame
            records = []
            for item in data['values']:
                records.append({
                    'Date': pd.to_datetime(item['datetime']),
                    'Open': float(item['open']),
                    'High': float(item['high']),
                    'Low': float(item['low']),
                    'Close': float(item['close'])
                })
            
            df = pd.DataFrame(records)
            df = df.sort_values('Date').reset_index(drop=True)
            
            # Get last N days
            df = df.tail(days)
            
            print(f"✅ Twelve Data: {len(df)} records")
            print(f"   Date range: {df['Date'].min().date()} to {df['Date'].max().date()}")
            return df
            
        except Exception as e:
            print(f"❌ Twelve Data error: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def compare_sources(self, days=7):
        """Compare all three data sources"""
        print("\n" + "="*80)
        print("🔍 COMPARING FOREX DATA SOURCES")
        print("="*80)
        
        # Fetch from all sources
        yf_df = self.fetch_yfinance(days)
        av_df = self.fetch_alpha_vantage(days)
        td_df = self.fetch_twelve_data(days)
        
        # Store all dataframes
        sources = {}
        if yf_df is not None:
            sources['yfinance'] = yf_df
        if av_df is not None:
            sources['AlphaVantage'] = av_df
        if td_df is not None:
            sources['TwelveData'] = td_df
        
        if len(sources) == 0:
            print("\n❌ No data sources available for comparison")
            return
        
        print(f"\n✅ Successfully fetched data from {len(sources)} source(s)")
        
        # Find common dates across all available sources
        if len(sources) == 1:
            print(f"\n⚠️  Only 1 source available, cannot compare")
            source_name = list(sources.keys())[0]
            df = sources[source_name]
            print(f"\n📊 {source_name} Data (Last 5 days):")
            print(df.tail(5).to_string(index=False))
            return
        
        # Get intersection of dates
        date_sets = [set(df['Date'].dt.date) for df in sources.values()]
        common_dates = set.intersection(*date_sets)
        
        if not common_dates:
            print("\n⚠️  No common dates found across sources")
            return
        
        common_dates = sorted(list(common_dates))[-5:]  # Last 5 common dates
        
        print(f"\n📅 Comparing last {len(common_dates)} common dates:")
        print(f"   {common_dates[0]} to {common_dates[-1]}")
        
        # Build comparison table
        comparison = []
        
        for date in common_dates:
            row = {'Date': date}
            
            for source_name, df in sources.items():
                date_data = df[df['Date'].dt.date == date]
                if not date_data.empty:
                    close_price = date_data.iloc[0]['Close']
                    row[f'{source_name}_Close'] = f"{close_price:.5f}"
                else:
                    row[f'{source_name}_Close'] = "N/A"
            
            # Calculate differences if we have multiple sources
            if len(sources) >= 2:
                prices = []
                for source_name, df in sources.items():
                    date_data = df[df['Date'].dt.date == date]
                    if not date_data.empty:
                        prices.append(date_data.iloc[0]['Close'])
                
                if len(prices) >= 2:
                    max_diff = max(prices) - min(prices)
                    max_diff_pct = (max_diff / min(prices)) * 100
                    row['MaxDiff'] = f"{max_diff:.5f} ({max_diff_pct:.3f}%)"
                else:
                    row['MaxDiff'] = "N/A"
            
            comparison.append(row)
        
        # Print comparison table
        print("\n📊 CLOSE PRICE COMPARISON:")
        print(tabulate(comparison, headers='keys', tablefmt='grid'))
        
        # Print detailed comparison for the most recent date
        if comparison:
            latest = comparison[-1]
            print(f"\n🔎 MOST RECENT DATE DETAILS ({latest['Date']}):")
            
            for source_name in sources.keys():
                close_key = f'{source_name}_Close'
                if close_key in latest and latest[close_key] != "N/A":
                    print(f"   {source_name:15s}: {latest[close_key]}")
            
            if 'MaxDiff' in latest and latest['MaxDiff'] != "N/A":
                print(f"\n   Maximum Difference: {latest['MaxDiff']}")
        
        # Show OHLC comparison for latest date
        print(f"\n📈 FULL OHLC DATA FOR LATEST DATE ({common_dates[-1]}):")
        for source_name, df in sources.items():
            date_data = df[df['Date'].dt.date == common_dates[-1]]
            if not date_data.empty:
                row = date_data.iloc[0]
                print(f"\n   {source_name}:")
                print(f"      Open:  {row['Open']:.5f}")
                print(f"      High:  {row['High']:.5f}")
                print(f"      Low:   {row['Low']:.5f}")
                print(f"      Close: {row['Close']:.5f}")
        
        # Recommendations
        print("\n" + "="*80)
        print("💡 RECOMMENDATIONS")
        print("="*80)
        
        print("\n1. Compare the values above with your trading platform")
        print("2. Identify which source matches your platform most closely")
        print("3. If differences are significant, we'll switch to the most accurate source")
        
        print("\nData source characteristics:")
        print("   • yfinance:     Free, no API key, but may have accuracy issues")
        print("   • Alpha Vantage: Requires API key, limited free tier (25 calls/day)")
        print("   • Twelve Data:   Requires API key, limited free tier (8 calls/day)")
        
        print("\n✅ Test complete!")


def main():
    tester = DataSourceTester()
    
    print("🚀 EUR/USD Data Source Comparison Tool")
    print("This will fetch the last 7 days of data from available sources")
    print()
    
    input("Press Enter to start the comparison...")
    
    tester.compare_sources(days=7)
    
    print("\n" + "="*80)
    print("NEXT STEPS:")
    print("="*80)
    print()
    print("1. Check which source has the most accurate Close prices")
    print("2. Let me know which source to use, and I'll update the system")
    print("3. We'll then reload all historical data from the better source")
    print()


if __name__ == "__main__":
    main()
