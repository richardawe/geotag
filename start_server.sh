#!/bin/bash
# Quick start script for GeoTag Discovery Server

echo "🚀 Starting GeoTag Discovery Server..."
echo ""

# Navigate to server directory
cd server || exit 1

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.7+"
    exit 1
fi

# Check if dependencies are installed
if ! python3 -c "import flask" 2>/dev/null; then
    echo "⚠️  Flask not found. Installing dependencies..."
    pip3 install -r ../requirements.txt
fi

# Start server
echo "Starting server on http://localhost:8080"
echo "Press Ctrl+C to stop"
echo ""

python3 discovery_server.py

