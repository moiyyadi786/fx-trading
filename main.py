#!/usr/bin/env python3
"""
EUR/USD Trading Prediction System
Main application to fetch data, visualize charts, and prepare for AI predictions
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

from utils.data_fetcher import ForexDataFetcher
from utils.chart_visualizer import ForexChartVisualizer

def main():
    print("=" * 60)
    print("EUR/USD Trading Prediction System")
    print("=" * 60)
    
    fetcher = ForexDataFetcher()
    
    # Menu for timeframe selection
    print("\nSelect timeframe:")
    print("1. 1 Hour (last 7 days)")
    print("2. 4 Hours (last 60 days)")
    print("3. 1 Day (last 1 year)")
    print("4. 1 Week (last 5 years)")
    print("5. 1 Month (last 10 years)")
    print("6. All timeframes")
    
    choice = input("\nEnter your choice (1-6): ").strip()
    
    timeframes = []
    
    if choice == '1':
        timeframes = [('1h', '7d', 'eurusd_1h.csv', '1 Hour')]
    elif choice == '2':
        timeframes = [('1h', '60d', 'eurusd_4h.csv', '4 Hours')]  # yfinance doesn't have 4h, using 1h
    elif choice == '3':
        timeframes = [('1d', '1y', 'eurusd_1d.csv', '1 Day')]
    elif choice == '4':
        timeframes = [('1wk', '5y', 'eurusd_1wk.csv', '1 Week')]
    elif choice == '5':
        timeframes = [('1mo', 'max', 'eurusd_1mo.csv', '1 Month')]
    elif choice == '6':
        timeframes = [
            ('1h', '7d', 'eurusd_1h.csv', '1 Hour'),
            ('1d', '1y', 'eurusd_1d.csv', '1 Day'),
            ('1wk', '5y', 'eurusd_1wk.csv', '1 Week'),
            ('1mo', 'max', 'eurusd_1mo.csv', '1 Month')
        ]
    else:
        print("Invalid choice. Using 1 Day as default.")
        timeframes = [('1d', '1y', 'eurusd_1d.csv', '1 Day')]
    
    for interval, period, filename, label in timeframes:
        print(f"\n{'-' * 60}")
        print(f"Processing {label} timeframe...")
        print(f"{'-' * 60}")
        
        # Fetch data
        print(f"Fetching EUR/USD data (interval={interval}, period={period})...")
        df = fetcher.fetch_yfinance(timeframe=interval, period=period)
        
        if df is not None and not df.empty:
            # Save data
            fetcher.save_data(df, filename)
            
            # Display statistics
            print(f"\nData Statistics for {label}:")
            print(f"  - Records: {len(df)}")
            print(f"  - Date Range: {df['Date'].min()} to {df['Date'].max()}")
            print(f"  - Latest Close: {df['Close'].iloc[-1]:.5f}")
            print(f"  - Highest: {df['High'].max():.5f}")
            print(f"  - Lowest: {df['Low'].min():.5f}")
            
            # Create and save chart
            print(f"\nGenerating chart for {label}...")
            visualizer = ForexChartVisualizer(df)
            fig = visualizer.plot_candlestick_interactive(f"EUR/USD - {label} Chart")
            chart_filename = filename.replace('.csv', '.html')
            visualizer.save_chart(fig, chart_filename)
            print(f"✓ Chart saved to {chart_filename}")
        else:
            print(f"✗ Failed to fetch data for {label} timeframe")
    
    print("\n" + "=" * 60)
    print("Data fetching and visualization complete!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Open the generated HTML files in your browser to view charts")
    print("2. CSV data files are saved in the 'data' directory")
    print("3. You can now build AI prediction models using this data")
    print("\nFiles created:")
    for _, _, filename, _ in timeframes:
        print(f"  - data/{filename}")
        print(f"  - {filename.replace('.csv', '.html')}")

if __name__ == "__main__":
    main()
