#!/bin/bash
# Server management script for EUR/USD Trading Dashboard

case "$1" in
    start)
        echo "🚀 Starting EUR/USD Trading Dashboard..."
        python3 app.py
        ;;
    
    stop)
        echo "🛑 Stopping server..."
        pkill -f "python3 app.py"
        echo "✅ Server stopped"
        ;;
    
    restart)
        echo "🔄 Restarting server..."
        pkill -f "python3 app.py"
        sleep 2
        python3 app.py &
        echo "✅ Server restarted"
        ;;
    
    status)
        if pgrep -f "python3 app.py" > /dev/null; then
            echo "✅ Server is RUNNING"
            echo ""
            lsof -i :9000 | grep LISTEN
            echo ""
            echo "Access at: http://localhost:9000"
        else
            echo "❌ Server is NOT running"
        fi
        ;;
    
    logs)
        echo "📋 Recent server logs:"
        echo "(Ctrl+C to exit)"
        tail -f /tmp/fx-trading.log 2>/dev/null || echo "No logs found"
        ;;
    
    open)
        echo "🌐 Opening dashboard in browser..."
        open http://localhost:9000 2>/dev/null || \
        xdg-open http://localhost:9000 2>/dev/null || \
        echo "Please open: http://localhost:9000"
        ;;
    
    *)
        echo "EUR/USD Trading Dashboard - Server Manager"
        echo ""
        echo "Usage: ./server.sh [command]"
        echo ""
        echo "Commands:"
        echo "  start    - Start the web server"
        echo "  stop     - Stop the web server"
        echo "  restart  - Restart the web server"
        echo "  status   - Check server status"
        echo "  open     - Open dashboard in browser"
        echo ""
        echo "Examples:"
        echo "  ./server.sh start"
        echo "  ./server.sh status"
        echo "  ./server.sh open"
        ;;
esac
