#!/usr/bin/env python3
"""
SQLite Database Manager for EUR/USD Historical Data
Stores daily and weekly OHLCV data locally
"""

import sqlite3
import pandas as pd
from datetime import datetime, timedelta
from pathlib import Path
import os

class ForexDatabase:
    """Manage local SQLite database for forex data"""
    
    def __init__(self, db_path='data/forex_data.db'):
        """
        Initialize database connection
        
        Args:
            db_path: Path to SQLite database file (relative to project root)
        """
        # Ensure data directory exists
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # Connect to database (creates file if doesn't exist)
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row  # Enable column access by name
        
        # Create tables if they don't exist
        self._create_tables()
        
        print(f"✅ Connected to database: {db_path}")
    
    def _create_tables(self):
        """Create tables for daily and weekly data"""
        cursor = self.conn.cursor()
        
        # Daily data table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE UNIQUE NOT NULL,
                open REAL NOT NULL,
                high REAL NOT NULL,
                low REAL NOT NULL,
                close REAL NOT NULL,
                volume REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Weekly data table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS weekly_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE UNIQUE NOT NULL,
                open REAL NOT NULL,
                high REAL NOT NULL,
                low REAL NOT NULL,
                close REAL NOT NULL,
                volume REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Metadata table to track last update
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS metadata (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                table_name TEXT UNIQUE NOT NULL,
                last_update DATE,
                record_count INTEGER,
                date_range_start DATE,
                date_range_end DATE,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create indexes for faster queries
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_daily_date ON daily_data(date)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_weekly_date ON weekly_data(date)')
        
        self.conn.commit()
        print("✅ Database tables created/verified")
    
    def insert_data(self, df, timeframe='1d'):
        """
        Insert or update data in database
        
        Args:
            df: DataFrame with columns [Date, Open, High, Low, Close, Volume]
            timeframe: '1d' for daily or '1wk' for weekly
        """
        if df is None or df.empty:
            print("⚠️  No data to insert")
            return 0
        
        table_name = 'daily_data' if timeframe == '1d' else 'weekly_data'
        
        # Prepare data
        df = df.copy()
        df['Date'] = pd.to_datetime(df['Date']).dt.strftime('%Y-%m-%d')
        
        cursor = self.conn.cursor()
        inserted = 0
        updated = 0
        
        for _, row in df.iterrows():
            try:
                # Try to insert
                cursor.execute(f'''
                    INSERT INTO {table_name} (date, open, high, low, close, volume)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (row['Date'], row['Open'], row['High'], row['Low'], 
                      row['Close'], row.get('Volume', 0)))
                inserted += 1
            except sqlite3.IntegrityError:
                # Date already exists, update instead
                cursor.execute(f'''
                    UPDATE {table_name}
                    SET open = ?, high = ?, low = ?, close = ?, volume = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE date = ?
                ''', (row['Open'], row['High'], row['Low'], row['Close'], 
                      row.get('Volume', 0), row['Date']))
                updated += 1
        
        self.conn.commit()
        
        # Update metadata
        self._update_metadata(table_name)
        
        print(f"✅ {table_name}: Inserted {inserted} new records, Updated {updated} records")
        return inserted + updated
    
    def _update_metadata(self, table_name):
        """Update metadata table with latest info"""
        cursor = self.conn.cursor()
        
        # Get statistics
        cursor.execute(f'SELECT COUNT(*) as count, MIN(date) as min_date, MAX(date) as max_date FROM {table_name}')
        row = cursor.fetchone()
        
        if row['count'] > 0:
            # Insert or update metadata
            cursor.execute('''
                INSERT INTO metadata (table_name, last_update, record_count, date_range_start, date_range_end, updated_at)
                VALUES (?, date('now'), ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(table_name) DO UPDATE SET
                    last_update = date('now'),
                    record_count = excluded.record_count,
                    date_range_start = excluded.date_range_start,
                    date_range_end = excluded.date_range_end,
                    updated_at = CURRENT_TIMESTAMP
            ''', (table_name, row['count'], row['min_date'], row['max_date']))
            
            self.conn.commit()
    
    def get_data(self, timeframe='1d', start_date=None, end_date=None, limit=None):
        """
        Retrieve data from database
        
        Args:
            timeframe: '1d' for daily or '1wk' for weekly
            start_date: Start date (YYYY-MM-DD) or datetime
            end_date: End date (YYYY-MM-DD) or datetime
            limit: Maximum number of records to return (most recent)
        
        Returns:
            DataFrame with columns [Date, Open, High, Low, Close, Volume]
        """
        table_name = 'daily_data' if timeframe == '1d' else 'weekly_data'
        
        query = f'SELECT date as Date, open as Open, high as High, low as Low, close as Close, volume as Volume FROM {table_name}'
        conditions = []
        params = []
        
        if start_date:
            if isinstance(start_date, datetime):
                start_date = start_date.strftime('%Y-%m-%d')
            conditions.append('date >= ?')
            params.append(start_date)
        
        if end_date:
            if isinstance(end_date, datetime):
                end_date = end_date.strftime('%Y-%m-%d')
            conditions.append('date <= ?')
            params.append(end_date)
        
        if conditions:
            query += ' WHERE ' + ' AND '.join(conditions)
        
        query += ' ORDER BY date DESC'
        
        if limit:
            query += f' LIMIT {limit}'
        
        df = pd.read_sql_query(query, self.conn, params=params)
        
        # Convert Date column to datetime
        df['Date'] = pd.to_datetime(df['Date'])
        
        # Sort by date ascending (oldest first)
        df = df.sort_values('Date').reset_index(drop=True)
        
        return df
    
    def get_latest_date(self, timeframe='1d'):
        """
        Get the most recent date in the database
        
        Args:
            timeframe: '1d' for daily or '1wk' for weekly
        
        Returns:
            datetime object or None if no data
        """
        table_name = 'daily_data' if timeframe == '1d' else 'weekly_data'
        
        cursor = self.conn.cursor()
        cursor.execute(f'SELECT MAX(date) as max_date FROM {table_name}')
        row = cursor.fetchone()
        
        if row['max_date']:
            return pd.to_datetime(row['max_date'])
        return None
    
    def get_metadata(self):
        """Get database statistics"""
        cursor = self.conn.cursor()
        cursor.execute('SELECT * FROM metadata')
        rows = cursor.fetchall()
        
        metadata = {}
        for row in rows:
            metadata[row['table_name']] = {
                'last_update': row['last_update'],
                'record_count': row['record_count'],
                'date_range': {
                    'start': row['date_range_start'],
                    'end': row['date_range_end']
                }
            }
        
        return metadata
    
    def get_data_for_period(self, timeframe='1d', period='1y'):
        """
        Get data for a specific period (like yfinance periods)
        
        Args:
            timeframe: '1d' for daily or '1wk' for weekly
            period: '5d', '7d', '14d', '1mo', '2mo', '3mo', '4mo', '6mo', '9mo', '1y', '18mo', '2y', '3y', '4y', '5y', 'max'
        
        Returns:
            DataFrame
        """
        end_date = datetime.now()
        
        # Calculate start date based on period
        if period == '5d':
            start_date = end_date - timedelta(days=5)
        elif period == '7d':
            start_date = end_date - timedelta(days=7)
        elif period == '14d':
            start_date = end_date - timedelta(days=14)
        elif period == '1mo':
            start_date = end_date - timedelta(days=30)
        elif period == '2mo':
            start_date = end_date - timedelta(days=60)
        elif period == '3mo':
            start_date = end_date - timedelta(days=90)
        elif period == '4mo':
            start_date = end_date - timedelta(days=120)
        elif period == '6mo':
            start_date = end_date - timedelta(days=180)
        elif period == '9mo':
            start_date = end_date - timedelta(days=270)
        elif period == '1y':
            start_date = end_date - timedelta(days=365)
        elif period == '18mo':
            start_date = end_date - timedelta(days=547)  # 18 months ≈ 547 days
        elif period == '2y':
            start_date = end_date - timedelta(days=730)
        elif period == '3y':
            start_date = end_date - timedelta(days=1095)
        elif period == '4y':
            start_date = end_date - timedelta(days=1460)
        elif period == '5y':
            start_date = end_date - timedelta(days=1825)
        elif period == 'max':
            start_date = None
        else:
            # Default to 1 year
            start_date = end_date - timedelta(days=365)
        
        return self.get_data(timeframe, start_date, end_date)
    
    def delete_old_data(self, timeframe='1d', keep_days=2190):
        """
        Delete data older than specified days (default: 6 years)
        
        Args:
            timeframe: '1d' for daily or '1wk' for weekly
            keep_days: Number of days to keep
        
        Returns:
            Number of records deleted
        """
        table_name = 'daily_data' if timeframe == '1d' else 'weekly_data'
        cutoff_date = (datetime.now() - timedelta(days=keep_days)).strftime('%Y-%m-%d')
        
        cursor = self.conn.cursor()
        cursor.execute(f'SELECT COUNT(*) as count FROM {table_name} WHERE date < ?', (cutoff_date,))
        count = cursor.fetchone()['count']
        
        cursor.execute(f'DELETE FROM {table_name} WHERE date < ?', (cutoff_date,))
        self.conn.commit()
        
        # Update metadata
        self._update_metadata(table_name)
        
        print(f"🗑️  Deleted {count} records older than {cutoff_date}")
        return count
    
    def delete_last_date_records(self, timeframe='1d'):
        """
        Delete records for the most recent date only.
        This is useful when the last trading day might have incomplete data.
        
        Args:
            timeframe: '1d' for daily or '1wk' for weekly
            
        Returns:
            int: Number of records deleted
        """
        table_name = 'daily_data' if timeframe == '1d' else 'weekly_data'
        cursor = self.conn.cursor()
        
        # Get the most recent date
        cursor.execute(f'SELECT MAX(date) as max_date FROM {table_name}')
        row = cursor.fetchone()
        
        if row and row['max_date']:
            max_date = row['max_date']
            
            # Delete records for that date only
            cursor.execute(f'DELETE FROM {table_name} WHERE date = ?', (max_date,))
            deleted_count = cursor.rowcount
            
            self.conn.commit()
            print(f"🗑️  Deleted {deleted_count} record(s) for date {max_date} from {table_name}")
            
            return deleted_count
        else:
            print(f"ℹ️  No records found in {table_name}")
            return 0
    
    def get_data_range_info(self, timeframe='1d'):
        """
        Get information about the date range of stored data
        
        Args:
            timeframe: '1d' for daily or '1wk' for weekly
            
        Returns:
            dict: {'min_date': str, 'max_date': str, 'count': int}
        """
        table_name = 'daily_data' if timeframe == '1d' else 'weekly_data'
        cursor = self.conn.cursor()
        
        cursor.execute(f'''
            SELECT 
                MIN(date) as min_date,
                MAX(date) as max_date,
                COUNT(*) as count
            FROM {table_name}
        ''')
        
        row = cursor.fetchone()
        
        return {
            'min_date': row['min_date'] if row else None,
            'max_date': row['max_date'] if row else None,
            'count': row['count'] if row else 0
        }
    
    def get_stats(self):
        """Get detailed database statistics"""
        cursor = self.conn.cursor()
        
        stats = {
            'database_path': self.db_path,
            'database_size': os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0,
            'tables': {}
        }
        
        for table in ['daily_data', 'weekly_data']:
            cursor.execute(f'''
                SELECT 
                    COUNT(*) as count,
                    MIN(date) as min_date,
                    MAX(date) as max_date,
                    AVG(close) as avg_close,
                    MIN(close) as min_close,
                    MAX(close) as max_close
                FROM {table}
            ''')
            row = cursor.fetchone()
            
            stats['tables'][table] = {
                'record_count': row['count'],
                'date_range': {
                    'start': row['min_date'],
                    'end': row['max_date']
                },
                'price_stats': {
                    'avg': row['avg_close'],
                    'min': row['min_close'],
                    'max': row['max_close']
                }
            }
        
        return stats
    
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
            cursor = self.conn.cursor()
            cursor.execute(f'DELETE FROM {table_name} WHERE date >= ?', (date_str,))
            self.conn.commit()
            
            deleted_count = cursor.rowcount
            print(f"🗑️  Deleted {deleted_count} records from {table_name} after {date_str}")
            
        except Exception as e:
            print(f"❌ Error deleting data: {e}")
            raise
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            print("✅ Database connection closed")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()
