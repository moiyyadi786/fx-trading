# Technical Analysis Libraries Comparison

## Problem with pandas-ta
`pandas-ta` has compatibility issues with:
- pandas >= 2.0 (you have 2.3.3)
- numpy >= 2.0 (you have 2.0.2)
- It's still in beta (0.3.14b0) and not actively maintained

## Solution: Using 'ta' library instead

### ✅ Installed: `ta` library (v0.11.0+)

## Key Differences & Migration Guide

### pandas-ta syntax (OLD - DON'T USE):
```python
import pandas_ta as ta

# Add indicator
df.ta.sma(length=20, append=True)
df.ta.rsi(length=14, append=True)
df.ta.macd(append=True)
```

### ta library syntax (NEW - USE THIS):
```python
from ta.trend import SMAIndicator
from ta.momentum import RSIIndicator
from ta.trend import MACD

# Add indicators
df['SMA_20'] = SMAIndicator(close=df['Close'], window=20).sma_indicator()
df['RSI'] = RSIIndicator(close=df['Close'], window=14).rsi()

macd = MACD(close=df['Close'])
df['MACD'] = macd.macd()
df['MACD_signal'] = macd.macd_signal()
```

## Available Indicators in 'ta' library

### 📈 Trend Indicators
- SMA (Simple Moving Average)
- EMA (Exponential Moving Average)
- WMA (Weighted Moving Average)
- MACD (Moving Average Convergence Divergence)
- ADX (Average Directional Index)
- Aroon Indicator
- CCI (Commodity Channel Index)
- DPO (Detrended Price Oscillator)
- EMA Fast, Slow
- Ichimoku Indicator
- KST (Know Sure Thing)
- Mass Index
- PSAR (Parabolic SAR)
- TRIX (Triple Exponential Average)
- Vortex Indicator

### 💪 Momentum Indicators
- RSI (Relative Strength Index)
- Stochastic Oscillator
- Stochastic RSI
- TSI (True Strength Index)
- Ultimate Oscillator
- Williams %R
- Awesome Oscillator
- KAMA (Kaufman Adaptive Moving Average)
- ROC (Rate of Change)
- PPO (Percentage Price Oscillator)

### 📊 Volatility Indicators
- Bollinger Bands
- ATR (Average True Range)
- Donchian Channel
- Keltner Channel
- Ulcer Index

### 📦 Volume Indicators
- On-Balance Volume (OBV)
- Chaikin Money Flow
- Force Index
- Ease of Movement
- Volume Price Trend
- Negative Volume Index
- Volume Weighted Average Price (VWAP)
- Money Flow Index

### 🎯 Other Indicators
- Daily Return
- Daily Log Return
- Cumulative Return

## Quick Start Guide

### 1. Use the TechnicalIndicators utility class:
```python
from utils.technical_indicators import TechnicalIndicators
import pandas as pd

# Load your data
df = pd.read_csv('data/eurusd_1d.csv')

# Initialize
ti = TechnicalIndicators(df)

# Add common indicators
df_with_indicators = ti.add_common_indicators()

# Get trading signals
signals = ti.get_latest_signals()
print(signals)
```

### 2. Add specific indicators manually:
```python
from ta.trend import SMAIndicator, MACD
from ta.momentum import RSIIndicator

# SMA
df['SMA_20'] = SMAIndicator(close=df['Close'], window=20).sma_indicator()

# RSI
df['RSI'] = RSIIndicator(close=df['Close'], window=14).rsi()

# MACD
macd = MACD(close=df['Close'])
df['MACD'] = macd.macd()
df['MACD_signal'] = macd.macd_signal()
```

### 3. Add ALL indicators at once (130+ indicators):
```python
from ta import add_all_ta_features

df = add_all_ta_features(
    df, 
    open="Open", 
    high="High", 
    low="Low", 
    close="Close", 
    volume="Volume",
    fillna=True
)
```

## Advantages of 'ta' library over pandas-ta:

✅ **Pure Python** - No compilation needed
✅ **Actively maintained** - Regular updates
✅ **Compatible** - Works with pandas 2.x and numpy 2.x
✅ **Well documented** - Clear API
✅ **Fast installation** - No system dependencies
✅ **Comprehensive** - 130+ indicators
✅ **Easy to use** - Simple, intuitive API

## Alternative Options

### Option 2: TA-Lib (Most comprehensive)
```bash
# Requires system-level installation
brew install ta-lib  # macOS
pip install TA-Lib
```
**Pros:** Industry standard, very fast (C library)
**Cons:** Complex installation, requires compilation

### Option 3: Manual calculations with pandas
```python
# SMA example
df['SMA_20'] = df['Close'].rolling(window=20).mean()

# RSI example
delta = df['Close'].diff()
gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
rs = gain / loss
df['RSI'] = 100 - (100 / (1 + rs))
```
**Pros:** Full control, no dependencies
**Cons:** More code, need to know formulas

## Recommendation

**Use the 'ta' library** - It's the perfect balance of:
- Easy installation ✅
- Comprehensive features ✅
- Good performance ✅
- Active maintenance ✅

The `utils/technical_indicators.py` file provides a convenient wrapper around it!

## Virtual Environment Recommendation

For better dependency management, consider using a virtual environment:

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

This isolates your project dependencies and prevents conflicts with system packages.
