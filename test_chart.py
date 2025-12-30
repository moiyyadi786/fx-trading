#!/usr/bin/env python3
"""
Quick test to verify data and chart generation
"""

from utils.data_fetcher import ForexDataFetcher
from utils.technical_indicators import TechnicalIndicators
import plotly.graph_objects as go

def test_data_and_chart():
    print("=" * 60)
    print("Testing Data Fetching and Chart Generation")
    print("=" * 60)
    
    # Fetch data
    print("\n1. Fetching EUR/USD data...")
    fetcher = ForexDataFetcher()
    df = fetcher.fetch_yfinance(timeframe='1d', period='1mo')
    
    if df is None:
        print("❌ Failed to fetch data")
        return
    
    print(f"✅ Got {len(df)} records")
    print(f"\nData preview:")
    print(df[['Date', 'Open', 'High', 'Low', 'Close']].head())
    
    # Check price range
    print(f"\n2. Price Analysis:")
    print(f"   Close price range: {df['Close'].min():.5f} - {df['Close'].max():.5f}")
    print(f"   Latest price: {df['Close'].iloc[-1]:.5f}")
    
    # Add indicators
    print(f"\n3. Adding technical indicators...")
    ti = TechnicalIndicators(df)
    df = ti.add_common_indicators()
    print(f"✅ Added indicators. Now have {len(df.columns)} columns")
    
    # Create simple chart
    print(f"\n4. Creating test chart...")
    fig = go.Figure()
    
    # Add candlestick
    fig.add_trace(go.Candlestick(
        x=df['Date'],
        open=df['Open'],
        high=df['High'],
        low=df['Low'],
        close=df['Close'],
        name='EUR/USD'
    ))
    
    # Add SMA if available
    if 'SMA_20' in df.columns:
        fig.add_trace(go.Scatter(
            x=df['Date'],
            y=df['SMA_20'],
            name='SMA 20',
            line=dict(color='orange', width=2)
        ))
    
    fig.update_layout(
        title='EUR/USD Test Chart',
        xaxis_title='Date',
        yaxis_title='Price',
        template='plotly_dark',
        height=600
    )
    
    # Save chart
    output_file = 'test_chart.html'
    fig.write_html(output_file)
    print(f"✅ Chart saved to {output_file}")
    
    # Verify chart data
    print(f"\n5. Chart Verification:")
    print(f"   Chart has {len(fig.data)} traces")
    print(f"   First trace: {fig.data[0].type}")
    if hasattr(fig.data[0], 'close'):
        close_data = fig.data[0].close
        if len(close_data) > 0:
            print(f"   Close data range in chart: {min(close_data):.5f} - {max(close_data):.5f}")
            print(f"   ✅ Chart data looks correct!")
        else:
            print(f"   ❌ Chart has no data!")
    
    print("\n" + "=" * 60)
    print("Test Complete!")
    print("Open test_chart.html in your browser to verify")
    print("=" * 60)

if __name__ == "__main__":
    test_data_and_chart()
