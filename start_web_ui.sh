#!/bin/bash
# Quick start script for EUR/USD Trading Dashboard

echo "🚀 Starting EUR/USD Trading Dashboard..."
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3."
    exit 1
fi

# Check if required packages are installed
echo "📦 Checking dependencies..."
python3 -c "import flask, plotly, pandas, ta" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  Some dependencies are missing. Installing..."
    pip3 install -r requirements.txt
fi

echo "✅ All dependencies installed"
echo ""

# Start the Flask server
echo "🌐 Starting web server on http://localhost:9000"
echo ""
echo "📊 Features available:"
echo "  • Interactive candlestick charts"
echo "  • 30+ technical indicators (SMA, RSI, MACD, Bollinger Bands, etc.)"
echo "  • Real-time EUR/USD data"
echo "  • Trading signals analysis"
echo ""
echo "💡 Access the dashboard at: http://localhost:9000"
echo ""
echo "Press Ctrl+C to stop the server"
echo "═══════════════════════════════════════════════════════════════"
echo ""

# Run the Flask app
python3 app.py
