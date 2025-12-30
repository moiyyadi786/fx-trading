#!/usr/bin/env python3
"""
Quick test to check date format issue
"""
import pandas as pd
import plotly.graph_objects as go
from utils.data_fetcher import DataFetcher

# Fetch data
fetcher = DataFetcher()
df = fetcher.fetch_data('EURUSD=X', '1mo')

print(f"Data shape: {df.shape}")
print(f"\nFirst few dates:")
print(df[['Date', 'Open', 'Close']].head())
print(f"\nDate dtype: {df['Date'].dtype}")
print(f"\nDate sample: {df['Date'].iloc[0]}")
print(f"Date type: {type(df['Date'].iloc[0])}")

# Try creating a simple candlestick
fig = go.Figure(data=[go.Candlestick(
    x=df['Date'],
    open=df['Open'],
    high=df['High'],
    low=df['Low'],
    close=df['Close']
)])

fig.update_layout(title='Test Chart')

# Save as HTML to see if it renders
fig.write_html('test_chart.html')
print(f"\nChart saved to test_chart.html - open this file to see if candlesticks render")

# Check JSON structure
import json
chart_json = json.loads(fig.to_json())
print(f"\nJSON trace type: {chart_json['data'][0]['type']}")
print(f"JSON x-axis sample (first 3): {chart_json['data'][0]['x'][:3]}")
print(f"JSON open sample (first 3): {chart_json['data'][0]['open'][:3]}")
