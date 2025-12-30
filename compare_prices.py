#!/usr/bin/env python3
"""
Quick data comparison tool - compares yfinance data with your trading platform
No API key needed - just shows current data for manual verification
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

def show_current_data():
    """Show last 10 days of EUR/USD data from yfinance"""
    
    print("\n" + "="*90)
    print("📊 EUR/USD DATA COMPARISON TOOL")
    print("="*90)
    print("\nShowing last 10 trading days from yfinance")
    print("Compare these values with your trading platform to identify discrepancies")
    print()
    
    try:
        ticker = yf.Ticker("EURUSD=X")
        df = ticker.history(period='15d', interval='1d')
        
        if df.empty:
            print("❌ No data retrieved from yfinance")
            return
        
        df.reset_index(inplace=True)
        
        # Convert from UTC to EST/EDT
        df['Date'] = pd.to_datetime(df['Date']).dt.tz_convert('America/New_York').dt.tz_localize(None)
        
        # Show last 10 days
        print("╔" + "="*88 + "╗")
        print("║" + " "*30 + "YFINANCE DATA (Current Source)" + " "*27 + "║")
        print("╠" + "="*88 + "╣")
        
        for idx, row in df.tail(10).iterrows():
            date_str = row['Date'].strftime('%Y-%m-%d')
            day_str = row['Date'].strftime('%A')
            
            print("║                                                                                        ║")
            print(f"║  📅 {date_str} ({day_str:<9})                                                    ║")
            print(f"║     Open:   {row['Open']:.5f}                                                            ║")
            print(f"║     High:   {row['High']:.5f}                                                            ║")
            print(f"║     Low:    {row['Low']:.5f}                                                            ║")
            print(f"║     Close:  {row['Close']:.5f}  ← Compare this with your platform                   ║")
            print(f"║     Volume: {int(row['Volume']):<15}                                                      ║")
        
        print("║                                                                                        ║")
        print("╚" + "="*88 + "╝")
        
        print("\n" + "="*90)
        print("📝 INSTRUCTIONS")
        print("="*90)
        print("""
1. Open your trading platform (e.g., MetaTrader, TradingView, etc.)

2. For each date above, check the Close price on your platform

3. Note any differences. For example:
   • Date: 2025-12-27
   • Our data shows: 1.03450
   • Your platform shows: 1.03500
   • Difference: 0.00050 (5 pips)

4. Tell me which dates have incorrect Close prices and what the correct values are

5. If you see significant differences (>5 pips), we'll switch to Alpha Vantage API

Example message:
"On 2025-12-27, Close shows 1.03450 but should be 1.03500 (+5 pips)
 On 2025-12-28, Close shows 1.03890 but should be 1.03900 (+1 pip)"
""")
        
        print("="*90)
        print("💡 TIPS")
        print("="*90)
        print("""
• Forex Close prices can vary slightly between brokers (1-2 pips is normal)
• Differences > 5 pips indicate a data quality issue
• If Close prices are consistently wrong, we should switch data sources
• Alpha Vantage API provides institutional-grade forex data (free)
""")
        
        print("="*90)
        print("🔧 WHAT HAPPENS NEXT")
        print("="*90)
        print("""
IF you confirm prices are wrong:
  1. Get free Alpha Vantage API key (2 minutes)
  2. I update the code to use Alpha Vantage (30 minutes)
  3. Run reload script to get accurate data (10 minutes)
  4. Dashboard shows correct prices ✅

IF prices are actually correct:
  • No action needed
  • Data quality is acceptable
  • We investigate other potential issues
""")
        
        print("\n✅ Comparison tool complete!")
        print()
        
    except Exception as e:
        print(f"❌ Error fetching data: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    show_current_data()
