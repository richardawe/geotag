#!/usr/bin/env python3
"""
Quick test script for GeoTag demo
Tests discovery server and simulates POS agents
"""

import subprocess
import time
import sys
import os
import requests
import threading

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agent.pos_agent import POSAgent

def start_server():
    """Start discovery server in background"""
    print("🚀 Starting discovery server...")
    process = subprocess.Popen(
        ['python3', 'server/discovery_server.py'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    )
    time.sleep(3)  # Give server time to start
    return process

def test_server():
    """Test if server is responding"""
    try:
        response = requests.get('http://localhost:8080/api/stats', timeout=2)
        return response.status_code == 200
    except:
        return False

def simulate_agents(count=3):
    """Simulate POS agents"""
    print(f"📱 Starting {count} simulated POS agents...")
    
    agents = []
    for i in range(count):
        agent = POSAgent()
        # Override device ID for simulation
        agent.device_id = f"demo_device_{i+1}"
        agents.append(agent)
        
        # Start agent in background thread
        thread = threading.Thread(target=lambda: agent.register() or time.sleep(0) or None)
        thread.daemon = True
        thread.start()
        
        time.sleep(0.5)
    
    return agents

def check_devices():
    """Check registered devices"""
    try:
        response = requests.get('http://localhost:8080/api/devices')
        data = response.json()
        return data.get('count', 0), data.get('devices', [])
    except:
        return 0, []

def main():
    print("🧪 GeoTag Demo Test")
    print("=" * 50)
    print()
    
    # Start server
    server_process = start_server()
    
    if not test_server():
        print("❌ Server failed to start")
        server_process.terminate()
        sys.exit(1)
    
    print("✅ Discovery server running at http://localhost:8080")
    print()
    
    # Simulate agents
    agents = simulate_agents(3)
    time.sleep(2)
    
    # Check registered devices
    count, devices = check_devices()
    
    print(f"✅ {count} devices registered:")
    for device in devices:
        print(f"   - {device.get('hostname', 'Unknown')} ({device.get('device_id', 'N/A')})")
    
    print()
    print("🌐 Open browser: http://localhost:8080")
    print()
    print("Press Ctrl+C to stop...")
    
    try:
        # Keep agents alive
        while True:
            time.sleep(1)
            # Send location updates
            for agent in agents:
                coords = agent.gps.read_coordinates()
                agent.send_location_update(coords)
            time.sleep(30)
    except KeyboardInterrupt:
        print()
        print("Stopping...")
    
    # Cleanup
    print("Stopping server...")
    server_process.terminate()
    print("✅ Test complete")

if __name__ == '__main__':
    main()

