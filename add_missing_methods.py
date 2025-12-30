#!/usr/bin/env python3
"""
Script to add missing methods to data_fetcher.py and database.py
"""

# Method to add to data_fetcher.py (after sync_data method)
fetch_yfinance_range_method = '''
    def fetch_yfinance_range(self, timeframe='1d', start_date=None, end_date=None):
        """
        Fetch EUR/USD data from yfinance for a specific date range
        
        Args:
            timeframe: '1d' for daily or '1wk' for weekly
            start_date: datetime object for start date
            end_date: datetime object for end date (defaults to now)
        
        Returns:
            DataFrame with EUR/USD data
        """
        try:
            if end_date is None:
                end_date = datetime.now()
            
            # Convert to string format for yfinance
            start_str = start_date.strftime('%Y-%m-%d')
            end_str = end_date.strftime('%Y-%m-%d')
            
            print(f"Fetching yfinance data from {start_str} to {end_str}...")
            
            ticker = yf.Ticker("EURUSD=X")
            df = ticker.history(start=start_str, end=end_str, interval=timeframe)
            
            if df.empty:
                print("No data retrieved from yfinance")
                return None
                
            df.reset_index(inplace=True)
            
            # Handle different column structures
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
            
            # Reorder columns
            df = df[expected_columns]
            
            # Remove timezone from Date column
            if pd.api.types.is_datetime64_any_dtype(df['Date']):
                df['Date'] = pd.to_datetime(df['Date']).dt.tz_localize(None)
            
            # Ensure numeric columns are float
            for col in ['Open', 'High', 'Low', 'Close']:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            
            print(f"Successfully fetched {len(df)} records from yfinance")
            return df
            
        except Exception as e:
            print(f"Error fetching from yfinance: {e}")
            return None
'''

# Method to add to database.py (after get_latest_date method)
delete_data_after_method = '''
    def delete_data_after(self, date, timeframe='1d'):
        """
        Delete records after a specific date (used when replacing incomplete data)
        
        Args:
            date: datetime object or string (YYYY-MM-DD)
            timeframe: '1d' for daily or '1wk' for weekly
        """
        try:
            # Convert date to string if needed
            if isinstance(date, datetime):
                date_str = date.strftime('%Y-%m-%d')
            else:
                date_str = str(date)
            
            table_name = 'daily_data' if timeframe == '1d' else 'weekly_data'
            
            # Delete records on or after the date
            self.cursor.execute(f'DELETE FROM {table_name} WHERE date >= ?', (date_str,))
            self.conn.commit()
            
            deleted_count = self.cursor.rowcount
            print(f"🗑️  Deleted {deleted_count} records from {table_name} after {date_str}")
            
        except Exception as e:
            print(f"❌ Error deleting data: {e}")
            raise
'''

print("=" * 70)
print("Adding Missing Methods")
print("=" * 70)

# Read data_fetcher.py
with open('utils/data_fetcher.py', 'r') as f:
    data_fetcher_content = f.read()

# Check if method already exists
if 'def fetch_yfinance_range' in data_fetcher_content:
    print("✅ fetch_yfinance_range already exists in data_fetcher.py")
else:
    # Find the position after sync_data method
    # We'll insert before the fetch_yfinance method
    insert_pos = data_fetcher_content.find('    def fetch_yfinance(self, timeframe=')
    
    if insert_pos > 0:
        # Insert the new method
        new_content = (
            data_fetcher_content[:insert_pos] +
            fetch_yfinance_range_method + '\n' +
            data_fetcher_content[insert_pos:]
        )
        
        with open('utils/data_fetcher.py', 'w') as f:
            f.write(new_content)
        
        print("✅ Added fetch_yfinance_range method to data_fetcher.py")
    else:
        print("❌ Could not find insertion point in data_fetcher.py")

# Read database.py
with open('utils/database.py', 'r') as f:
    database_content = f.read()

# Check if method already exists
if 'def delete_data_after' in database_content:
    print("✅ delete_data_after already exists in database.py")
else:
    # Find the position after get_latest_date method
    # We'll insert before the close method
    insert_pos = database_content.find('    def close(self):')
    
    if insert_pos > 0:
        # Insert the new method
        new_content = (
            database_content[:insert_pos] +
            delete_data_after_method + '\n' +
            database_content[insert_pos:]
        )
        
        with open('utils/database.py', 'w') as f:
            f.write(new_content)
        
        print("✅ Added delete_data_after method to database.py")
    else:
        print("❌ Could not find insertion point in database.py")

print("\n" + "=" * 70)
print("Done! The missing methods have been added.")
print("=" * 70)
