# 🚀 EUR/USD Trading Dashboard - User Guide

## Quick Start in 3 Steps

### Step 1: Start the Dashboard
```bash
cd /Users/moiyyadi786/fx-trading
python3 app.py
```

### Step 2: Open in Browser
Navigate to: **http://localhost:9000**

### Step 3: Load Data
Click the **"Fetch Data"** button to load the chart

---

## 🎯 Main Features

### 1. **Fetch Data Button**
- Click to load EUR/USD data
- Automatically checks if data is up-to-date
- Shows visual indicator:
  - 🟢 Green = Current (0 days old)
  - 🟡 Yellow = 1 day old
  - 🔴 Red = >1 day old (needs sync)
- If data is stale, prompts you to sync automatically

### 2. **Sync Latest Button** 🔄
- Updates database with latest market data
- Fetches only new data since last update
- Shows success message when complete
- Auto-refreshes chart with new data

### 3. **Period Selection** (3 Ways)
#### a) Dropdown Menu
Select from 16 periods:
- Short-term: 5d, 7d, 14d
- Medium-term: 1mo, 2mo, 3mo, 4mo, 6mo (default)
- Long-term: 9mo, 1y, 18mo, 2y, 3y, 4y, 5y
- All data: max (6 years)

#### b) Quick Period Buttons
- 1 Week
- 1 Month
- 3 Months
- 6 Months
- 1 Year
- All Data

#### c) Mouse Wheel Scroll 🖱️
- Scroll **UP** = Shorter period (zoom in)
- Scroll **DOWN** = Longer period (zoom out)
- Smooth transitions with 500ms delay

### 4. **Technical Indicators**
Multi-select dropdown with 30+ indicators:

**Trend Indicators:**
- SMA (20, 50, 200 periods)
- EMA (12, 26 periods)
- MACD
- ADX

**Momentum Indicators:**
- RSI (Relative Strength Index)
- Stochastic Oscillator (K, D)
- Williams %R

**Volatility Indicators:**
- Bollinger Bands (Upper, Middle, Lower)
- ATR (Average True Range)

**Volume Indicators:**
- OBV (On-Balance Volume)
- VWAP (Volume Weighted Average Price)

### 5. **Chart Type Selection**
- **Candlestick** (default) - Shows OHLC with bright colors
  - 🟢 Bullish candles: Bright green (#00ff88)
  - 🔴 Bearish candles: Bright red (#ff4444)
- **Line Chart** - Simple close price line
- **Indicators Chart** - Technical indicators only

---

## 💡 Usage Tips

### Daily Trading Routine
1. Open dashboard: http://localhost:9000
2. Check data age indicator (top right)
3. If red or yellow, click "🔄 Sync Latest"
4. Click "Fetch Data" to load chart
5. Select 6-month period (default)
6. Add RSI and MACD indicators
7. Analyze trends and patterns
8. Review trading signals (if available)

### Technical Analysis Workflow
1. Start with **6-month** view (default)
2. Add **SMA (20, 50)** for trend
3. Add **RSI** for momentum
4. Add **Bollinger Bands** for volatility
5. Scroll mouse wheel to zoom in/out
6. Look for patterns:
   - Support/Resistance levels
   - Trend reversals
   - Overbought/Oversold conditions

### Period Analysis Strategies

#### Short-term Trading (Days to Weeks)
- Use: 5d, 7d, or 14d periods
- Indicators: RSI, Stochastic, ATR
- Good for: Day trading, swing trading

#### Medium-term Trading (Weeks to Months)
- Use: 1mo, 3mo, or 6mo periods
- Indicators: SMA(20,50), MACD, Bollinger Bands
- Good for: Position trading, trend following

#### Long-term Trading (Months to Years)
- Use: 1y, 2y, or max periods
- Indicators: SMA(50,200), EMA(12,26), ADX
- Good for: Investing, macro trend analysis

---

## 🎨 Chart Interaction

### Mouse Controls
- **Hover**: Shows OHLC data tooltip
- **Click & Drag**: Pan the chart
- **Double Click**: Reset zoom
- **Scroll Wheel**: Change period (up=shorter, down=longer)

### Plotly Controls (Top Right)
- 📷 **Camera**: Save chart as PNG
- 🔍 **Zoom**: Box zoom tool
- ↕️ **Pan**: Pan mode
- 🏠 **Reset**: Reset axes
- ⚙️ **Settings**: More options

---

## 📊 Understanding the Data

### Candlestick Components
- **Open**: First price of the period
- **High**: Highest price of the period
- **Low**: Lowest price of the period
- **Close**: Last price of the period

### Candlestick Colors
- **Green** (bullish): Close > Open (price went up)
- **Red** (bearish): Close < Open (price went down)
- **Body**: Area between Open and Close
- **Wicks/Shadows**: High and Low extremes

### Data Freshness
- **Current (🟢)**: Data from today
- **1 day old (🟡)**: Data from yesterday
- **Stale (🔴)**: Data >1 day old (sync recommended)

---

## 🔧 Troubleshooting

### Issue: Chart not loading
**Solution:**
1. Check data age indicator
2. Click "Fetch Data" button
3. Wait for loading to complete
4. If still not working, refresh browser (F5 or Cmd+R)

### Issue: Data is outdated
**Solution:**
1. Check data age indicator (should be red)
2. Click "🔄 Sync Latest" button
3. Wait for sync to complete
4. Click "Fetch Data" again

### Issue: Indicators not showing
**Solution:**
1. Make sure you selected indicators from dropdown
2. Ensure data has enough records:
   - RSI needs 14+ records
   - Bollinger Bands need 20+ records
   - ADX needs 25+ records
3. Try longer period (e.g., 6mo instead of 5d)

### Issue: Scroll zoom not working
**Solution:**
1. Make sure cursor is over the chart area
2. Scroll up for shorter periods
3. Scroll down for longer periods
4. Wait 500ms between scrolls (debounce)

---

## 📱 Mobile Usage

The dashboard is mobile-responsive:
- Touch to pan chart
- Pinch to zoom
- Tap dropdowns to select options
- All features available on mobile

---

## ⚡ Keyboard Shortcuts

While we don't have custom keyboard shortcuts yet, Plotly provides:
- **Click + Drag**: Pan
- **Double Click**: Reset zoom
- **Shift + Drag**: Box zoom

---

## 🔄 Data Management

### Check Data Status
```bash
python3 check_data_status.py
```
Shows:
- Latest data date
- Total records
- Data age
- Recommendations

### Update Data Manually
```bash
python3 update_data.py
```
Fetches new data since last update

### Update Data via UI
Click "🔄 Sync Latest" button in dashboard

---

## 📈 Example Use Cases

### Use Case 1: Morning Market Check
1. Open dashboard
2. Sync latest data
3. Load 1-day chart
4. Check overnight changes
5. Review RSI for momentum

### Use Case 2: Weekly Analysis
1. Open dashboard
2. Select 1-month period
3. Add SMA(20,50) and RSI
4. Identify trend direction
5. Look for support/resistance

### Use Case 3: Long-term Investment
1. Open dashboard
2. Select max period (6 years)
3. Add SMA(50,200) and MACD
4. Analyze major trends
5. Identify macro patterns

---

## 🎯 Best Practices

1. **Update data daily** - Keep data fresh for accurate analysis
2. **Start with 6 months** - Good balance of detail and context
3. **Use multiple indicators** - Combine trend, momentum, and volatility
4. **Zoom appropriately** - Use scroll wheel for quick period changes
5. **Save charts** - Use Plotly's camera icon to save analysis
6. **Check data age** - Always verify data freshness before analysis

---

## 📞 Quick Reference

| Action | Method |
|--------|--------|
| Load data | Click "Fetch Data" |
| Update data | Click "🔄 Sync Latest" |
| Change period | Dropdown, buttons, or scroll wheel |
| Add indicators | Select from multi-select dropdown |
| Zoom in | Scroll wheel UP or select shorter period |
| Zoom out | Scroll wheel DOWN or select longer period |
| Reset chart | Double-click on chart |
| Save chart | Click camera icon (top right) |

---

## 🌟 Pro Tips

1. **Use scroll wheel for quick analysis** - Much faster than dropdowns
2. **Combine indicators** - RSI + MACD + BB for comprehensive view
3. **Watch for divergences** - Price vs. indicator disagreements
4. **Check volume** - OBV confirms price trends
5. **Use quick buttons** - Fastest way to jump between common periods
6. **Keep data synced** - Better analysis with current data

---

**Happy Trading!** 📈

For more information, see:
- PROJECT_STATUS.md - Current system status
- DATA_SYNC_GUIDE.md - Data synchronization details
- IMPLEMENTATION_COMPLETE.md - Full technical documentation
