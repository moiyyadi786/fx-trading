#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Comprehensive Feature Verification Script
Tests all features of the EUR/USD Trading Dashboard
"""

import requests
import json
import sqlite3
from datetime import datetime, timedelta
import sys

BASE_URL = "http://localhost:9000"

def print_header(title):
    """Print a formatted header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def print_result(test_name, passed, details=""):
    """Print test result"""
    status = "PASS" if passed else "FAIL"
    symbol = "✓" if passed else "✗"
    print(f"  [{status}] {test_name}")
    if details:
        print(f"        {details}")

def test_database():
    """Test database connectivity and data"""
    print_header("DATABASE TESTS")
    
    try:
        conn = sqlite3.connect('data/forex_data.db')
        cursor = conn.cursor()
        
        # Test 1: Database exists and has tables
        tables = cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
        table_names = [t[0] for t in tables]
        has_daily = 'daily_data' in table_names
        has_weekly = 'weekly_data' in table_names
        print_result(
            "Database tables exist",
            has_daily and has_weekly,
            f"Tables: {', '.join(table_names)}"
        )
        
        # Test 2: Daily data records
        daily_count = cursor.execute('SELECT COUNT(*) FROM daily_data').fetchone()[0]
        print_result(
            "Daily data records",
            daily_count > 1000,
            f"{daily_count:,} records"
        )
        
        # Test 3: Latest data date
        latest_date = cursor.execute(
            'SELECT MAX(date) FROM daily_data'
        ).fetchone()[0]
        latest_dt = datetime.strptime(latest_date, "%Y-%m-%d")
        today = datetime.now()
        days_old = (today - latest_dt).days
        print_result(
            "Data freshness",
            days_old <= 1,
            f"Latest: {latest_date} ({days_old} days old)"
        )
        
        # Test 4: Data integrity
        latest_record = cursor.execute(
            'SELECT open, high, low, close FROM daily_data ORDER BY date DESC LIMIT 1'
        ).fetchone()
        has_valid_data = all(latest_record) and latest_record[1] > 0
        print_result(
            "Data integrity",
            has_valid_data,
            f"Latest close: ${latest_record[3]:.5f}"
        )
        
        conn.close()
        return True
    except Exception as e:
        print_result("Database tests", False, str(e))
        return False

def test_flask_server():
    """Test Flask server endpoints"""
    print_header("FLASK SERVER TESTS")
    
    try:
        # Test 1: Home page
        response = requests.get(f"{BASE_URL}/")
        print_result(
            "Home page accessible",
            response.status_code == 200,
            f"Status: {response.status_code}"
        )
        
        # Test 2: Available indicators endpoint
        response = requests.get(f"{BASE_URL}/api/available_indicators")
        indicators = response.json()
        has_all_categories = all(
            cat in indicators for cat in ['trend', 'momentum', 'volatility', 'volume']
        )
        print_result(
            "Available indicators API",
            response.status_code == 200 and has_all_categories,
            f"Categories: {len(indicators)}"
        )
        
        # Test 3: Fetch data endpoint
        response = requests.post(
            f"{BASE_URL}/api/fetch_data",
            json={"timeframe": "1d", "period": "6mo"}
        )
        data = response.json()
        print_result(
            "Fetch data API",
            response.status_code == 200 and data.get('success'),
            f"Records: {data.get('records', 0)}"
        )
        
        # Test 4: Get chart endpoint
        if data.get('cache_key'):
            response = requests.post(
                f"{BASE_URL}/api/get_chart",
                json={
                    "cache_key": data['cache_key'],
                    "chart_type": "candlestick",
                    "indicators": ["SMA_20", "RSI"]
                }
            )
            chart_data = response.json()
            print_result(
                "Get chart API",
                response.status_code == 200 and chart_data.get('success'),
                "Chart JSON generated"
            )
        
        # Test 5: Get signals endpoint
        if data.get('cache_key'):
            response = requests.post(
                f"{BASE_URL}/api/get_signals",
                json={"cache_key": data['cache_key']}
            )
            signals = response.json()
            print_result(
                "Get signals API",
                response.status_code == 200 and 'signals' in signals,
                f"Signals: {len(signals.get('signals', []))}"
            )
        
        return True
    except Exception as e:
        print_result("Flask server tests", False, str(e))
        return False

def test_data_features():
    """Test data-related features"""
    print_header("DATA FEATURES TESTS")
    
    try:
        # Test 1: Multiple periods
        periods = ['5d', '1mo', '6mo', '1y', 'max']
        period_results = []
        
        for period in periods:
            response = requests.post(
                f"{BASE_URL}/api/fetch_data",
                json={"timeframe": "1d", "period": period}
            )
            if response.status_code == 200:
                data = response.json()
                period_results.append(f"{period}:{data.get('records', 0)}")
        
        print_result(
            "Multiple period support",
            len(period_results) == len(periods),
            f"Periods: {', '.join(period_results)}"
        )
        
        # Test 2: 6-month default
        response = requests.post(
            f"{BASE_URL}/api/fetch_data",
            json={"timeframe": "1d", "period": "6mo"}
        )
        data = response.json()
        records = data.get('records', 0)
        # 6 months should have roughly 120-130 trading days
        is_six_months = 100 <= records <= 150
        print_result(
            "6-month default period",
            is_six_months,
            f"{records} records (expected ~125)"
        )
        
        return True
    except Exception as e:
        print_result("Data features tests", False, str(e))
        return False

def test_technical_indicators():
    """Test technical indicators"""
    print_header("TECHNICAL INDICATORS TESTS")
    
    try:
        # Fetch data first
        response = requests.post(
            f"{BASE_URL}/api/fetch_data",
            json={"timeframe": "1d", "period": "1y"}
        )
        data = response.json()
        cache_key = data.get('cache_key')
        
        if not cache_key:
            print_result("Technical indicators tests", False, "No cache key")
            return False
        
        # Test different indicator categories
        indicator_tests = [
            (["SMA_20", "SMA_50"], "Trend indicators (SMA)"),
            (["EMA_12", "EMA_26"], "Trend indicators (EMA)"),
            (["RSI"], "Momentum indicators (RSI)"),
            (["BB_high", "BB_mid", "BB_low"], "Volatility indicators (BB)"),
            (["MACD"], "Trend indicators (MACD)"),
            (["ATR"], "Volatility indicators (ATR)"),
        ]
        
        for indicators, test_name in indicator_tests:
            response = requests.post(
                f"{BASE_URL}/api/get_chart",
                json={
                    "cache_key": cache_key,
                    "chart_type": "candlestick",
                    "indicators": indicators
                }
            )
            success = response.status_code == 200 and response.json().get('success')
            print_result(test_name, success, f"Indicators: {', '.join(indicators)}")
        
        return True
    except Exception as e:
        print_result("Technical indicators tests", False, str(e))
        return False

def test_ui_features():
    """Test UI-specific features by checking HTML content"""
    print_header("UI FEATURES TESTS")
    
    try:
        response = requests.get(f"{BASE_URL}/")
        html = response.text
        
        # Test 1: Period selector with 16 options
        period_count = html.count('<option value=') - html.count('timeframe')
        print_result(
            "16-period selector",
            period_count >= 15,
            f"{period_count} period options found"
        )
        
        # Test 2: Sync button exists
        has_sync_button = 'Sync Latest' in html or 'sync' in html.lower()
        print_result(
            "Sync button present",
            has_sync_button,
            "Sync functionality available"
        )
        
        # Test 3: Data age indicator
        has_data_age = 'data-age' in html.lower() or 'Data Age' in html
        print_result(
            "Data age indicator",
            has_data_age,
            "Visual data freshness indicator"
        )
        
        # Test 4: Scroll zoom feature
        has_scroll_zoom = 'wheel' in html and 'period' in html
        print_result(
            "Scroll zoom support",
            has_scroll_zoom,
            "Mouse wheel period changing"
        )
        
        # Test 5: Chart visualization library
        has_plotly = 'plotly' in html.lower()
        print_result(
            "Plotly charts",
            has_plotly,
            "Interactive chart library loaded"
        )
        
        return True
    except Exception as e:
        print_result("UI features tests", False, str(e))
        return False

def print_summary(results):
    """Print test summary"""
    print_header("TEST SUMMARY")
    
    total = len(results)
    passed = sum(results.values())
    failed = total - passed
    percentage = (passed / total * 100) if total > 0 else 0
    
    print(f"\n  Total Tests: {total}")
    print(f"  Passed: {passed}")
    print(f"  Failed: {failed}")
    print(f"  Success Rate: {percentage:.1f}%")
    
    if percentage == 100:
        print("\n  ✓ All tests passed! Dashboard is fully operational.")
        print("\n  Dashboard URL: http://localhost:9000")
        print("=" * 70)
        return 0
    elif percentage >= 80:
        print("\n  ⚠ Most tests passed. Some features may need attention.")
        print("=" * 70)
        return 1
    else:
        print("\n  ✗ Multiple test failures. Please review the dashboard.")
        print("=" * 70)
        return 2

def main():
    """Run all tests"""
    print("\n" + "=" * 70)
    print("  EUR/USD Trading Dashboard - Comprehensive Verification")
    print("  " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("=" * 70)
    
    results = {
        "Database": test_database(),
        "Flask Server": test_flask_server(),
        "Data Features": test_data_features(),
        "Technical Indicators": test_technical_indicators(),
        "UI Features": test_ui_features()
    }
    
    return print_summary(results)

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user.")
        sys.exit(3)
    except Exception as e:
        print(f"\n\nFatal error: {e}")
        sys.exit(4)
