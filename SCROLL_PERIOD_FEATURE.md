# Scroll-to-Change-Period Feature

## Changes Made

### 1. Moved Quick Period Buttons
**Location:** Now positioned **right above the chart** (instead of below controls)

This makes it more intuitive since the buttons directly affect what's shown in the chart below them.

### 2. Custom Scroll Behavior
Replaced standard Plotly scroll zoom with **custom period-changing scroll**.

#### How It Works:
```
Scroll UP (toward screen)     →  Increase period (more data)
   7d → 1mo → 3mo → 6mo → 1y → 2y → 5y → max

Scroll DOWN (away from screen) →  Decrease period (less data)
   max → 5y → 2y → 1y → 6mo → 3mo → 1mo → 7d
```

#### Features:
- **Debounced**: 800ms delay prevents rapid scrolling
- **Visual feedback**: Shows "Changing to X..." status message
- **Automatic fetch**: Triggers new data fetch for selected period
- **Button sync**: Updates quick period button highlighting
- **Smooth**: Only changes one period level per scroll

### 3. Period Order Array
```javascript
const periodOrder = ['7d', '1mo', '3mo', '6mo', '1y', '2y', '5y', 'max'];
```

Scrolling moves through this array sequentially.

---

## Complete Feature Set

### Three Ways to Change Period:

#### 1. Quick Period Buttons (Right Above Chart)
```
[1 Week] [1 Month] [3 Months] [6 Months] [1 Year] [2 Years] [All Data]
```
- Click any button
- Instantly fetches new data
- Button highlights to show active period

#### 2. Scroll Wheel (On Chart)
- Hover over chart
- Scroll UP = more data (longer period)
- Scroll DOWN = less data (shorter period)
- Automatic data fetch after each scroll

#### 3. Period Dropdown (Top Controls)
- Select from dropdown menu
- Click "Fetch Data" button
- Full control over timeframe + period

---

## Technical Implementation

### Frontend (templates/index.html)

#### Disabled Plotly Scroll Zoom:
```javascript
const config = {
  scrollZoom: false,  // Disabled
  // ...
};
```

#### Added Custom Scroll Handler:
```javascript
function setupPeriodScrolling() {
  const chartDiv = document.getElementById('chart');
  
  chartDiv.addEventListener('wheel', async (e) => {
    e.preventDefault();  // Prevent default scroll
    
    // Determine direction
    if (e.deltaY > 0) {
      // Scroll down = reduce period
    } else {
      // Scroll up = increase period
    }
    
    // Fetch new data
    await fetchData();
  }, { passive: false });
}
```

#### Debouncing Logic:
```javascript
let scrollTimeout = null;

if (scrollTimeout) return;  // Ignore if recently scrolled

scrollTimeout = setTimeout(() => {
  scrollTimeout = null;
}, 800);  // 800ms cooldown
```

---

## User Experience

### Visual Flow:
```
User scrolls UP on chart
    ↓
Current: 6 months → New: 1 year
    ↓
Status: "Changing to 1 Year..."
    ↓
Fetch 252 days of data
    ↓
Chart updates with more data
    ↓
"1 Year" button highlighted
    ↓
Ready for next scroll
```

### Debouncing Prevents:
- ❌ Rapid multiple fetches
- ❌ Server overload
- ❌ Confusing UI updates
- ❌ Wasted API calls

### Benefits:
- ✅ Intuitive: Scroll up = see more
- ✅ Fast: One scroll changes period
- ✅ Smooth: 800ms debounce
- ✅ Visual: Status messages + button highlights
- ✅ Flexible: 3 ways to change period

---

## Period Levels

| Scroll Direction | Period Change | Data Amount |
|-----------------|---------------|-------------|
| ⬆️ Up (8 times) | 7d → max | 7 → ~5000+ days |
| ⬇️ Down (8 times) | max → 7d | ~5000+ → 7 days |

**Steps:**
1. 7 Days (1 Week)
2. 1 Month (~22 days)
3. 3 Months (~66 days)
4. 6 Months (~131 days) ← Default
5. 1 Year (~252 days)
6. 2 Years (~504 days)
7. 5 Years (~1260 days)
8. Max (all available data)

---

## Testing

### Test Scroll Behavior:
1. Open http://localhost:9000
2. Wait for chart to load (default: 6 months)
3. Hover over chart
4. Scroll UP → Should change to 1 year (more data)
5. Scroll UP again → Should change to 2 years
6. Scroll DOWN → Should go back to 1 year
7. Check "Records" stat updates each time

### Test Quick Buttons:
1. Click "1 Month" button
2. Chart should reload with ~22 days
3. Button should highlight in blue gradient
4. Try scrolling UP/DOWN to change period

### Test Dropdown:
1. Select "5 Years" from dropdown
2. Click "Fetch Data"
3. Chart should show 5 years of data
4. "5 Years" button should highlight

---

## Files Modified

1. **templates/index.html**
   - Moved `<div class="quick-periods">` above `<div id="chart">`
   - Changed `scrollZoom: false` in Plotly config
   - Added `setupPeriodScrolling()` function
   - Added `getPeriodLabel()` helper
   - Added `periodOrder` array
   - Added scroll event listener with debouncing

2. **No backend changes needed** - all frontend!

---

## Notes

### Why This Approach?
- Standard scroll zoom only zooms the VIEW, not the DATA
- Users wanted to actually change the data period by scrolling
- More intuitive: scroll up = see more history

### Limitations:
- Can't scroll while data is loading (debounced)
- Limited to predefined periods (8 levels)
- Fetches new data each scroll (uses API quota)

### Alternative:
If you want BOTH scroll zoom AND period changing, you could:
- Use Shift+Scroll for zoom (on existing data)
- Use Scroll for period change (fetch new data)

Let me know if you want this dual-mode feature!

---

## Ready to Test! 🚀

Refresh your browser at http://localhost:9000 and try:
1. Scroll UP on chart → Period increases
2. Scroll DOWN on chart → Period decreases  
3. Click quick period buttons → Direct access
4. Watch the status messages and button highlights

The scroll behavior is smooth, debounced, and intuitive!
