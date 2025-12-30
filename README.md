# EUR/USD Trading Prediction System

A Python-based forex trading analysis and prediction system for EUR/USD currency pair with support for multiple timeframes and AI-ready data preparation.

## Features

- 📊 Fetch EUR/USD forex data from multiple sources (yfinance, Alpha Vantage)
- 📈 Interactive candlestick charts with technical indicators
- ⏰ Multiple timeframe support: 1h, 4h, 1d, 1w, 1m
- 🤖 AI-ready data structure for machine learning predictions
- 📉 Technical indicators: SMA, EMA, RSI, MACD, Bollinger Bands

## Installation

1. Create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. (Optional) Set up API keys in `.env` file for additional data sources:
```
ALPHA_VANTAGE_API_KEY=your_key_here
```

## Usage

### Quick Start

Run the main application:
```bash
python main.py
```

Select your desired timeframe:
- 1 Hour (last 7 days)
- 4 Hours (last 60 days)
- 1 Day (last 1 year)
- 1 Week (last 5 years)
- 1 Month (max available)
- All timeframes

### Fetch Data Manually

```python
from utils.data_fetcher import ForexDataFetcher

fetcher = ForexDataFetcher()
df = fetcher.fetch_yfinance(timeframe='1d', period='1y')
fetcher.save_data(df, 'eurusd_data.csv')
```

### Create Charts

```python
from utils.chart_visualizer import ForexChartVisualizer

visualizer = ForexChartVisualizer(df)
fig = visualizer.plot_candlestick_interactive("EUR/USD Chart")
visualizer.save_chart(fig, 'chart.html')
```

## Project Structure

```
fx-trading/
├── main.py              # Main application
├── requirements.txt     # Python dependencies
├── .env                 # API keys (not in git)
├── data/               # CSV data files
├── models/             # Saved AI models
└── utils/
    ├── data_fetcher.py     # Data fetching utilities
    └── chart_visualizer.py # Chart creation
```

## Technical Indicators

The system automatically calculates:
- **SMA 20 & 50**: Simple Moving Averages
- **EMA 20**: Exponential Moving Average
- **RSI**: Relative Strength Index (14-period)
- **MACD**: Moving Average Convergence Divergence
- **Bollinger Bands**: Upper, Middle, Lower bands

## Future AI Predictions

This project is designed to support machine learning predictions. The data structure includes:
- Historical OHLC (Open, High, Low, Close) data
- Technical indicators
- Multiple timeframe analysis
- Clean, normalized data ready for training

Coming soon:
- LSTM neural network predictions
- Random Forest classifier
- Sentiment analysis integration
- Real-time prediction API

## Data Sources

- **yfinance** (Free, no API key required)
- **Alpha Vantage** (Optional, API key needed)
- **Twelve Data** (Optional, API key needed)

## License

MIT License
