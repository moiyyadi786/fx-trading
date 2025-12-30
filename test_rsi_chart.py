#!/usr/bin/env python3
"""
Test chart generation with RSI to verify correct subplot placement
"""

from utils.data_fetcher import ForexDataFetcher
from utils.technical_indicators import TechnicalIndicators
import plotly.graph_objects as go
from plotly.subplots import make_subplots

def test_rsi_chart():
    print("=" * 60)
    print("Testing RSI Chart Generation")
    print("=" * 60)
    
    # Fetch data
    print("\n1. Fetching EUR/USD data...")
    fetcher = ForexDataFetcher()
    df = fetcher.fetch_yfinance(timeframe='1d', period='1y')
    
    if df is None or len(df) == 0:
        print("❌ Failed to fetch data")
        return
    
    print(f"✅ Got {len(df)} records")
    print(f"   Price range: {df['Close'].min():.5f} - {df['Close'].max():.5f}")
    
    # Add indicators
    print(f"\n2. Adding indicators...")
    ti = TechnicalIndicators(df)
    df = ti.add_common_indicators()
    
    if 'RSI' in df.columns:
        print(f"✅ RSI calculated")
        print(f"   RSI range: {df['RSI'].min():.2f} - {df['RSI'].max():.2f}")
        print(f"   Latest RSI: {df['RSI'].iloc[-1]:.2f}")
    else:
        print("❌ RSI not found in data")
        return
    
    # Create chart with RSI
    print(f"\n3. Creating chart with RSI...")
    
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        subplot_titles=['EUR/USD Price', 'RSI'],
        row_heights=[0.7, 0.3]
    )
    
    # Row 1: Candlestick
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
    
    # Row 2: RSI
    fig.add_trace(
        go.Scatter(
            x=df['Date'],
            y=df['RSI'],
            name='RSI',
            line=dict(color='purple', width=2)
        ),
        row=2, col=1
    )
    
    # Add RSI levels
    fig.add_hline(y=70, line_dash="dash", line_color="red", 
                 annotation_text="Overbought", row=2, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="green",
                 annotation_text="Oversold", row=2, col=1)
    
    # Set y-axis ranges
    price_min = df['Low'].min()
    price_max = df['High'].max()
    price_padding = (price_max - price_min) * 0.1
    
    fig.update_yaxes(title_text="Price", range=[price_min - price_padding, price_max + price_padding], row=1, col=1)
    fig.update_yaxes(title_text="RSI", range=[0, 100], row=2, col=1)
    
    fig.update_layout(
        title='EUR/USD with RSI - Test Chart',
        height=800,
        template='plotly_dark',
        hovermode='x unified'
    )
    
    # Save chart
    output_file = 'test_rsi_chart.html'
    fig.write_html(output_file)
    print(f"✅ Chart saved to {output_file}")
    
    # Verify data
    print(f"\n4. Verification:")
    print(f"   Chart has {len(fig.data)} traces")
    print(f"   Trace 1 (row 1): {fig.data[0].type} - {fig.data[0].name}")
    print(f"   Trace 2 (row 2): {fig.data[1].type} - {fig.data[1].name}")
    
    if hasattr(fig.data[0], 'close') and len(fig.data[0].close) > 0:
        close_data = fig.data[0].close
        print(f"   Price data in row 1: {min(close_data):.5f} - {max(close_data):.5f} ✅")
    
    if hasattr(fig.data[1], 'y') and len(fig.data[1].y) > 0:
        rsi_data = fig.data[1].y
        print(f"   RSI data in row 2: {min(rsi_data):.2f} - {max(rsi_data):.2f} ✅")
        print(f"   Latest RSI in chart: {rsi_data[-1]:.2f} ✅")
    
    print("\n" + "=" * 60)
    print("✅ Test Complete!")
    print(f"Open {output_file} to verify the chart")
    print("=" * 60)

if __name__ == "__main__":
    test_rsi_chart()
