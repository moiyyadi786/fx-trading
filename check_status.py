#!/usr/bin/env python3
"""
Quick Status Check - EUR/USD Trading Dashboard
Run this to verify everything is working
"""

import os
import sys

def check_status():
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 10 + "EUR/USD Trading Dashboard Status" + " " * 15 + "║")
    print("╚" + "═" * 58 + "╝")
    print()
    
    # Check if files exist
    checks = {
        "Flask App": "app.py",
        "Web UI": "templates/index.html",
        "Data Fetcher": "utils/data_fetcher.py",
        "Indicators": "utils/technical_indicators.py",
        "Requirements": "requirements.txt"
    }
    
    print("📁 File Check:")
    all_good = True
    for name, path in checks.items():
        exists = os.path.exists(path)
        status = "✅" if exists else "❌"
        print(f"   {status} {name:20s} {path}")
        if not exists:
            all_good = False
    print()
    
    # Check if server is running
    print("🌐 Server Status:")
    result = os.system("lsof -i :9000 > /dev/null 2>&1")
    if result == 0:
        print("   ✅ Server is RUNNING on port 9000")
        print("   🌍 Access at: http://localhost:9000")
    else:
        print("   ❌ Server is NOT running")
        print("   💡 Start with: python3 app.py")
    print()
    
    # Check Python packages
    print("📦 Package Check:")
    packages = ["flask", "plotly", "pandas", "ta", "yfinance"]
    for pkg in packages:
        try:
            __import__(pkg)
            print(f"   ✅ {pkg}")
        except ImportError:
            print(f"   ❌ {pkg} (not installed)")
            all_good = False
    print()
    
    # Test data fetching
    print("📊 Data Fetch Test:")
    try:
        sys.path.append(os.path.dirname(__file__))
        from utils.data_fetcher import ForexDataFetcher
        
        fetcher = ForexDataFetcher()
        df = fetcher.fetch_yfinance('1d', '7d')
        
        if df is not None and len(df) > 0:
            print(f"   ✅ Fetched {len(df)} records")
            print(f"   ✅ Price range: {df['Close'].min():.5f} - {df['Close'].max():.5f}")
            print(f"   ✅ Latest price: {df['Close'].iloc[-1]:.5f}")
        else:
            print("   ❌ Failed to fetch data")
            all_good = False
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        all_good = False
    print()
    
    # Summary
    print("╔" + "═" * 58 + "╗")
    if all_good and result == 0:
        print("║" + " " * 15 + "✅ Everything is Working!" + " " * 17 + "║")
        print("║" + " " * 58 + "║")
        print("║" + "   Open: http://localhost:9000" + " " * 27 + "║")
    elif result != 0:
        print("║" + " " * 12 + "⚠️  Server Not Running" + " " * 21 + "║")
        print("║" + " " * 58 + "║")
        print("║" + "   Start with: python3 app.py" + " " * 25 + "║")
    else:
        print("║" + " " * 13 + "⚠️  Some Issues Found" + " " * 21 + "║")
        print("║" + " " * 58 + "║")
        print("║" + "   Check the messages above" + " " * 28 + "║")
    print("╚" + "═" * 58 + "╝")

if __name__ == "__main__":
    check_status()
