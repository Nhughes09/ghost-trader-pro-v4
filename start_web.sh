#!/bin/bash
# Start Ghost Trader Web UI

cd "$(dirname "$0")"

echo "🌐 Starting Ghost Trader Web UI..."
echo ""

# Install dependencies if needed
if ! python3 -c "import flask" &> /dev/null; then
    echo "📦 Installing web dependencies..."
    pip3 install flask flask-cors flask-socketio python-socketio
    echo ""
fi

# Start the web server
echo "🚀 Launching dashboard..."
echo "📊 Open your browser to: http://localhost:5000"
echo "🔒 Press Ctrl+C to stop"
echo ""

python3 web_server.py
