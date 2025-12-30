#!/usr/bin/env python3
"""
Example: Adding Technical Indicators to EUR/USD Data
Demonstrates using the 'ta' library instead of pandas-ta
"""

from utils.data_fetcher import ForexDataFetcher
from utils.technical_indicators import TechnicalIndicators
import pandas as pd

def main():
    print("=" * 60)
    print("Technical Indicators Example - Using 'ta' library")
    print("=" * 60)
    
    # Fetch some data
    print("\nFetching EUR/USD data...")
    fetcher = ForexDataFetcher()
    df = fetcher.fetch_yfinance(timeframe='1d', period='1y')
    
    if df is None or df.empty:
        print("Failed to fetch data")
        return
    
    print(f"✓ Fetched {len(df)} records")
    print(f"  Date range: {df['Date'].min()} to {df['Date'].max()}")
    
    # Add technical indicators
    print("\nAdding technical indicators...")
    ti = TechnicalIndicators(df)
    df_with_indicators = ti.add_common_indicators()
    
    print(f"✓ Added indicators. DataFrame now has {len(df_with_indicators.columns)} columns")
    
    # Show some indicators
    print("\nAvailable indicators:")
    indicator_cols = [col for col in df_with_indicators.columns 
                     if col not in ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']]
    for i, col in enumerate(indicator_cols[:15], 1):  # Show first 15
        print(f"  {i}. {col}")
    
    if len(indicator_cols) > 15:
        print(f"  ... and {len(indicator_cols) - 15} more indicators")
    
    # Get latest signals
    print("\n" + "=" * 60)
    print("Latest Trading Signals")
    print("=" * 60)
    
    signals = ti.get_latest_signals()
    
    for key, value in signals.items():
        if isinstance(value, bool):
            status = "✓ YES" if value else "✗ NO"
            print(f"{key:25s}: {status}")
        elif isinstance(value, float):
            print(f"{key:25s}: {value:.5f}")
        else:
            print(f"{key:25s}: {value}")
    
    # Save the data with indicators
    print("\n" + "=" * 60)
    output_file = 'eurusd_1d_with_indicators.csv'
    fetcher.save_data(df_with_indicators, output_file)
    print(f"✓ Saved data with indicators to: data/{output_file}")
    print("=" * 60)
    
    # Show a few rows
    print("\nSample data (last 5 rows, selected columns):")
    cols_to_show = ['Date', 'Close', 'SMA_20', 'SMA_50', 'RSI', 'MACD', 'BB_high', 'BB_low']
    available_cols = [col for col in cols_to_show if col in df_with_indicators.columns]
    print(df_with_indicators[available_cols].tail(5).to_string(index=False))

if __name__ == "__main__":
    main()
