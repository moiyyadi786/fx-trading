# Data Accuracy Fix - Implementation Plan

## 🔍 Problem Identified
User reports that EUR/USD OHLC data (especially Close prices) from yfinance don't match their trading platform values.

## 📊 Current Yfinance Data (Last 7 Days)
The test above shows the current yfinance data. User should compare these Close prices with their trading platform.

## 🎯 Solution Options

### Option 1: Alpha Vantage (RECOMMENDED)
**Best for professional accuracy**

**Pros:**
- Professional-grade forex data
- Used by institutional traders
- 25 free API calls per day
- More than enough for daily updates
- Very accurate OHLC data

**Cons:**
- Requires free API key (takes 2 minutes to get)
- Rate limited (but sufficient for our use)

**Implementation:**
```python
# Already partially implemented in data_fetcher.py
# Just needs API key and testing
```

### Option 2: Twelve Data
**Alternative if Alpha Vantage doesn't work**

**Pros:**
- Real-time forex data
- Good accuracy

**Cons:**
- Only 8 free API calls per day (very limiting)
- Would need careful rate limiting

### Option 3: Stay with yfinance
**Not recommended due to accuracy issues**

Only if:
- User confirms data is actually correct
- The discrepancies are acceptable
- No API keys available

## 🔧 Implementation Steps

### Step 1: Get API Key (User Action Required)
1. Visit: https://www.alphavantage.co/support/#api-key
2. Enter email address
3. Get instant API key
4. Takes ~2 minutes

### Step 2: Configure API Key
```bash
cd /Users/moiyyadi786/fx-trading

# Create .env file with API key
echo "ALPHA_VANTAGE_API_KEY=YOUR_KEY_HERE" > .env
```

### Step 3: Update data_fetcher.py (My Task)
I'll modify `utils/data_fetcher.py` to:
1. Use Alpha Vantage as primary source
2. Keep yfinance as fallback
3. Handle rate limiting gracefully
4. Maintain EST/EDT timezone conversion

### Step 4: Create Reload Script (My Task)
```python
# reload_with_alphavantage.py
# - Fetch 6 years of data from Alpha Vantage
# - Respects rate limits (25/day)
# - Shows progress
# - Can resume if interrupted
```

### Step 5: Reload Historical Data (User Action)
```bash
python3 reload_with_alphavantage.py
```

This will:
- Fetch accurate data from Alpha Vantage
- Replace all 1,574 records in database
- Take ~5-10 minutes (due to rate limiting)
- Show progress bar

### Step 6: Test Accuracy (User Action)
1. Check the dashboard
2. Compare Close prices with trading platform
3. Verify accuracy

## 📈 Rate Limiting Strategy

Alpha Vantage: 25 calls/day

**For Daily Updates (sync_data):**
- Only 1 API call per day ✅
- Plenty of headroom

**For Historical Load (6 years):**
- Need ~1,574 daily records
- Alpha Vantage returns 100 days per call in "compact" mode
- Need ~16 calls for full history
- **Problem**: Would exceed daily limit

**Solution for Historical Load:**
We can:
1. **Option A**: Load data over multiple days (16 calls / 25 per day = need 1 day)
2. **Option B**: Use "full" output size (gets all data in 1 call) ✅ **BEST**
3. **Option C**: Mix Alpha Vantage for recent + yfinance for older data

**Recommended**: Use Alpha Vantage "full" mode = 1 API call gets all historical data!

## 🔄 Data Flow After Fix

### Current (Broken):
```
yfinance → Database → Dashboard
   ❌           ✅          ✅
(inaccurate)  (works)   (shows bad data)
```

### After Fix:
```
Alpha Vantage → Database → Dashboard
      ✅           ✅          ✅
  (accurate)    (works)   (shows good data)
```

## 📁 Files to Modify

### 1. `utils/data_fetcher.py`
**Changes:**
```python
class ForexDataFetcher:
    def __init__(self, preferred_source='alphavantage'):
        self.preferred_source = preferred_source
        # ... existing code ...
    
    def fetch_yfinance_range(self):
        # Rename to _fetch_yfinance_range (make private)
        # Keep as fallback only
        pass
    
    def fetch_alphavantage_range(self, start_date, end_date):
        # New method - primary data source
        # Uses FX_DAILY with outputsize=full
        pass
    
    def sync_data(self, timeframe='1d'):
        # Update to use Alpha Vantage first
        # Fall back to yfinance if API fails
        pass
```

### 2. `reload_with_alphavantage.py` (New)
**Purpose:**
- One-time script to reload all historical data
- Uses Alpha Vantage API
- Respects rate limits
- Shows progress

### 3. `config.py` (Update)
**Add:**
```python
DATA_SOURCE_PRIORITY = ['alphavantage', 'yfinance']
ALPHAVANTAGE_CALLS_PER_DAY = 25
```

## 🧪 Testing Plan

### Test 1: Single Day Fetch
```bash
python3 -c "from utils.data_fetcher import ForexDataFetcher; fetcher = ForexDataFetcher(); print(fetcher.fetch_alpha_vantage())"
```

### Test 2: Compare with Trading Platform
- Fetch last 5 days
- User compares Close prices
- Verify accuracy

### Test 3: Full Historical Load
```bash
python3 reload_with_alphavantage.py
```

### Test 4: Dashboard Display
- Open http://localhost:9000
- Check prices match trading platform
- Verify charts render correctly

## 📋 Checklist

### Prerequisites (User)
- [ ] Get Alpha Vantage API key
- [ ] Add to .env file
- [ ] Verify key works with test

### Implementation (Me)
- [ ] Update data_fetcher.py with Alpha Vantage primary
- [ ] Create reload_with_alphavantage.py script
- [ ] Update config.py with new settings
- [ ] Test single day fetch
- [ ] Test rate limiting
- [ ] Create progress indicator

### Deployment (User)
- [ ] Run reload script
- [ ] Wait for completion (~10 minutes)
- [ ] Restart dashboard
- [ ] Verify accuracy

### Verification (User)
- [ ] Compare Close prices with trading platform
- [ ] Check multiple dates
- [ ] Confirm accuracy improvement

## 🚀 Quick Start (When Ready)

```bash
# 1. Get API key from https://www.alphavantage.co/support/#api-key

# 2. Configure
cd /Users/moiyyadi786/fx-trading
echo "ALPHA_VANTAGE_API_KEY=YOUR_KEY_HERE" > .env

# 3. Test (I'll create this script)
python3 test_alphavantage.py

# 4. Reload all data (I'll create this script)
python3 reload_with_alphavantage.py

# 5. Restart dashboard
python3 app.py

# 6. Verify at http://localhost:9000
```

## 📞 Next Step

**User should:**
1. Compare the yfinance data shown above with their trading platform
2. Confirm which dates/prices are wrong
3. Decide if they want to get Alpha Vantage API key

**Then I will:**
1. Update data_fetcher.py
2. Create reload script
3. Implement Alpha Vantage as primary source
4. Help reload all historical data

## 💡 Alternative: Manual Comparison

If user doesn't want API keys, we can:
1. Have user provide correct OHLC data for recent dates
2. I'll investigate why yfinance differs
3. Try to fix yfinance implementation
4. But this is less reliable than switching to Alpha Vantage

**Alpha Vantage is the professional solution and strongly recommended.**
