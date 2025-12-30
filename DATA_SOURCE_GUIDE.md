# Data Source Accuracy Investigation

## Problem
The current yfinance data source is showing incorrect OHLC prices (especially Close prices) compared to your trading platform.

## Available Alternative Data Sources

### 1. **Alpha Vantage** (Recommended for accuracy)
- **Pros**: 
  - Professional-grade forex data
  - More accurate than yfinance
  - EST/EDT timezone support
- **Cons**: 
  - Requires free API key
  - Limited to 25 API calls per day (free tier)
- **Get API Key**: https://www.alphavantage.co/support/#api-key

### 2. **Twelve Data**
- **Pros**: 
  - Real-time forex data
  - Good accuracy
- **Cons**: 
  - Requires free API key
  - Limited to 8 API calls per day (free tier)
  - More restrictive than Alpha Vantage
- **Get API Key**: https://twelvedata.com/apikey

### 3. **yfinance** (Current - has issues)
- **Pros**: 
  - Free, no API key needed
  - Unlimited calls
- **Cons**: 
  - **Known accuracy issues** (user reported)
  - Sometimes returns stale data
  - Not designed for professional trading

## Setup Instructions

### Option A: Test with yfinance only (No API keys needed)

```bash
cd /Users/moiyyadi786/fx-trading
python3 test_data_sources.py
```

This will show you yfinance data for the last 7 days so you can compare with your trading platform.

### Option B: Test all three sources (Requires API keys)

1. **Get API keys**:
   - Alpha Vantage: https://www.alphavantage.co/support/#api-key
   - Twelve Data: https://twelvedata.com/apikey

2. **Create or update `.env` file**:
   ```bash
   cd /Users/moiyyadi786/fx-trading
   cat > .env << EOF
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_key_here
TWELVE_DATA_API_KEY=your_twelve_data_key_here
EOF
   ```

3. **Run comparison**:
   ```bash
   python3 test_data_sources.py
   ```

## What to Compare

Compare the **Close prices** from our data with your trading platform for these recent dates:
- Dec 27, 2024
- Dec 30, 2024
- Dec 31, 2024
- Jan 2, 2025
- Jan 3, 2025

### Example Comparison Table

| Date       | Our Data | Your Platform | Difference |
|------------|----------|---------------|------------|
| 2025-01-03 | 1.03450  | 1.03500       | 0.00050    |
| 2025-01-02 | 1.03890  | 1.03900       | 0.00010    |

**Important**: Even small differences (0.0005 = 5 pips) matter in forex trading!

## Next Steps

### Step 1: Run the test (even without API keys)
```bash
cd /Users/moiyyadi786/fx-trading
python3 test_data_sources.py
```

This will show you:
- Last 7 days of yfinance data
- OHLC values for each day
- You can manually compare these with your trading platform

### Step 2: Tell me which prices are wrong

For example:
```
"On Dec 30, 2024:
- Our system shows Close: 1.03450
- My platform shows Close: 1.03500
- Difference: 0.00050 (5 pips)"
```

### Step 3: I'll implement the better data source

Once we identify which source is most accurate:
1. I'll update `data_fetcher.py` to use that source
2. We'll reload all 6 years of historical data from the better source
3. Your charts will show accurate data

## Quick Test Right Now

Run this to see the most recent data:

```bash
cd /Users/moiyyadi786/fx-trading
python3 -c "
import yfinance as yf
import pandas as pd
from datetime import datetime

ticker = yf.Ticker('EURUSD=X')
df = ticker.history(period='7d', interval='1d')
df.reset_index(inplace=True)
df['Date'] = pd.to_datetime(df['Date']).dt.tz_convert('America/New_York').dt.tz_localize(None)

print('\\n📊 Last 7 days of EUR/USD data (yfinance):')
print('=' * 80)
for _, row in df.tail(7).iterrows():
    print(f\"Date:  {row['Date'].strftime('%Y-%m-%d %A')}\")
    print(f\"Open:  {row['Open']:.5f}\")
    print(f\"High:  {row['High']:.5f}\")
    print(f\"Low:   {row['Low']:.5f}\")
    print(f\"Close: {row['Close']:.5f}\")
    print('-' * 80)
"
```

**Compare these Close prices with your trading platform and let me know the differences!**

## File Structure

```
fx-trading/
├── test_data_sources.py       # Comparison tool (created)
├── DATA_SOURCE_GUIDE.md       # This file
├── utils/
│   └── data_fetcher.py         # Will be updated with better source
└── .env                        # API keys (you need to create this)
```

## My Recommendation

1. **Immediate**: Run the quick test above and compare Close prices
2. **Short-term**: Get a free Alpha Vantage API key (takes 2 minutes)
3. **Best solution**: Switch to Alpha Vantage for accurate professional forex data

Alpha Vantage is used by many professional traders and is much more reliable than yfinance for forex data.
