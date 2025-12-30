#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Quick Data Status Checker
Run this anytime to check if your data is up-to-date
"""

from utils.database import ForexDatabase
import sqlite3
from datetime import datetime, timedelta
import sys

def check_data_status():
    """Check if database has current data"""
    
    print("=" * 70)
    print("EUR/USD Trading Dashboard - Data Status Check")
    print("=" * 70)
    
    db = ForexDatabase()
    conn = sqlite3.connect('data/forex_data.db')
    cursor = conn.cursor()
    
    # Get latest data info
    latest = cursor.execute('SELECT MAX(date) FROM daily_data').fetchone()[0]
    total = cursor.execute('SELECT COUNT(*) FROM daily_data').fetchone()[0]
    
    # Get latest price
    latest_record = cursor.execute(
        'SELECT date, open, high, low, close FROM daily_data ORDER BY date DESC LIMIT 1'
    ).fetchone()
    
    today = datetime.now()
    latest_date = datetime.strptime(latest, "%Y-%m-%d")
    days_old = (today - latest_date).days
    
    # Determine if weekend
    is_weekend = today.weekday() >= 5  # 5=Sat, 6=Sun
    
    print(f"\nCurrent Date: {today.strftime('%Y-%m-%d %A')}")
    print(f"Latest Data: {latest}")
    print(f"Latest Price: ${latest_record[4]:.5f}")
    print(f"Total Records: {total:,}")
    print(f"\nData Age: {days_old} day(s) old")
    
    # Status assessment
    print("\n" + "=" * 70)
    print("STATUS ASSESSMENT")
    print("=" * 70)
    
    if days_old == 0:
        print("EXCELLENT: Data is up-to-date for today!")
        print("   No action needed.")
        status = "EXCELLENT"
    elif days_old == 1:
        if is_weekend and latest_date.weekday() == 4:  # Friday data on weekend
            print("GOOD: Data is from Friday (market closed on weekends)")
            print("   This is expected. Market will resume Monday.")
            status = "GOOD"
        else:
            print("WARNING: Data is 1 day old")
            print("   Consider running sync to get latest data.")
            status = "WARNING"
    elif days_old <= 3:
        if is_weekend or today.weekday() == 0:  # Weekend or Monday
            print("ACCEPTABLE: Weekend or Monday morning")
            print("   Run sync to get latest available data.")
            status = "ACCEPTABLE"
        else:
            print(f"WARNING: Data is {days_old} days old")
            print("   SYNC REQUIRED - Run: python3 update_data.py")
            status = "WARNING"
    else:
        print(f"CRITICAL: Data is {days_old} days old!")
        print("   IMMEDIATE SYNC REQUIRED - Run: python3 update_data.py")
        status = "CRITICAL"
    
    # Latest records preview
    print("\n" + "=" * 70)
    print("LATEST 5 RECORDS")
    print("=" * 70)
    recent = cursor.execute(
        'SELECT date, open, high, low, close FROM daily_data ORDER BY date DESC LIMIT 5'
    ).fetchall()
    
    for row in recent:
        print(f"{row[0]}: O=${row[1]:.5f} H=${row[2]:.5f} L=${row[3]:.5f} C=${row[4]:.5f}")
    
    # Recommendations
    print("\n" + "=" * 70)
    print("RECOMMENDATIONS")
    print("=" * 70)
    
    if status in ["WARNING", "CRITICAL"]:
        print("\nTo sync data, choose one of:")
        print("   1. Click 'Sync Latest' button in the dashboard")
        print("   2. Run: python3 update_data.py")
        print("   3. Restart the dashboard to trigger auto-sync")
        
    if status in ["EXCELLENT", "GOOD"]:
        print("\nData is current!")
        print("   Just refresh your browser (F5 or Cmd+R) to see latest chart")
    
    print("\nFor more info, see: DATA_SYNC_GUIDE.md")
    print("=" * 70)
    
    conn.close()
    db.close()
    
    # Return exit code based on status
    if status == "CRITICAL":
        return 2
    elif status == "WARNING":
        return 1
    else:
        return 0

if __name__ == "__main__":
    try:
        exit_code = check_data_status()
        sys.exit(exit_code)
    except Exception as e:
        print(f"\nError checking data status: {e}")
        sys.exit(3)
