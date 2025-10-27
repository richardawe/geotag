"""
GeoTag Discovery Server - Central registry for POS devices
Provides REST API and web console
"""

import os
from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
from datetime import datetime, timedelta
import threading
import logging

app = Flask(__name__, 
            template_folder='templates',
            static_folder='static')
CORS(app)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# In-memory device store
device_store = {}
device_lock = threading.Lock()

# Configuration
OFFLINE_TIMEOUT = 120  # seconds - mark offline if no update in 2 minutes


class DeviceStore:
    """Thread-safe device registry"""
    
    def __init__(self):
        self.devices = {}
        self.lock = threading.Lock()
    
    def register(self, device_data: dict):
        """Register a new device or update existing registration"""
        with self.lock:
            device_id = device_data['device_id']
            
            if device_id not in self.devices:
                logger.info(f"New device registered: {device_data['hostname']} ({device_id})")
            
            self.devices[device_id] = {
                **device_data,
                'last_seen': datetime.now(),
                'first_seen': self.devices.get(device_id, {}).get('first_seen', datetime.now())
            }
    
    def update_location(self, device_id: str, location_data: dict):
        """Update device location"""
        with self.lock:
            if device_id in self.devices:
                self.devices[device_id].update({
                    'latitude': location_data.get('latitude'),
                    'longitude': location_data.get('longitude'),
                    'accuracy_meters': location_data.get('accuracy_meters'),
                    'gps_source': location_data.get('source'),
                    'last_location_update': datetime.now(),
                    'last_seen': datetime.now()
                })
            else:
                logger.warning(f"Location update from unregistered device: {device_id}")
    
    def get_all_devices(self) -> list:
        """Get all devices with status"""
        with self.lock:
            now = datetime.now()
            devices = []
            
            for device_id, device in self.devices.items():
                # Check if device is online
                last_seen = device.get('last_seen', datetime.min)
                time_since_update = (now - last_seen).total_seconds()
                
                device['status'] = 'online' if time_since_update < OFFLINE_TIMEOUT else 'offline'
                device['seconds_since_update'] = time_since_update
                devices.append(device)
            
            return devices
    
    def get_device(self, device_id: str) -> dict:
        """Get specific device"""
        with self.lock:
            return self.devices.get(device_id)


# Initialize device store
device_store = DeviceStore()


@app.route('/')
def index():
    """Serve web console"""
    return render_template('index.html')

@app.route('/nigeria')
def nigeria_map():
    """Serve Nigeria regional map"""
    return render_template('nigeria_map_v2.html')


@app.route('/api/register', methods=['POST'])
def register_device():
    """Register a POS device"""
    try:
        data = request.json
        device_store.register(data)
        return jsonify({'status': 'success', 'message': 'Device registered'}), 200
    except Exception as e:
        logger.error(f"Registration error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/update', methods=['PUT'])
def update_location():
    """Update device location"""
    try:
        data = request.json
        device_id = data.get('device_id')
        
        if device_id:
            device_store.update_location(device_id, data)
            return jsonify({'status': 'success', 'message': 'Location updated'}), 200
        else:
            return jsonify({'status': 'error', 'message': 'Missing device_id'}), 400
            
    except Exception as e:
        logger.error(f"Update error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/devices', methods=['GET'])
def get_devices():
    """Get all devices"""
    try:
        devices = device_store.get_all_devices()
        
        # Format for response
        response = {
            'count': len(devices),
            'devices': devices,
            'timestamp': datetime.now().isoformat()
        }
        
        return jsonify(response), 200
    except Exception as e:
        logger.error(f"Get devices error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/devices/<device_id>', methods=['GET'])
def get_device(device_id):
    """Get specific device"""
    try:
        device = device_store.get_device(device_id)
        
        if device:
            now = datetime.now()
            last_seen = device.get('last_seen', datetime.min)
            time_since_update = (now - last_seen).total_seconds()
            device['status'] = 'online' if time_since_update < OFFLINE_TIMEOUT else 'offline'
            
            return jsonify(device), 200
        else:
            return jsonify({'status': 'error', 'message': 'Device not found'}), 404
            
    except Exception as e:
        logger.error(f"Get device error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get server statistics"""
    devices = device_store.get_all_devices()
    
    stats = {
        'total_devices': len(devices),
        'online_devices': sum(1 for d in devices if d['status'] == 'online'),
        'offline_devices': sum(1 for d in devices if d['status'] == 'offline'),
        'last_update': datetime.now().isoformat()
    }
    
    return jsonify(stats), 200


def run_server(host='0.0.0.0', port=8080):
    """Run the discovery server"""
    logger.info(f"Starting GeoTag Discovery Server on {host}:{port}")
    logger.info(f"Web console: http://localhost:{port}")
    logger.info(f"API endpoint: http://localhost:{port}/api")
    
    app.run(host=host, port=port, debug=True, threaded=True)


if __name__ == '__main__':
    import sys
    
    # Get configuration from environment or defaults
    host = os.getenv('SERVER_HOST', '0.0.0.0')
    port = int(os.getenv('SERVER_PORT', '8080'))
    
    if len(sys.argv) > 1 and sys.argv[1] == '--help':
        print("GeoTag Discovery Server")
        print("Usage: python discovery_server.py [options]")
        print("Environment variables:")
        print("  SERVER_HOST  - Server host (default: 0.0.0.0)")
        print("  SERVER_PORT  - Server port (default: 8080)")
        sys.exit(0)
    
    run_server(host, port)

