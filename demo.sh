#!/bin/bash
# GeoTag Demo Script
# Automates the demo setup

echo "🎬 GeoTag Demo Setup"
echo "===================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found"
    exit 1
fi

# Install dependencies
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt > /dev/null 2>&1

# Start server in background
echo "🚀 Starting discovery server..."
cd server
python3 discovery_server.py &
SERVER_PID=$!
cd ..

# Wait for server to start
sleep 2

echo ""
echo "✅ Discovery server running at http://localhost:8080"
echo ""
echo "📱 To simulate POS agents, run in new terminals:"
echo ""
echo "   export DISCOVERY_SERVER_URL=http://localhost:8080"
echo "   cd agent && python3 pos_agent.py"
echo ""
echo "Or run multiple agents:"
echo "   for i in {1..3}; do"
echo "     (cd agent && DISCOVERY_SERVER_URL=http://localhost:8080 python3 pos_agent.py &)"
echo "   done"
echo ""
echo "🌐 Open browser: http://localhost:8080"
echo ""
echo "Press Enter to stop server and exit..."
read

# Cleanup
echo "Stopping server..."
kill $SERVER_PID 2>/dev/null
echo "✅ Demo complete"

