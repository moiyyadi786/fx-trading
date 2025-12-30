#!/usr/bin/env python3
"""
Simple test to isolate the candlestick rendering issue
Creates a minimal chart to test if candlesticks render
"""

from utils.data_fetcher import ForexDataFetcher
from utils.technical_indicators import TechnicalIndicators
import plotly.graph_objects as go
from plotly.subplots import make_subplots

def test_simple_candlestick():
    """Test 1: Simple candlestick without subplots"""
    print("=" * 60)
    print("TEST 1: Simple Candlestick Chart (No Subplots)")
    print("=" * 60)
    
    fetcher = ForexDataFetcher()
    df = fetcher.fetch_yfinance(timeframe='1d', period='1mo')
    
    if df is None or len(df) == 0:
        print("❌ No data")
        return
    
    print(f"✅ Got {len(df)} records")
    print(f"   Price range: {df['Close'].min():.5f} - {df['Close'].max():.5f}")
    
    # Simple candlestick - NO subplots
    fig = go.Figure(data=[
        go.Candlestick(
            x=df['Date'],
            open=df['Open'],
            high=df['High'],
            low=df['Low'],
            close=df['Close'],
            name='EUR/USD'
        )
    ])
    
    fig.update_layout(
        title='Simple Candlestick Test',
        xaxis_title='Date',
        yaxis_title='Price',
        template='plotly_dark',
        height=600
    )
    
    fig.write_html('test_simple_candlestick.html')
    print("✅ Saved to test_simple_candlestick.html")
    print()

def test_candlestick_with_subplots():
    """Test 2: Candlestick with subplots (like our app)"""
    print("=" * 60)
    print("TEST 2: Candlestick with Subplots (Like App)")
    print("=" * 60)
    
    fetcher = ForexDataFetcher()
    df = fetcher.fetch_yfinance(timeframe='1d', period='1mo')
    
    if df is None or len(df) == 0:
        print("❌ No data")
        return
    
    # Add RSI
    ti = TechnicalIndicators(df)
    df = ti.add_common_indicators()
    
    print(f"✅ Got {len(df)} records with indicators")
    print(f"   Price range: {df['Close'].min():.5f} - {df['Close'].max():.5f}")
    print(f"   RSI range: {df['RSI'].min():.2f} - {df['RSI'].max():.2f}")
    
    # Create subplots
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        subplot_titles=['EUR/USD Price', 'RSI'],
        row_heights=[0.7, 0.3]
    )
    
    # Add candlestick to row 1
    print("\nAdding candlestick to row 1...")
    fig.add_trace(
        go.Candlestick(
            x=df['Date'],
            open=df['Open'],
            high=df['High'],
            low=df['Low'],
            close=df['Close'],
            name='EUR/USD'
        ),
        row=1, col=1
    )
    
    # Add RSI to row 2
    print("Adding RSI to row 2...")
    fig.add_trace(
        go.Scatter(
            x=df['Date'],
            y=df['RSI'],
            name='RSI',
            line=dict(color='purple', width=2)
        ),
        row=2, col=1
    )
    
    # Update axes
    fig.update_yaxes(title_text="Price", row=1, col=1)
    fig.update_yaxes(title_text="RSI", range=[0, 100], row=2, col=1)
    
    fig.update_layout(
        title='Candlestick with Subplots Test',
        template='plotly_dark',
        height=800,
        showlegend=True
    )
    
    fig.write_html('test_subplot_candlestick.html')
    print("✅ Saved to test_subplot_candlestick.html")
    
    # Check the figure
    print(f"\nFigure validation:")
    print(f"   Number of traces: {len(fig.data)}")
    print(f"   Trace 0: type={fig.data[0].type}, name={fig.data[0].name}")
    print(f"   Trace 1: type={fig.data[1].type}, name={fig.data[1].name}")
    
    if hasattr(fig.data[0], 'close') and fig.data[0].close is not None:
        print(f"   Candlestick has {len(fig.data[0].close)} data points ✅")
    else:
        print(f"   ❌ Candlestick has no close data!")
    
    print()

def test_json_serialization():
    """Test 3: Check if JSON serialization works"""
    print("=" * 60)
    print("TEST 3: JSON Serialization (Like Flask)")
    print("=" * 60)
    
    fetcher = ForexDataFetcher()
    df = fetcher.fetch_yfinance(timeframe='1d', period='1mo')
    
    if df is None or len(df) == 0:
        print("❌ No data")
        return
    
    fig = go.Figure(data=[
        go.Candlestick(
            x=df['Date'],
            open=df['Open'],
            high=df['High'],
            low=df['Low'],
            close=df['Close'],
            name='EUR/USD'
        )
    ])
    
    # Convert to JSON (like Flask does)
    import json
    fig_json = fig.to_json()
    parsed = json.loads(fig_json)
    
    print(f"✅ JSON serialization successful")
    print(f"   Number of traces in JSON: {len(parsed['data'])}")
    print(f"   Trace 0 type: {parsed['data'][0]['type']}")
    print(f"   Has 'open' data: {'open' in parsed['data'][0]}")
    print(f"   Has 'close' data: {'close' in parsed['data'][0]}")
    
    if 'close' in parsed['data'][0]:
        close_data = parsed['data'][0]['close']
        if isinstance(close_data, list) and len(close_data) > 0:
            print(f"   Close data points: {len(close_data)}")
            print(f"   Close[0]: {close_data[0]}")
            print(f"   ✅ Data is present in JSON")
        else:
            print(f"   ❌ Close data is empty or wrong format")
    
    print()

if __name__ == "__main__":
    test_simple_candlestick()
    test_candlestick_with_subplots()
    test_json_serialization()
    
    print("=" * 60)
    print("All tests complete!")
    print("Open the HTML files in your browser:")
    print("  - test_simple_candlestick.html")
    print("  - test_subplot_candlestick.html")
    print("=" * 60)
