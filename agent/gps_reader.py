"""
GPS Reader Module - Cross-platform GPS coordinate reading
Supports USB GPS devices with fallback to IP geolocation
"""

import serial
import serial.tools.list_ports
import time
import logging
from typing import Optional, Dict
import platform

try:
    import pynmea2  # For parsing NMEA sentences
except ImportError:
    pynmea2 = None

try:
    import geocoder  # For IP-based fallback
except ImportError:
    geocoder = None

logger = logging.getLogger(__name__)


class GPSReader:
    """Cross-platform GPS reader with USB GPS and IP geolocation fallback"""
    
    def __init__(self):
        self.serial_port = None
        self.last_coordinates = None
        self.gps_available = False
        
    def detect_gps_device(self) -> Optional[str]:
        """
        Auto-detect USB GPS device across platforms
        
        Returns: port name (e.g., '/dev/ttyUSB0' on Linux, 'COM3' on Windows)
        """
        # Common GPS device identifiers
        gps_keywords = ['gps', 'garmin', 'gpsmap', 'usb serial']
        
        all_ports = serial.tools.list_ports.comports()
        
        for port in all_ports:
            port_str = str(port).lower()
            if any(keyword in port_str for keyword in gps_keywords):
                logger.info(f"Found potential GPS device: {port.device}")
                return port.device
        
        # No specific GPS device found, try common ports
        common_ports = []
        system = platform.system()
        
        if system == 'Linux':
            common_ports = ['/dev/ttyUSB0', '/dev/ttyUSB1', '/dev/ttyACM0']
        elif system == 'Windows':
            common_ports = [f'COM{i}' for i in range(1, 10)]
        elif system == 'Darwin':  # macOS
            common_ports = ['/dev/cu.usbserial', '/dev/cu.SLAB_USBtoUART']
        
        for port in common_ports:
            try:
                test_ser = serial.Serial(port, timeout=1)
                test_ser.close()
                logger.info(f"Testing port: {port}")
                return port
            except:
                continue
        
        logger.warning("No GPS device found")
        return None
    
    def connect(self, port: Optional[str] = None) -> bool:
        """Connect to GPS device"""
        if port is None:
            port = self.detect_gps_device()
            
        if port is None:
            logger.warning("No GPS hardware available")
            self.gps_available = False
            return False
        
        try:
            self.serial_port = serial.Serial(
                port,
                baudrate=4800,  # Standard GPS baud rate
                timeout=1
            )
            self.gps_available = True
            logger.info(f"Connected to GPS on {port}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to GPS: {e}")
            self.gps_available = False
            return False
    
    def read_coordinates(self) -> Dict[str, any]:
        """
        Read GPS coordinates from connected device or fallback to IP geolocation
        
        Returns: dict with lat, lon, accuracy, source
        """
        # Try hardware GPS first
        if self.gps_available and self.serial_port:
            coords = self._read_from_hardware()
            if coords:
                return coords
        
        # Fallback to IP geolocation
        coords = self._read_from_ip()
        if coords:
            return coords
        
        # Return demo/mock coordinates if nothing works (for demo purposes)
        logger.warning("No GPS available, using demo coordinates")
        return self._get_demo_coordinates()
    
    def _read_from_hardware(self) -> Optional[Dict[str, any]]:
        """Read from USB GPS device"""
        if not self.serial_port or not self.serial_port.is_open:
            return None
        
        try:
            # Read NMEA sentences
            for _ in range(10):  # Try up to 10 times
                raw_line = self.serial_port.readline().decode('utf-8', errors='ignore')
                
                if '$GPGGA' in raw_line or '$GPRMC' in raw_line:
                    if pynmea2:
                        try:
                            msg = pynmea2.parse(raw_line)
                            if hasattr(msg, 'latitude') and hasattr(msg, 'longitude'):
                                lat = msg.latitude
                                lon = msg.longitude
                                
                                if lat and lon and lat != 0 and lon != 0:
                                    return {
                                        'latitude': lat,
                                        'longitude': lon,
                                        'accuracy_meters': 5,
                                        'source': 'gps_hardware',
                                        'timestamp': time.time()
                                    }
                        except:
                            pass
                    else:
                        # Simple parsing without pynmea2
                        parts = raw_line.split(',')
                        if '$GPGGA' in raw_line and len(parts) > 6:
                            try:
                                lat_deg = float(parts[2])
                                lat_dir = parts[3]
                                lon_deg = float(parts[4])
                                lon_dir = parts[5]
                                
                                lat = (lat_deg // 100) + (lat_deg % 100) / 60
                                if lat_dir == 'S':
                                    lat = -lat
                                
                                lon = (lon_deg // 100) + (lon_deg % 100) / 60
                                if lon_dir == 'W':
                                    lon = -lon
                                
                                if lat and lon and lat != 0 and lon != 0:
                                    return {
                                        'latitude': lat,
                                        'longitude': lon,
                                        'accuracy_meters': 10,
                                        'source': 'gps_hardware',
                                        'timestamp': time.time()
                                    }
                            except:
                                pass
            
        except Exception as e:
            logger.error(f"Error reading GPS hardware: {e}")
        
        return None
    
    def _read_from_ip(self) -> Optional[Dict[str, any]]:
        """Fallback to IP-based geolocation"""
        if geocoder:
            try:
                g = geocoder.ip('me')
                if g.ok:
                    return {
                        'latitude': g.latlng[0],
                        'longitude': g.latlng[1],
                        'accuracy_meters': 1000,
                        'source': 'ip_geolocation',
                        'timestamp': time.time()
                    }
            except Exception as e:
                logger.error(f"IP geolocation failed: {e}")
        
        return None
    
    def _get_demo_coordinates(self) -> Dict[str, any]:
        """
        Generate demo coordinates for proof of concept
        Simulates different POS locations
        """
        import hashlib
        import socket
        
        # Use hostname to generate consistent mock coordinates per machine
        hostname = socket.gethostname()
        hash_val = int(hashlib.md5(hostname.encode()).hexdigest(), 16)
        
        # Generate coordinates in a reasonable demo area (e.g., SF Bay Area)
        lat_base = 37.7749 + (hash_val % 100) / 1000  # Vary by ~1km
        lon_base = -122.4194 + ((hash_val // 100) % 100) / 1000
        
        return {
            'latitude': lat_base,
            'longitude': lon_base,
            'accuracy_meters': 100,
            'source': 'demo_mock',
            'timestamp': time.time()
        }
    
    def disconnect(self):
        """Close GPS connection"""
        if self.serial_port and self.serial_port.is_open:
            self.serial_port.close()
            logger.info("Disconnected from GPS")


if __name__ == '__main__':
    # Test GPS reader
    logging.basicConfig(level=logging.INFO)
    
    reader = GPSReader()
    reader.connect()
    
    if reader.gps_available:
        print("GPS Hardware Available")
    else:
        print("Using fallback geolocation")
    
    coords = reader.read_coordinates()
    print(f"Coordinates: {coords}")

