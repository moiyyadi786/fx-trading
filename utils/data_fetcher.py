import requests
import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import should_fetch_today_data, get_expected_latest_date, calculate_data_age_status

load_dotenv()

class ForexDataFetcher:
    """Fetch EUR/USD forex data from multiple sources"""
    
    def __init__(self, use_database=True, preferred_source='auto'):
        self.alpha_vantage_key = os.getenv('ALPHA_VANTAGE_API_KEY')
        self.twelve_data_key = os.getenv('TWELVE_DATA_API_KEY')
        self.use_database = use_database
        self.preferred_source = preferred_source  # 'auto', 'alphavantage', 'yfinance'
        self.db = None
        
        # Determine which source to use
        if preferred_source == 'auto':
            # Use Alpha Vantage if API key is available, otherwise yfinance
            if self.alpha_vantage_key and self.alpha_vantage_key != 'your_api_key_here':
                self.active_source = 'alphavantage'
                print("✅ Using Alpha Vantage as primary data source (professional-grade)")
            else:
                self.active_source = 'yfinance'
                print("⚠️  Using yfinance as data source (no API key found)")
                print("   For better accuracy, get free Alpha Vantage API key:")
                print("   https://www.alphavantage.co/support/#api-key")
        else:
            self.active_source = preferred_source
        
        # Initialize database connection if enabled
        if self.use_database:
            try:
                from utils.database import ForexDatabase
                self.db = ForexDatabase()
                print("✅ Database enabled for data fetching")
            except Exception as e:
                print(f"⚠️  Could not initialize database: {e}")
                self.use_database = False
    
    def fetch_data(self, timeframe='1d', period='1y', force_refresh=False):
        """
        Fetch data - ALWAYS uses database, never yfinance directly
        Use sync_data() to update the database
        
        Args:
            timeframe: '1d' for daily or '1wk' for weekly
            period: '5d', '7d', '14d', '1mo', '2mo', '3mo', '4mo', '6mo', '9mo', '1y', '18mo', '2y', '3y', '4y', '5y', 'max'
            force_refresh: Ignored - kept for compatibility
        
        Returns:
            DataFrame with EUR/USD data from database
        """
        # ALWAYS fetch from database
        if self.use_database and self.db:
            try:
                df = self.db.get_data_for_period(timeframe, period)
                
                if not df.empty:
                    latest_date = df['Date'].max()
                    days_old = (datetime.now() - pd.to_datetime(latest_date)).days
                    
                    print(f"✅ Loaded {len(df)} records from database (last update: {days_old} days ago)")
                    return df
                else:
                    print(f"⚠️  No data in database for {timeframe}. Please run sync_data() or load_historical_data.py")
                    return pd.DataFrame()
            except Exception as e:
                print(f"❌ Database query failed: {e}")
                return pd.DataFrame()
        else:
            print(f"❌ Database not available. Cannot fetch data.")
            return pd.DataFrame()
    
    def sync_data(self, timeframe='1d'):
        """
        Sync database with latest data from preferred source (Alpha Vantage or yfinance)
        
        Strategy:
        1. Always deletes the last date's data (might be incomplete intraday data)
        2. Fetches from last date to now (gets complete + today's intraday data)
        3. This ensures we always have the latest data, even if today is incomplete
        
        Args:
            timeframe: '1d' for daily or '1wk' for weekly
            
        Returns:
            dict with sync results
        """
        if not self.use_database or not self.db:
            return {'error': 'Database not available'}
        
        try:
            # Get database info
            info = self.db.get_data_range_info(timeframe)
            
            if info['count'] == 0:
                return {'error': 'No data in database. Run load_historical_data.py first'}
            
            latest_date = info['max_date']
            latest_dt = pd.to_datetime(latest_date)
            days_old = (datetime.now() - latest_dt).days
            
            # Get expected latest date based on forex market hours
            expected_date = get_expected_latest_date()
            should_fetch_today = should_fetch_today_data()
            
            print(f"📊 Database info:")
            print(f"   Last date: {latest_date} ({days_old} days ago)")
            print(f"   Expected latest: {expected_date}")
            print(f"   Should fetch today: {should_fetch_today}")
            print(f"   Total records: {info['count']}")
            print(f"   Date range: {info['min_date']} to {info['max_date']}")
            print(f"   Data source: {self.active_source}")
            
            # ALWAYS delete the last date's record (might be incomplete intraday data)
            deleted = self.db.delete_last_date_records(timeframe)
            print(f"🗑️  Deleted last date's data (potentially incomplete)")
            
            # Fetch fresh data from the last date to now
            start_date = latest_dt - timedelta(days=1)
            
            print(f"🔄 Fetching fresh data from {start_date.date()} to now...")
            
            # Try Alpha Vantage first if available, fallback to yfinance
            df = None
            if self.active_source == 'alphavantage':
                print(f"   Trying Alpha Vantage (primary source)...")
                df = self.fetch_alphavantage_range(start_date)
                
                if df is None or df.empty:
                    print(f"   ⚠️  Alpha Vantage failed, falling back to yfinance...")
                    df = self.fetch_yfinance_range(timeframe, start_date)
            else:
                print(f"   Using yfinance...")
                df = self.fetch_yfinance_range(timeframe, start_date)
            
            if df is None or df.empty:
                return {'error': f'Failed to fetch new data from {self.active_source}', 'deleted_records': deleted}
            
            # Insert fresh data (includes today's incomplete data if available)
            self.db.insert_data(df, timeframe)
            
            # Get updated info
            new_info = self.db.get_data_range_info(timeframe)
            new_latest = new_info['max_date']
            new_latest_dt = pd.to_datetime(new_latest)
            
            # Calculate data age status using market-aware logic
            age_status = calculate_data_age_status(new_latest_dt)
            
            result = {
                'success': True,
                'source': self.active_source,
                'old_latest': latest_date,
                'new_latest': new_latest,
                'records_deleted': deleted,
                'records_fetched': len(df),
                'total_records': new_info['count'],
                'days_old': age_status['days_old'],
                'status': age_status['status'],
                'status_message': age_status['message'],
                'is_today_data': new_latest_dt.date() == datetime.now().date()
            }
            
            print(f"✅ Sync complete!")
            print(f"   Source: {self.active_source}")
            print(f"   Deleted: {deleted} record(s) from {latest_date}")
            print(f"   Fetched: {len(df)} record(s)")
            print(f"   New latest: {new_latest}")
            print(f"   Status: {age_status['message']}")
            print(f"   Total in DB: {new_info['count']} records")
            
            if result['is_today_data']:
                print(f"   ⚡ Today's data included (may be incomplete until market close)")
            
            return result
            
        except Exception as e:
            print(f"❌ Sync failed: {e}")
            import traceback
            traceback.print_exc()
            return {'error': str(e)}
    
    def fetch_yfinance_range(self, timeframe='1d', start_date=None, fetch_today=True):
        """
        Fetch EUR/USD data from yfinance for a specific date range
        
        Strategy:
        - Uses period='Xd' to get today's incomplete data when fetch_today=True
        - This ensures we always get the latest available data, including today
        
        Args:
            timeframe: '1d' for daily or '1wk' for weekly
            start_date: datetime object for start date
            fetch_today: If True, uses period to include today's data
            
        Returns:
            DataFrame with EUR/USD data
        """
        try:
            ticker = yf.Ticker("EURUSD=X")
            
            # Calculate how many days to fetch
            if start_date:
                days_to_fetch = (datetime.now() - start_date).days + 2  # +2 to ensure we get today
            else:
                days_to_fetch = 7
            
            print(f"   Fetching from yfinance: last {days_to_fetch} days (includes today)")
            
            # Use period instead of start/end to get today's data
            # This is the KEY: period='Xd' includes today's incomplete data
            df = ticker.history(period=f'{days_to_fetch}d', interval=timeframe)
            
            # Alternative: Also try with end date as tomorrow to ensure today is included
            if df.empty or df.index[-1].date() < datetime.now().date():
                print(f"   Retrying with explicit date range including tomorrow...")
                start_str = (datetime.now() - timedelta(days=days_to_fetch)).strftime('%Y-%m-%d')
                end_str = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
                df = ticker.history(start=start_str, end=end_str, interval=timeframe)
            
            if df.empty:
                print("⚠️  No data retrieved from yfinance")
                return None
            
            df.reset_index(inplace=True)
            
            # Ensure required columns exist
            expected_columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
            available_columns = []
            
            for col in expected_columns:
                if col in df.columns:
                    available_columns.append(col)
            
            df = df[available_columns]
            
            # Convert from UTC to Eastern Time (EST/EDT), then remove timezone
            # This ensures dates align with US trading hours
            df['Date'] = pd.to_datetime(df['Date']).dt.tz_convert('America/New_York').dt.tz_localize(None)
            
            # Convert to proper numeric types
            for col in ['Open', 'High', 'Low', 'Close', 'Volume']:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # Remove any rows with NaN values
            df = df.dropna()
            
            # Filter to only data from start_date onwards
            if start_date:
                df = df[df['Date'] >= pd.Timestamp(start_date)]
            
            today = datetime.now().date()
            has_today = any(d.date() == today for d in df['Date'])
            
            print(f"✅ Fetched {len(df)} records from yfinance")
            print(f"   Date range: {df['Date'].min().date()} to {df['Date'].max().date()}")
            print(f"   Price range: ${df['Close'].min():.5f} - ${df['Close'].max():.5f}")
            if has_today:
                print(f"   ⚡ TODAY'S DATA INCLUDED ({today})")
            else:
                print(f"   ⚠️  Today's data ({today}) not available yet")
            
            return df
            
        except Exception as e:
            print(f"❌ Failed to fetch from yfinance: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def fetch_alphavantage_range(self, start_date=None):
        """
        Fetch EUR/USD data from Alpha Vantage for a specific date range
        
        Args:
            start_date: datetime object for start date (if None, gets last 100 days)
            
        Returns:
            DataFrame with EUR/USD data
        """
        if not self.alpha_vantage_key or self.alpha_vantage_key == 'your_api_key_here':
            print("⚠️  Alpha Vantage API key not set")
            return None
        
        try:
            print(f"   Fetching from Alpha Vantage API...")
            
            url = 'https://www.alphavantage.co/query'
            params = {
                'function': 'FX_DAILY',
                'from_symbol': 'EUR',
                'to_symbol': 'USD',
                'apikey': self.alpha_vantage_key,
                'outputsize': 'compact'  # Last 100 days (enough for sync)
            }
            
            response = requests.get(url, params=params, timeout=15)
            data = response.json()
            
            # Check for errors
            if 'Error Message' in data:
                print(f"❌ Alpha Vantage error: {data['Error Message']}")
                return None
            
            if 'Note' in data:
                print(f"⚠️  Alpha Vantage rate limit: {data['Note']}")
                print("   Exceeded 25 calls/day limit. Try again tomorrow or use yfinance.")
                return None
            
            if 'Time Series FX (Daily)' not in data:
                print(f"❌ Unexpected Alpha Vantage response: {list(data.keys())}")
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
                    'Close': float(values['4. close']),
                    'Volume': 0  # Alpha Vantage doesn't provide volume for forex
                })
            
            df = pd.DataFrame(records)
            df = df.sort_values('Date').reset_index(drop=True)
            
            # Filter to only data from start_date onwards
            if start_date:
                df = df[df['Date'] >= pd.Timestamp(start_date)]
            
            if df.empty:
                print("⚠️  No data in specified date range from Alpha Vantage")
                return None
            
            print(f"✅ Fetched {len(df)} records from Alpha Vantage")
            print(f"   Date range: {df['Date'].min().date()} to {df['Date'].max().date()}")
            print(f"   Price range: ${df['Close'].min():.5f} - ${df['Close'].max():.5f}")
            
            return df
            
        except requests.exceptions.Timeout:
            print(f"❌ Alpha Vantage connection timeout")
            return None
        except Exception as e:
            print(f"❌ Failed to fetch from Alpha Vantage: {e}")
            import traceback
            traceback.print_exc()
            return None
        
    def fetch_yfinance(self, timeframe='1d', period='1y'):
        """
        Fetch EUR/USD data using yfinance (free, no API key needed)
        
        Args:
            timeframe: '1m', '5m', '15m', '1h', '1d', '1wk', '1mo'
            period: '1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', 'max'
        """
        try:
            ticker = yf.Ticker("EURUSD=X")
            df = ticker.history(period=period, interval=timeframe)
            
            if df.empty:
                print("No data retrieved from yfinance")
                return None
                
            df.reset_index(inplace=True)
            
            # Handle different column structures from yfinance
            # Sometimes it returns different column sets
            expected_columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
            
            # Keep only the columns we need
            available_columns = []
            for col in expected_columns:
                if col in df.columns:
                    available_columns.append(col)
            
            df = df[available_columns]
            
            # Ensure Volume column exists
            if 'Volume' not in df.columns:
                df['Volume'] = 0
            
            # Reorder columns to match expected format
            df = df[expected_columns]
            
            # Remove timezone from Date column for Plotly compatibility
            if pd.api.types.is_datetime64_any_dtype(df['Date']):
                df['Date'] = pd.to_datetime(df['Date']).dt.tz_localize(None)
            
            # Ensure numeric columns are float
            for col in ['Open', 'High', 'Low', 'Close']:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            
            print(f"Successfully fetched {len(df)} records from yfinance")
            print(f"Price range: {df['Close'].min():.5f} - {df['Close'].max():.5f}")
            return df
            
        except Exception as e:
            print(f"Error fetching from yfinance: {e}")
            return None
    
    def fetch_alpha_vantage(self, function='FX_DAILY', outputsize='full'):
        """
        Fetch EUR/USD data from Alpha Vantage (requires API key)
        
        Args:
            function: 'FX_INTRADAY', 'FX_DAILY', 'FX_WEEKLY', 'FX_MONTHLY'
            outputsize: 'compact' (100 records) or 'full' (all available)
        """
        if not self.alpha_vantage_key or self.alpha_vantage_key == 'your_api_key_here':
            print("Alpha Vantage API key not set. Please update .env file")
            return None
            
        try:
            url = f'https://www.alphavantage.co/query'
            params = {
                'function': function,
                'from_symbol': 'EUR',
                'to_symbol': 'USD',
                'apikey': self.alpha_vantage_key,
                'outputsize': outputsize
            }
            
            if function == 'FX_INTRADAY':
                params['interval'] = '60min'
            
            response = requests.get(url, params=params)
            data = response.json()
            
            # Extract time series data
            if 'Time Series FX (Daily)' in data:
                time_series = data['Time Series FX (Daily)']
            elif 'Time Series FX (60min)' in data:
                time_series = data['Time Series FX (60min)']
            else:
                print(f"Unexpected API response: {data}")
                return None
            
            # Convert to DataFrame
            df = pd.DataFrame.from_dict(time_series, orient='index')
            df.reset_index(inplace=True)
            df.columns = ['Date', 'Open', 'High', 'Low', 'Close']
            df['Date'] = pd.to_datetime(df['Date'])
            
            # Convert string values to float
            for col in ['Open', 'High', 'Low', 'Close']:
                df[col] = df[col].astype(float)
            
            df.sort_values('Date', inplace=True)
            
            print(f"Successfully fetched {len(df)} records from Alpha Vantage")
            return df
            
        except Exception as e:
            print(f"Error fetching from Alpha Vantage: {e}")
            return None
    
    def save_data(self, df, filename='eurusd_data.csv'):
        """Save data to CSV file"""
        if df is not None:
            filepath = os.path.join('data', filename)
            df.to_csv(filepath, index=False)
            print(f"Data saved to {filepath}")
            return filepath
        return None
    
    def load_data(self, filename='eurusd_data.csv'):
        """Load data from CSV file"""
        try:
            filepath = os.path.join('data', filename)
            df = pd.read_csv(filepath)
            df['Date'] = pd.to_datetime(df['Date'])
            print(f"Data loaded from {filepath}")
            return df
        except Exception as e:
            print(f"Error loading data: {e}")
            return None

    def close(self):
        """Close database connection if open"""
        if self.db:
            self.db.close()
            self.db = None
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()

if __name__ == "__main__":
    # Test the data fetcher
    fetcher = ForexDataFetcher()
    
    # Fetch 1 year of daily data (free, no API key needed)
    print("\nFetching daily data for 1 year...")
    df_daily = fetcher.fetch_yfinance(timeframe='1d', period='1y')
    if df_daily is not None:
        fetcher.save_data(df_daily, 'eurusd_daily.csv')
        print(df_daily.head())
        print(df_daily.tail())
