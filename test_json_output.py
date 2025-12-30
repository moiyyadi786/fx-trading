#!/usr/bin/env python3
"""
Test to check the JSON output of the chart
"""
import json
import pandas as pd
from datetime import datetime, timedelta
from utils.data_fetcher import DataFetcher
from utils.technical_indicators import TechnicalIndicators
import plotly.graph_objects as go
from plotly.subplots import make_subplots

def main():
    print("=== Testing JSON Chart Output ===\n")
    
    # Fetch real data
    fetcher = DataFetcher()
    df = fetcher.fetch_data('EURUSD=X', '1y')
    
    print(f"1. Data loaded: {len(df)} rows")
    print(f"   Date range: {df['Date'].min()} to {df['Date'].max()}")
    print(f"   Close range: {df['Close'].min():.5f} to {df['Close'].max():.5f}")
    print()
    
    # Create a simple candlestick chart
    fig = make_subplots(
        rows=1,
        cols=1,
        subplot_titles=['EUR/USD Price']
    )
    
    fig.add_trace(
        go.Candlestick(
            x=df['Date'],
            open=df['Open'],
            high=df['High'],
            low=df['Low'],
            close=df['Close'],
            name='EUR/USD',
            increasing_line_color='green',
            decreasing_line_color='red'
        ),
        row=1, col=1
    )
    
    fig.update_layout(
        title='EUR/USD Exchange Rate',
        xaxis_title='Date',
        yaxis_title='Price (USD)',
        height=600,
        template='plotly_dark'
    )
    
    # Convert to JSON
    json_str = fig.to_json()
    chart_data = json.loads(json_str)
    
    print("2. Chart JSON structure:")
    print(f"   Number of traces: {len(chart_data['data'])}")
    print()
    
    # Check first trace (candlestick)
    if chart_data['data']:
        trace = chart_data['data'][0]
        print("3. First trace (candlestick):")
        print(f"   Type: {trace.get('type')}")
        print(f"   Name: {trace.get('name')}")
        print(f"   X data points: {len(trace.get('x', []))}")
        print(f"   Open data points: {len(trace.get('open', []))}")
        print(f"   High data points: {len(trace.get('high', []))}")
        print(f"   Low data points: {len(trace.get('low', []))}")
        print(f"   Close data points: {len(trace.get('close', []))}")
        
        if trace.get('open') and len(trace['open']) > 0:
            print(f"\n4. Sample data (first 3 points):")
            for i in range(min(3, len(trace['x']))):
                print(f"   [{i}] Date: {trace['x'][i]}")
                print(f"       Open: {trace['open'][i]}, High: {trace['high'][i]}")
                print(f"       Low: {trace['low'][i]}, Close: {trace['close'][i]}")
        
        print(f"\n5. Increasing/Decreasing colors:")
        print(f"   increasing.line.color: {trace.get('increasing', {}).get('line', {}).get('color')}")
        print(f"   decreasing.line.color: {trace.get('decreasing', {}).get('line', {}).get('color')}")
        
        print(f"\n6. Visibility:")
        print(f"   visible: {trace.get('visible', 'not set (defaults to true)')}")
    
    print("\n7. Layout info:")
    print(f"   xaxis type: {chart_data.get('layout', {}).get('xaxis', {}).get('type')}")
    print(f"   yaxis type: {chart_data.get('layout', {}).get('yaxis', {}).get('type')}")
    
    # Save to file for inspection
    output_file = 'chart_output.json'
    with open(output_file, 'w') as f:
        json.dump(chart_data, f, indent=2)
    
    print(f"\n8. Full JSON saved to: {output_file}")
    print(f"   File size: {len(json_str)} bytes")

if __name__ == '__main__':
    main()
