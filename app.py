#!/usr/bin/env python3
"""
EUR/USD Trading Visualization Web UI
Flask application to visualize forex data and technical indicators
"""

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
from datetime import datetime
import json

from utils.data_fetcher import ForexDataFetcher
from utils.technical_indicators import TechnicalIndicators

app = Flask(__name__)
CORS(app)

# Global data cache
data_cache = {}

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/api/fetch_data', methods=['POST'])
def fetch_data():
    """Fetch forex data (from database or yfinance)"""
    try:
        data = request.json
        timeframe = data.get('timeframe', '1d')
        period = data.get('period', '1y')
        force_refresh = data.get('force_refresh', False)
        
        print(f"Fetching data: timeframe={timeframe}, period={period}, force_refresh={force_refresh}")
        
        fetcher = ForexDataFetcher(use_database=True)
        df = fetcher.fetch_data(timeframe=timeframe, period=period, force_refresh=force_refresh)
        
        if df is None or df.empty:
            return jsonify({'error': 'Failed to fetch data'}), 400
        
        # Add technical indicators
        ti = TechnicalIndicators(df)
        df = ti.add_common_indicators()
        
        # Cache the data
        cache_key = f"{timeframe}_{period}"
        data_cache[cache_key] = df
        
        return jsonify({
            'success': True,
            'records': len(df),
            'date_range': {
                'start': df['Date'].min().strftime('%Y-%m-%d') if hasattr(df['Date'].min(), 'strftime') else str(df['Date'].min()),
                'end': df['Date'].max().strftime('%Y-%m-%d') if hasattr(df['Date'].max(), 'strftime') else str(df['Date'].max())
            },
            'latest_price': float(df['Close'].iloc[-1]),
            'cache_key': cache_key
        })
    except Exception as e:
        print(f"Error fetching data: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/get_chart', methods=['POST'])
def get_chart():
    """Generate interactive chart"""
    try:
        data = request.json
        cache_key = data.get('cache_key')
        chart_type = data.get('chart_type', 'candlestick')
        indicators = data.get('indicators', [])
        
        if cache_key not in data_cache:
            return jsonify({'error': 'Data not found. Please fetch data first.'}), 400
        
        df = data_cache[cache_key]
        
        # Debug: Print data info
        print(f"Creating chart with {len(df)} rows")
        print(f"Close price range: {df['Close'].min():.5f} - {df['Close'].max():.5f}")
        print(f"Date range: {df['Date'].min()} to {df['Date'].max()}")
        print(f"Columns: {df.columns.tolist()}")
        
        # Create chart based on type
        if chart_type == 'candlestick':
            fig = create_candlestick_chart(df, indicators)
        elif chart_type == 'line':
            fig = create_line_chart(df, indicators)
        elif chart_type == 'indicators':
            fig = create_indicators_chart(df, indicators)
        else:
            fig = create_candlestick_chart(df, indicators)
        
        return jsonify({
            'success': True,
            'chart': fig.to_json()
        })
    except Exception as e:
        print(f"Error creating chart: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/get_signals', methods=['POST'])
def get_signals():
    """Get latest trading signals"""
    try:
        data = request.json
        cache_key = data.get('cache_key')
        
        if cache_key not in data_cache:
            return jsonify({'error': 'Data not found. Please fetch data first.'}), 400
        
        df = data_cache[cache_key]
        ti = TechnicalIndicators(df)
        signals = ti.get_latest_signals()
        
        # Convert to JSON-serializable format
        signals_json = {}
        for key, value in signals.items():
            if isinstance(value, (int, float, bool, str)):
                signals_json[key] = value
            else:
                signals_json[key] = str(value)
        
        return jsonify({
            'success': True,
            'signals': signals_json
        })
    except Exception as e:
        print(f"Error getting signals: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/sync_data', methods=['POST'])
def sync_data():
    """Sync database with latest data from yfinance"""
    try:
        data = request.json
        timeframe = data.get('timeframe', '1d')
        
        print(f"🔄 Syncing data for timeframe: {timeframe}")
        
        fetcher = ForexDataFetcher(use_database=True)
        result = fetcher.sync_data(timeframe)
        
        if 'error' in result:
            return jsonify(result), 400
        
        return jsonify(result)
    except Exception as e:
        print(f"Error syncing data: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/data_age_status', methods=['GET'])
def data_age_status():
    """Get data age status with market-aware logic"""
    try:
        from config import calculate_data_age_status, is_market_open, get_expected_latest_date
        from utils.database import ForexDatabase
        
        db = ForexDatabase()
        info = db.get_data_range_info('1d')
        
        if info['count'] == 0:
            return jsonify({
                'error': 'No data in database',
                'status': 'no_data'
            }), 404
        
        latest_date = pd.to_datetime(info['max_date'])
        age_status = calculate_data_age_status(latest_date)
        expected_date = get_expected_latest_date()
        market_open = is_market_open()
        
        return jsonify({
            'latest_date': info['max_date'],
            'expected_date': expected_date.isoformat(),
            'market_open': market_open,
            'status': age_status['status'],
            'message': age_status['message'],
            'days_old': age_status['days_old'],
            'should_prompt_sync': age_status['should_prompt_sync'],
            'color': age_status['color'],
            'total_records': info['count']
        })
    except Exception as e:
        print(f"Error checking data age: {str(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/available_indicators')
def available_indicators():
    """Get list of available indicators"""
    indicators = {
        'trend': ['SMA_20', 'SMA_50', 'SMA_200', 'EMA_12', 'EMA_26', 'MACD', 'ADX'],
        'momentum': ['RSI', 'Stoch_K', 'Stoch_D', 'Williams_R'],
        'volatility': ['BB_high', 'BB_mid', 'BB_low', 'ATR'],
        'volume': ['OBV', 'VWAP']
    }
    return jsonify(indicators)

def create_candlestick_chart(df, indicators=[]):
    """Create candlestick chart with indicators"""
    # Debug logging
    print(f"Creating chart with indicators: {indicators}")
    print(f"DataFrame shape: {df.shape}")
    print(f"Available columns: {df.columns.tolist()}")
    
    # Determine number of subplots
    num_subplots = 1
    subplot_heights = [0.7]
    subplot_titles = ['EUR/USD Price']
    
    # Check if RSI data exists and is in indicators
    has_rsi = 'RSI' in indicators and 'RSI' in df.columns and not df['RSI'].isna().all()
    if has_rsi:
        num_subplots += 1
        subplot_heights.append(0.15)
        subplot_titles.append('RSI')
    
    # Check if MACD data exists and is in indicators
    has_macd = 'MACD' in indicators and all(col in df.columns for col in ['MACD', 'MACD_signal', 'MACD_diff'])
    if has_macd and not df['MACD'].isna().all():
        num_subplots += 1
        subplot_heights.append(0.15)
        subplot_titles.append('MACD')
    
    # Normalize heights
    total = sum(subplot_heights)
    subplot_heights = [h/total for h in subplot_heights]
    
    print(f"Creating {num_subplots} subplots: has_rsi={has_rsi}, has_macd={has_macd}")
    
    # Create subplots (no specs - let it auto-detect)
    fig = make_subplots(
        rows=num_subplots,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        subplot_titles=subplot_titles,
        row_heights=subplot_heights
    )
    
    # Candlestick - ALWAYS row 1
    print(f"Adding candlestick to row 1")
    print(f"Candlestick data - Open range: {df['Open'].min():.5f} - {df['Open'].max():.5f}")
    print(f"Candlestick data - High range: {df['High'].min():.5f} - {df['High'].max():.5f}")
    print(f"Candlestick data - Low range: {df['Low'].min():.5f} - {df['Low'].max():.5f}")
    print(f"Candlestick data - Close range: {df['Close'].min():.5f} - {df['Close'].max():.5f}")
    print(f"Candlestick data - Date range: {df['Date'].min()} to {df['Date'].max()}")
    print(f"Number of candlesticks: {len(df)}")
    
    # Convert dates to ISO format strings for better JSON serialization
    dates_iso = df['Date'].dt.strftime('%Y-%m-%d').tolist()
    
    fig.add_trace(
        go.Candlestick(
            x=dates_iso,
            open=df['Open'].tolist(),
            high=df['High'].tolist(),
            low=df['Low'].tolist(),
            close=df['Close'].tolist(),
            name='EUR/USD',
            increasing_line_color='#00ff88',
            increasing_fillcolor='#00ff88',
            decreasing_line_color='#ff4444',
            decreasing_fillcolor='#ff4444',
            line=dict(width=2.5),  # Increased from 1.5 to 2.5 for better visibility
            showlegend=True
        ),
        row=1, col=1
    )
    
    print(f"Candlestick trace added. Total traces so far: {len(fig.data)}")
    
    # Add trend indicators to main chart (use same dates_iso for consistency)
    if 'SMA_20' in indicators and 'SMA_20' in df.columns:
        fig.add_trace(
            go.Scatter(x=dates_iso, y=df['SMA_20'].tolist(), name='SMA 20',
                      line=dict(color='orange', width=1)),
            row=1, col=1
        )
    
    if 'SMA_50' in indicators and 'SMA_50' in df.columns:
        fig.add_trace(
            go.Scatter(x=dates_iso, y=df['SMA_50'].tolist(), name='SMA 50',
                      line=dict(color='blue', width=1)),
            row=1, col=1
        )
    
    if 'SMA_200' in indicators and 'SMA_200' in df.columns:
        fig.add_trace(
            go.Scatter(x=dates_iso, y=df['SMA_200'].tolist(), name='SMA 200',
                      line=dict(color='red', width=1)),
            row=1, col=1
        )
    
    if 'EMA_12' in indicators and 'EMA_12' in df.columns:
        fig.add_trace(
            go.Scatter(x=dates_iso, y=df['EMA_12'].tolist(), name='EMA 12',
                      line=dict(color='green', width=1, dash='dash')),
            row=1, col=1
        )
    
    if 'EMA_26' in indicators and 'EMA_26' in df.columns:
        fig.add_trace(
            go.Scatter(x=dates_iso, y=df['EMA_26'].tolist(), name='EMA 26',
                      line=dict(color='purple', width=1, dash='dash')),
            row=1, col=1
        )
    
    # Bollinger Bands
    if 'BB_high' in indicators and all(col in df.columns for col in ['BB_high', 'BB_mid', 'BB_low']):
        fig.add_trace(
            go.Scatter(x=dates_iso, y=df['BB_high'].tolist(), name='BB High',
                      line=dict(color='gray', width=1, dash='dot')),
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(x=dates_iso, y=df['BB_mid'].tolist(), name='BB Mid',
                      line=dict(color='gray', width=1)),
            row=1, col=1
        )
        fig.add_trace(
            go.Scatter(x=dates_iso, y=df['BB_low'].tolist(), name='BB Low',
                      line=dict(color='gray', width=1, dash='dot')),
            row=1, col=1
        )
    
    # RSI subplot - ALWAYS row 2 if it exists
    current_row = 2
    if has_rsi:
        print(f"Adding RSI to row {current_row}")
        print(f"RSI data range: {df['RSI'].min():.2f} - {df['RSI'].max():.2f}")
        
        fig.add_trace(
            go.Scatter(
                x=dates_iso, 
                y=df['RSI'].tolist(), 
                name='RSI',
                line=dict(color='purple', width=2),
                showlegend=True
            ),
            row=current_row, col=1
        )
        
        # Add overbought/oversold lines
        fig.add_hline(y=70, line_dash="dash", line_color="red", 
                     annotation_text="Overbought", row=current_row, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="green",
                     annotation_text="Oversold", row=current_row, col=1)
        
        # Set RSI y-axis range explicitly
        fig.update_yaxes(title_text="RSI", range=[0, 100], row=current_row, col=1)
        current_row += 1
    
    # MACD subplot - row 3 if RSI exists, row 2 if not
    if has_macd:
        print(f"Adding MACD to row {current_row}")
        print(f"MACD data range: {df['MACD'].min():.5f} - {df['MACD'].max():.5f}")
        
        fig.add_trace(
            go.Scatter(
                x=dates_iso, 
                y=df['MACD'].tolist(), 
                name='MACD',
                line=dict(color='blue', width=2),
                showlegend=True
            ),
            row=current_row, col=1
        )
        fig.add_trace(
            go.Scatter(
                x=dates_iso, 
                y=df['MACD_signal'].tolist(), 
                name='Signal',
                line=dict(color='orange', width=2),
                showlegend=True
            ),
            row=current_row, col=1
        )
        fig.add_trace(
            go.Bar(
                x=dates_iso, 
                y=df['MACD_diff'].tolist(), 
                name='Histogram',
                marker_color='gray',
                showlegend=True
            ),
            row=current_row, col=1
        )
        
        fig.update_yaxes(title_text="MACD", row=current_row, col=1)
    
    # Update layout with zoom and scroll features
    fig.update_layout(
        title='EUR/USD Trading Chart',
        xaxis_rangeslider_visible=False,
        height=800,
        template='plotly_dark',
        hovermode='x unified',
        showlegend=True,
        # Enable drag and zoom
        dragmode='zoom',
        # Add modebar buttons
        modebar=dict(
            orientation='v',
            bgcolor='rgba(0,0,0,0.5)',
            color='white',
            activecolor='#00f2fe'
        )
    )
    
    # Configure x-axis for date display (no rangeselector - we have custom buttons)
    fig.update_xaxes(
        rangeslider_visible=False,
        type='date'
    )
    
    # Set y-axis title and range for price chart (row 1)
    price_min = df['Low'].min()
    price_max = df['High'].max()
    price_padding = (price_max - price_min) * 0.1
    
    fig.update_yaxes(
        title_text="Price (USD)",
        range=[price_min - price_padding, price_max + price_padding],
        row=1, col=1
    )
    
    print(f"Price chart y-axis range set to: {price_min:.5f} - {price_max:.5f}")
    
    return fig

def create_line_chart(df, indicators=[]):
    """Create simple line chart"""
    fig = go.Figure()
    
    # Convert dates to ISO format strings
    dates_iso = df['Date'].dt.strftime('%Y-%m-%d').tolist()
    
    fig.add_trace(
        go.Scatter(x=dates_iso, y=df['Close'].tolist(), name='Close Price',
                  line=dict(color='cyan', width=2))
    )
    
    if 'SMA_20' in indicators and 'SMA_20' in df.columns:
        fig.add_trace(
            go.Scatter(x=dates_iso, y=df['SMA_20'].tolist(), name='SMA 20',
                      line=dict(color='orange', width=1))
        )
    
    if 'SMA_50' in indicators and 'SMA_50' in df.columns:
        fig.add_trace(
            go.Scatter(x=dates_iso, y=df['SMA_50'].tolist(), name='SMA 50',
                      line=dict(color='blue', width=1))
        )
    
    fig.update_layout(
        title='EUR/USD Line Chart',
        xaxis_title='Date',
        yaxis_title='Price',
        height=600,
        template='plotly_dark',
        hovermode='x unified'
    )
    
    return fig

def create_indicators_chart(df, indicators=[]):
    """Create chart focused on indicators"""
    fig = make_subplots(
        rows=3, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        subplot_titles=('RSI', 'MACD', 'Stochastic'),
        row_heights=[0.33, 0.33, 0.34]
    )
    
    # Convert dates to ISO format strings
    dates_iso = df['Date'].dt.strftime('%Y-%m-%d').tolist()
    
    # RSI
    if 'RSI' in df.columns:
        fig.add_trace(
            go.Scatter(x=dates_iso, y=df['RSI'].tolist(), name='RSI',
                      line=dict(color='purple', width=2)),
            row=1, col=1
        )
        fig.add_hline(y=70, line_dash="dash", line_color="red", row=1, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="green", row=1, col=1)
    
    # MACD
    if all(col in df.columns for col in ['MACD', 'MACD_signal', 'MACD_diff']):
        fig.add_trace(
            go.Scatter(x=dates_iso, y=df['MACD'].tolist(), name='MACD',
                      line=dict(color='blue', width=2)),
            row=2, col=1
        )
        fig.add_trace(
            go.Scatter(x=dates_iso, y=df['MACD_signal'].tolist(), name='Signal',
                      line=dict(color='orange', width=2)),
            row=2, col=1
        )
    
    # Stochastic
    if 'Stoch_K' in df.columns and 'Stoch_D' in df.columns:
        fig.add_trace(
            go.Scatter(x=dates_iso, y=df['Stoch_K'].tolist(), name='%K',
                      line=dict(color='cyan', width=2)),
            row=3, col=1
        )
        fig.add_trace(
            go.Scatter(x=dates_iso, y=df['Stoch_D'].tolist(), name='%D',
                      line=dict(color='yellow', width=2)),
            row=3, col=1
        )
        fig.add_hline(y=80, line_dash="dash", line_color="red", row=3, col=1)
        fig.add_hline(y=20, line_dash="dash", line_color="green", row=3, col=1)
    
    fig.update_layout(
        title='Technical Indicators Dashboard',
        height=900,
        template='plotly_dark',
        hovermode='x unified'
    )
    
    return fig

if __name__ == '__main__':
    print("=" * 60)
    print("EUR/USD Trading Visualization Web UI")
    print("=" * 60)
    print(f"\n🚀 Starting server on http://localhost:9000")
    print("\n📊 Features:")
    print("  - Interactive candlestick charts")
    print("  - 30+ Technical indicators")
    print("  - Real-time data from yfinance")
    print("  - Trading signals")
    print("\n" + "=" * 60)
    print("Press Ctrl+C to stop the server")
    print("=" * 60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=9000)
