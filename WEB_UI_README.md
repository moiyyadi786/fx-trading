# EUR/USD Trading Dashboard - Web UI

## 🚀 Quick Start

### Start the Server
```bash
python3 app.py
```

The server will start on **http://localhost:9000**

### Or run in the background
```bash
python3 app.py &
```

## 📊 Features

### 1. **Interactive Charts**
- **Candlestick Chart**: Traditional OHLC visualization
- **Line Chart**: Simple close price tracking
- **Indicators Dashboard**: Focus on technical indicators

### 2. **30+ Technical Indicators**

#### Trend Indicators
- SMA (Simple Moving Average) - 20, 50, 200
- EMA (Exponential Moving Average) - 12, 26
- MACD (Moving Average Convergence Divergence)
- ADX (Average Directional Index)

#### Momentum Indicators
- RSI (Relative Strength Index)
- Stochastic Oscillator
- Williams %R

#### Volatility Indicators
- Bollinger Bands
- ATR (Average True Range)

#### Volume Indicators
- OBV (On-Balance Volume)
- VWAP (Volume Weighted Average Price)

### 3. **Real-time Trading Signals**
- Latest price and trends
- Overbought/Oversold conditions
- Trend direction indicators
- Support/Resistance levels

### 4. **Flexible Timeframes**
- **1 Hour**: Intraday trading
- **4 Hours**: Short-term trading
- **1 Day**: Daily analysis
- **1 Week**: Swing trading
- **1 Month**: Long-term trends

### 5. **Multiple Period Options**
- 7 days to Maximum available history
- Custom date ranges

## 🎯 How to Use

### Step 1: Select Parameters
1. Choose your **Timeframe** (1h, 1d, 1wk, etc.)
2. Select **Period** (1mo, 1y, 5y, etc.)
3. Pick **Chart Type** (Candlestick, Line, Indicators)

### Step 2: Fetch Data
Click **"Fetch Data"** button to:
- Download EUR/USD data from yfinance
- Calculate all technical indicators
- Display data statistics

### Step 3: Customize Indicators
Select the indicators you want to see:
- ✅ Check boxes to enable indicators
- ✅ Multiple indicators can be displayed simultaneously
- ✅ Click "Update Chart" to apply changes

### Step 4: Analyze
- **Hover** over chart for detailed values
- **Zoom** by dragging on the chart
- **Pan** by holding shift and dragging
- **Reset** by double-clicking

### Step 5: Review Signals
Scroll down to see:
- Latest price levels
- Technical indicator values
- Buy/Sell signals
- Trend conditions

## 📁 Project Structure

```
fx-trading/
├── app.py                          # Flask web server
├── templates/
│   └── index.html                  # Web UI
├── utils/
│   ├── data_fetcher.py            # Data fetching
│   ├── technical_indicators.py    # Indicators calculation
│   └── chart_visualizer.py        # Chart generation
├── data/                           # Saved data files
├── models/                         # AI models (future)
└── requirements.txt                # Dependencies
```

## 🛠️ Technical Stack

- **Backend**: Flask (Python web framework)
- **Frontend**: HTML5, CSS3, JavaScript
- **Charts**: Plotly.js (interactive charts)
- **Data Source**: yfinance (Yahoo Finance)
- **Indicators**: ta library (Technical Analysis)

## 🔧 API Endpoints

### POST `/api/fetch_data`
Fetch forex data from yfinance
```json
{
  "timeframe": "1d",
  "period": "1y"
}
```

### POST `/api/get_chart`
Generate chart with indicators
```json
{
  "cache_key": "1d_1y",
  "chart_type": "candlestick",
  "indicators": ["SMA_20", "RSI", "MACD"]
}
```

### POST `/api/get_signals`
Get latest trading signals
```json
{
  "cache_key": "1d_1y"
}
```

### GET `/api/available_indicators`
List all available indicators

## 🎨 UI Features

- **Dark Theme**: Easy on the eyes for long trading sessions
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Real-time Updates**: Automatic chart updates
- **Interactive**: Zoom, pan, hover for details
- **Status Indicators**: Loading states and error messages

## 📊 Chart Interactions

- **Zoom**: Click and drag on chart
- **Pan**: Shift + drag
- **Reset View**: Double-click
- **Hover**: See exact values
- **Toggle Series**: Click legend items
- **Download**: Camera icon (top-right)

## 🔍 Trading Signals Explained

### Trend Signals
- **Price above SMA20/50**: Bullish trend
- **MACD > Signal**: Upward momentum
- **ADX > 25**: Strong trend

### Momentum Signals
- **RSI < 30**: Oversold (potential buy)
- **RSI > 70**: Overbought (potential sell)
- **Stochastic < 20**: Oversold
- **Stochastic > 80**: Overbought

### Volatility Signals
- **Price near BB High**: Potential resistance
- **Price near BB Low**: Potential support
- **High ATR**: Increased volatility

## 💡 Tips for Best Results

1. **Start with Daily Data**: 1-day timeframe with 1-year period
2. **Use Multiple Indicators**: Combine trend + momentum for confirmation
3. **Watch for Divergences**: Price vs indicator disagreements
4. **Consider Volume**: Volume confirms price movements
5. **Set Alerts**: Note key support/resistance levels

## 🚨 Troubleshooting

### Server won't start
```bash
# Check if port 9000 is in use
lsof -i :9000

# Kill the process if needed
kill -9 <PID>

# Or use a different port
python3 app.py  # Edit app.py line: port=9000
```

### Data fetch fails
- Check internet connection
- Yahoo Finance might be temporarily down
- Try a different timeframe/period

### Chart not updating
- Ensure data is fetched first
- Check browser console for errors (F12)
- Refresh the page

## 🔐 Security Notes

- Running on `0.0.0.0` allows network access
- For production, use proper authentication
- Consider HTTPS for sensitive data
- Don't expose to public internet without security

## 📈 Future Enhancements

- [ ] Save/Load chart configurations
- [ ] Multiple currency pairs
- [ ] Custom indicator parameters
- [ ] Backtesting functionality
- [ ] AI prediction integration
- [ ] Real-time streaming data
- [ ] Mobile app version
- [ ] User accounts & portfolios

## 🤝 Contributing

Feel free to enhance the UI:
1. Add new chart types
2. Implement more indicators
3. Improve mobile responsiveness
4. Add new features

## 📝 License

MIT License - feel free to use and modify!

---

## 🎉 Enjoy Trading!

Happy analyzing! Remember: **Past performance is not indicative of future results.**

Trade responsibly! 📊📈💰
