"""
GeoTag Universal POS Agent - Cross-platform background service
Reports GPS coordinates to discovery server
"""

import sys
import os
import time
import logging
import platform
import socket
import json
import signal
from datetime import datetime
from typing import Dict, Optional

try:
    import requests
except ImportError:
    print("ERROR: requests library not installed. Run: pip install requests")
    sys.exit(1)

# Import gps_reader (handle both relative and absolute imports)
try:
    from .gps_reader import GPSReader
except ImportError:
    # If relative import fails, try absolute import
    try:
        from gps_reader import GPSReader
    except ImportError:
        print("ERROR: Could not import gps_reader module")
        sys.exit(1)

# Configuration
DISCOVERY_SERVER_URL = os.getenv('DISCOVERY_SERVER_URL', 'http://localhost:8080')
REPORT_INTERVAL = int(os.getenv('REPORT_INTERVAL', '30'))  # seconds
DEVICE_ID = os.getenv('DEVICE_ID', None)

# Setup logging
log_dir = os.path.join(os.path.dirname(__file__), 'logs')
os.makedirs(log_dir, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(log_dir, 'pos_agent.log')),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class POSAgent:
    """Cross-platform POS agent that reports location"""
    
    def __init__(self):
        self.gps = GPSReader()
        self.device_id = DEVICE_ID or self._get_device_id()
        self.running = False
        self.server_url = DISCOVERY_SERVER_URL
        
        # Platform-specific configuration
        self.platform = self._detect_platform()
        logger.info(f"Running on platform: {self.platform}")
    
    def _detect_platform(self) -> Dict[str, str]:
        """Detect current platform and return configuration"""
        system = platform.system()
        
        if system == "Linux":
            return {
                'os': 'linux',
                'hostname': socket.gethostname(),
                'python_cmd': 'python3'
            }
        elif system == "Windows":
            return {
                'os': 'windows',
                'hostname': socket.gethostname(),
                'python_cmd': 'python'
            }
        elif system == "Darwin":
            return {
                'os': 'macos',
                'hostname': socket.gethostname(),
                'python_cmd': 'python3'
            }
        else:
            return {
                'os': 'unknown',
                'hostname': socket.gethostname(),
                'python_cmd': 'python3'
            }
    
    def _get_device_id(self) -> str:
        """Generate unique device ID"""
        try:
            # Try to get MAC address for unique ID
            import uuid
            mac = ':'.join(['{:02x}'.format((uuid.getnode() >> elements) & 0xff) 
                           for elements in range(5, -1, -1)])
            return mac
        except:
            # Fallback to hostname + random
            import random
            return f"{socket.gethostname()}_{random.randint(1000, 9999)}"
    
    def get_device_info(self) -> Dict[str, any]:
        """Get device information"""
        return {
            'device_id': self.device_id,
            'hostname': self.platform['hostname'],
            'ip_address': self._get_local_ip(),
            'os': self.platform['os'],
            'platform': platform.platform(),
            'timestamp': datetime.now().isoformat()
        }
    
    def _get_local_ip(self) -> str:
        """Get local IP address"""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "unknown"
    
    def register(self) -> bool:
        """Register with discovery server"""
        try:
            url = f"{self.server_url}/api/register"
            data = self.get_device_info()
            
            logger.info(f"Registering with discovery server: {url}")
            response = requests.post(url, json=data, timeout=5)
            
            if response.status_code == 200:
                logger.info("Successfully registered")
                return True
            else:
                logger.error(f"Registration failed: {response.status_code}")
                return False
                
        except requests.exceptions.ConnectionError:
            logger.error(f"Cannot connect to discovery server at {self.server_url}")
            logger.info("Will retry on next heartbeat...")
            return False
        except Exception as e:
            logger.error(f"Registration error: {e}")
            return False
    
    def send_location_update(self, coordinates: Dict[str, any]) -> bool:
        """Send location update to discovery server"""
        try:
            url = f"{self.server_url}/api/update"
            data = {
                'device_id': self.device_id,
                'latitude': coordinates.get('latitude'),
                'longitude': coordinates.get('longitude'),
                'accuracy_meters': coordinates.get('accuracy_meters'),
                'source': coordinates.get('source'),
                'timestamp': datetime.now().isoformat()
            }
            
            response = requests.put(url, json=data, timeout=5)
            
            if response.status_code == 200:
                logger.debug(f"Location update sent: {coordinates.get('latitude'):.6f}, {coordinates.get('longitude'):.6f}")
                return True
            else:
                logger.warning(f"Location update failed: {response.status_code}")
                return False
                
        except requests.exceptions.ConnectionError:
            logger.warning("Cannot connect to discovery server")
            return False
        except Exception as e:
            logger.error(f"Location update error: {e}")
            return False
    
    def start(self):
        """Start the agent"""
        self.running = True
        logger.info("Starting GeoTag POS Agent...")
        logger.info(f"Device ID: {self.device_id}")
        logger.info(f"Discovery Server: {self.server_url}")
        
        # Set up signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        # Try to connect to GPS
        self.gps.connect()
        
        # Register with server
        registered = False
        while not registered and self.running:
            registered = self.register()
            if not registered:
                logger.info("Retrying registration in 5 seconds...")
                time.sleep(5)
        
        # Main loop
        while self.running:
            try:
                # Read coordinates
                coordinates = self.gps.read_coordinates()
                
                # Send update
                self.send_location_update(coordinates)
                
                # Log status
                source = coordinates.get('source', 'unknown')
                lat = coordinates.get('latitude', 0)
                lon = coordinates.get('longitude', 0)
                logger.info(f"Location: {lat:.6f}, {lon:.6f} (source: {source})")
                
                # Wait for next interval
                time.sleep(REPORT_INTERVAL)
                
            except KeyboardInterrupt:
                logger.info("Interrupted by user")
                break
            except Exception as e:
                logger.error(f"Error in main loop: {e}")
                time.sleep(REPORT_INTERVAL)
        
        logger.info("Agent stopped")
    
    def stop(self):
        """Stop the agent"""
        self.running = False
        self.gps.disconnect()
    
    def _signal_handler(self, signum, frame):
        """Handle termination signals"""
        logger.info(f"Received signal {signum}")
        self.stop()


def main():
    """Main entry point"""
    if len(sys.argv) > 1:
        if sys.argv[1] == '--register':
            agent = POSAgent()
            agent.register()
            return
        elif sys.argv[1] == '--help':
            print("GeoTag POS Agent")
            print("Usage: python pos_agent.py [options]")
            print("  --register    Register with server and exit")
            print("  --help         Show this help")
            return
    
    # Start agent
    agent = POSAgent()
    agent.start()


if __name__ == '__main__':
    main()

