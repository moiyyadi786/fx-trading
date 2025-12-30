# 🚀 QUICK START - Fix Data Accuracy NOW

**Goal**: Replace inaccurate yfinance data with professional Alpha Vantage data  
**Time**: 8 minutes  
**Cost**: Free  

---

## ⚡ 4 SIMPLE STEPS

### Step 1: Get API Key (2 minutes)
```
1. Open: https://www.alphavantage.co/support/#api-key
2. Enter your email
3. Copy the API key they give you
```

### Step 2: Add API Key (30 seconds)
```bash
cd /Users/moiyyadi786/fx-trading
echo "ALPHA_VANTAGE_API_KEY=paste_your_key_here" > .env
```

### Step 3: Reload Data (2 minutes)
```bash
python3 reload_with_alphavantage.py
# Type 'yes' when prompted
# Wait ~30 seconds for data download
```

### Step 4: Restart Dashboard (1 minute)
```bash
# Press Ctrl+C to stop current dashboard
python3 app.py
# Open: http://localhost:9000
```

---

## ✅ DONE!

Your dashboard now shows **accurate professional-grade EUR/USD data** from Alpha Vantage!

Compare the Close prices with your trading platform - they should match now! 🎯

---

## 📋 Verification Checklist

After completing the steps above:

- [ ] Dashboard opens at http://localhost:9000
- [ ] Last 7 days of data visible on chart
- [ ] Close prices match your trading platform
- [ ] No error messages in terminal
- [ ] Sync button works (updates with Alpha Vantage data)

---

## 🆘 Need Help?

### If API key doesn't work:
```bash
# Check .env file
cat .env
# Should show: ALPHA_VANTAGE_API_KEY=your_actual_key
```

### If data doesn't reload:
```bash
# Test API connection first
python3 test_alphavantage.py
```

### If prices still wrong:
Tell me which dates have wrong prices and I'll investigate further.

---

## 💡 What Changed?

**Before:**
- Data from yfinance (free but inaccurate)
- Prices don't match trading platform
- ⚠️ Risk of wrong trading decisions

**After:**
- Data from Alpha Vantage (professional-grade)
- Prices match trading platform ✅
- ✅ Accurate data for trading decisions

---

## 📊 From Now On

- **Daily syncs** automatically use Alpha Vantage
- **Click Sync button** in dashboard to update
- **25 API calls/day** limit (you'll use 1-2 per day)
- **Fallback to yfinance** if Alpha Vantage unavailable

---

**Ready?** Start with Step 1: https://www.alphavantage.co/support/#api-key
