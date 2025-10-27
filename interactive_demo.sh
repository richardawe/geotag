#!/bin/bash
# Interactive GeoTag Deployment Demo
# Shows step-by-step deployment to POS machines

clear
echo "═══════════════════════════════════════════════════════════════"
echo "         GEOTAG - INTERACTIVE DEPLOYMENT DEMO"
echo "═══════════════════════════════════════════════════════════════"
echo ""
echo "This will help you demo transferring the script to POS machines"
echo ""

# Check if server is running
if ! curl -s http://localhost:8080/api/stats > /dev/null 2>&1; then
    echo "⚠️  Server not running. Let me start it for you..."
    cd server
    python3 discovery_server.py &
    SERVER_PID=$!
    echo "   Server started (PID: $SERVER_PID)"
    sleep 3
    cd ..
fi

echo "✅ Discovery server is running at http://localhost:8080"
echo ""
echo "Open your browser to: http://localhost:8080"
echo ""
read -p "Press Enter when browser is open and you can see the console..."

echo ""
echo "─────────────────────────────────────────────────────────────────"
echo "📋 STEP 1: Terminal should show 'No devices connected yet'"
echo "   Say: 'Starting with an empty network'"
echo ""
read -p "Press Enter when ready to deploy first POS agent..."

echo ""
echo "─────────────────────────────────────────────────────────────────"
echo "📋 STEP 2: In a NEW terminal, run:"
echo ""
echo "   export DISCOVERY_SERVER_URL=http://localhost:8080"
echo "   cd agent"
echo "   python3 pos_agent.py"
echo ""
echo "Or I can start it for you..."
read -p "Start automated agent now? (y/n): " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    export DISCOVERY_SERVER_URL=http://localhost:8080
    cd agent
    python3 pos_agent.py &
    AGENT1_PID=$!
    cd ..
    echo "✅ First agent started (PID: $AGENT1_PID)"
    sleep 5
fi

echo ""
echo "─────────────────────────────────────────────────────────────────"
echo "📋 In your browser console, you should now see:"
echo "   • First POS machine appears"
echo "   • GPS coordinates displayed"
echo "   • Status: ONLINE (green badge)"
echo ""
read -p "Press Enter when you see the first device..."

echo ""
echo "─────────────────────────────────────────────────────────────────"
echo "📋 STEP 3: Ready to deploy second POS agent?"
echo ""
echo "In ANOTHER new terminal, run the same commands:"
echo ""
echo "   export DISCOVERY_SERVER_URL=http://localhost:8080"
echo "   cd agent"
echo "   python3 pos_agent.py"
echo ""
read -p "Start automated second agent? (y/n): " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    export DISCOVERY_SERVER_URL=http://localhost:8080
    cd agent
    python3 pos_agent.py &
    AGENT2_PID=$!
    cd ..
    echo "✅ Second agent started (PID: $AGENT2_PID)"
    sleep 5
fi

echo ""
echo "─────────────────────────────────────────────────────────────────"
echo "📋 In your browser console, you should now see:"
echo "   • Two POS machines"
echo "   • Different GPS coordinates for each"
echo "   • Both showing ONLINE"
echo ""
read -p "Press Enter when you see both devices..."

echo ""
echo "─────────────────────────────────────────────────────────────────"
echo "📋 STEP 4: Deploy third POS agent"
echo ""
read -p "Start automated third agent? (y/n): " -n 1 -r
echo ""
if [[ $REPLY =~ ^[Yy]$ ]]; then
    export DISCOVERY_SERVER_URL=http://localhost:8080
    cd agent
    python3 pos_agent.py &
    AGENT3_PID=$!
    cd ..
    echo "✅ Third agent started (PID: $AGENT3_PID)"
    sleep 5
fi

echo ""
echo "─────────────────────────────────────────────────────────────────"
echo "📋 In your browser console, you should now see:"
echo "   • Three POS machines"
echo "   • All with unique GPS coordinates"
echo "   • All ONLINE status"
echo "   • Statistics: Total=3, Online=3"
echo ""
read -p "Press Enter when you see all three devices..."

echo ""
echo "═══════════════════════════════════════════════════════════════"
echo "✅ DEPLOYMENT DEMO COMPLETE!"
echo ""
echo "You successfully demonstrated:"
echo "   ✓ Deploying agent script to POS machines"
echo "   ✓ Watching devices appear automatically"
echo "   ✓ GPS coordinates showing for each device"
echo "   ✓ Real-time tracking and updates"
echo ""
echo "To stop the demo:"
echo "   Press Ctrl+C in the running terminals"
echo ""
echo "Or just close the browser and this script"
echo "═══════════════════════════════════════════════════════════════"

# Wait for user
echo ""
read -p "Press Enter to exit..."

