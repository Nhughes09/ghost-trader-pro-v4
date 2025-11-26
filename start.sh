#!/bin/bash
# Ghost Trader Pro V3 - Quick Start Script
# Run this from your terminal to start the trading bot

cd "$(dirname "$0")"

echo "🤖 Starting Ghost Trader Pro V4 (Dual-AI)..."
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python 3 is not installed"
    echo "   Please install Python 3 first"
    exit 1
fi

# Check if dependencies are installed
if ! python3 -c "import torch" &> /dev/null; then
    echo "📦 Installing dependencies..."
    pip3 install -r requirements.txt
    echo ""
fi

# Run the web server (headless mode)
echo "🚀 Launching Web UI..."
python3 web_server.py
