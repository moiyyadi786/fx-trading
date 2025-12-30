#!/usr/bin/env python3
"""
Test Database Setup
Verify database operations
"""

from utils.database import ForexDatabase
from utils.data_fetcher import ForexDataFetcher
import pandas as pd

print("=" * 70)
print("Database Setup Test")
print("=" * 70)
print()

# Test 1: Database connection
print("1️⃣  Testing database connection...")
try:
    db = ForexDatabase()
    print("   ✅ Database connected successfully")
except Exception as e:
    print(f"   ❌ Database connection failed: {e}")
    exit(1)

# Test 2: Check tables exist
print("\n2️⃣  Checking database tables...")
try:
    stats = db.get_stats()
    print(f"   ✅ Tables exist: {list(stats['tables'].keys())}")
    print(f"   📁 Database path: {stats['database_path']}")
    print(f"   💾 Database size: {stats['database_size'] / 1024:.2f} KB")
except Exception as e:
    print(f"   ❌ Table check failed: {e}")

# Test 3: Check data
print("\n3️⃣  Checking stored data...")
for timeframe, label in [('1d', 'DAILY'), ('1wk', 'WEEKLY')]:
    latest = db.get_latest_date(timeframe)
    if latest:
        df = db.get_data_for_period(timeframe, '1mo')
        print(f"   ✅ {label}: {len(df)} records, latest: {latest.strftime('%Y-%m-%d')}")
    else:
        print(f"   ⚠️  {label}: No data found")

# Test 4: Test data fetcher with database
print("\n4️⃣  Testing ForexDataFetcher with database...")
try:
    fetcher = ForexDataFetcher(use_database=True)
    df = fetcher.fetch_data(timeframe='1d', period='1mo')
    if df is not None and not df.empty:
        print(f"   ✅ Fetched {len(df)} records")
        print(f"   📅 Date range: {df['Date'].min()} to {df['Date'].max()}")
        print(f"   💵 Price range: ${df['Close'].min():.5f} - ${df['Close'].max():.5f}")
    else:
        print(f"   ⚠️  No data returned")
    fetcher.close()
except Exception as e:
    print(f"   ❌ Fetch failed: {e}")

# Test 5: Metadata
print("\n5️⃣  Checking metadata...")
try:
    metadata = db.get_metadata()
    for table, meta in metadata.items():
        print(f"   📊 {table}:")
        print(f"      Records: {meta['record_count']}")
        print(f"      Range: {meta['date_range']['start']} to {meta['date_range']['end']}")
        print(f"      Last update: {meta['last_update']}")
except Exception as e:
    print(f"   ❌ Metadata check failed: {e}")

# Close
db.close()

print()
print("=" * 70)
print("✅ Database test complete!")
print("=" * 70)
