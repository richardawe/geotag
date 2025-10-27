# Technical Implementation Plan
## POS Location Discovery System

### Technology Stack Selection

#### Critical Consideration: Varied POS Operating Systems
POS machines run different OS types (Linux, Windows, Android, proprietary embedded). We need a **universal, cross-platform solution**.

#### Option A: Universal Python Agent (Recommended for PoC)

**Agent** (Python):
- `pyserial` for GPS
- `socket` library for networking
- `requests` for HTTP
- Single-file script
- Platform detection (`platform` module)
- OS-specific service installation

**Pros:**
- ✅ Works on Linux, Windows, macOS, Android
- ✅ Single codebase for all platforms
- ✅ Rapid development
- ✅ Rich GPS libraries
- ✅ Easy debugging
- ✅ No compilation needed

**Cons:**
- Requires Python 3.7+ runtime (or bundled portable Python)
- Higher memory footprint than native

**Discovery Server** (Python):
- Flask or FastAPI
- JSON API
- SQLite for device registry

#### Option B: Native Multi-Platform Builds

**Agent** (Compiled for each OS):
- C++ or Go for single-binary solution
- Separate builds for Linux (ELF), Windows (.exe), Android (.apk)
- Static linking for minimal dependencies

**Pros:**
- Fast, native performance
- Minimal dependencies
- Low memory footprint
- No runtime required

**Cons:**
- Much longer development time
- Platform-specific compilation builds
- Harder to debug
- Multiple codebases or complex build system

#### Option C: Hybrid Web-Based Agent

**Agent** (JavaScript + HTML):
- Runs in browser or Node.js
- HTML5 Geolocation API
- Fetch API for communication
- No installation required

**Pros:**
- Zero installation
- Works everywhere with browser
- Easy updates (just refresh)

**Cons:**
- Requires browser to stay open
- Limited GPS access via browser
- Less control over background operation

### Recommended Approach for PoC: Universal Python Agent

Use **Python for everything** - single cross-platform solution that auto-detects OS and adapts installation method accordingly.

### System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     Network Layer                         │
└─────────────────────────────────────────────────────────┘
                            │
            ┌───────────────┴────────────────┐
            │                                  │
┌───────────▼──────────┐         ┌────────────▼──────────┐
│  Discovery Server    │         │   POS Agent (1...N)   │
│  (PC: Port 8080)     │◄────────┤                       │
│                      │  HTTP   │  - GPS Reader          │
│  - TCP Listener      │  JSON   │  - Heartbeat          │
│  - Device Registry   │         │  - Auto-register      │
│  - REST API          │         │  - Background service │
└──────────────────────┘         └───────────────────────┘
            │
            │ HTTP GET /api/devices
┌───────────▼──────────┐
│   Web Console         │
│   (Browser)           │
│   - Device List       │
│   - Map View          │
└───────────────────────┘
```

### Project Structure

```
GeoTag/
├── deployment/
│   ├── deploy.py              # Main deployment script
│   └── agent_install.sh       # Script pushed to POS
├── agent/
│   ├── pos_agent.py           # POS background service
│   ├── gps_reader.py          # GPS coordinate reading
│   └── requirements.txt       # Python dependencies
├── server/
│   ├── discovery_server.py    # Device registry & API
│   ├── device_store.py        # In-memory database
│   └── templates/
│       └── index.html         # Web console UI
└── README.md
```

### Component Breakdown

#### 1. Multi-OS Deployment Script (`deployment/deploy.py`)

**Purpose**: Send and install agent on POS machines across different operating systems

**Features**:
- Scan network for available machines
- Detect OS type per machine (Linux, Windows, Android)
- Push universal Python agent
- Execute OS-specific installation
- Verify agent is running
- Handle authentication (password/key)

**Implementation**:
```python
import paramiko
import nmap
import platform  # For remote OS detection
import subprocess

class MultiOSDeployer:
    def discover_pos_machines(self, network_range='192.168.1.0/24'):
        """Scan network and detect OS type for each machine"""
        machines = []
        for ip in scan_network(network_range):
            if test_connection(ip):
                os_type = self.detect_remote_os(ip)
                machines.append({
                    'ip': ip,
                    'os': os_type,
                    'accessible': True
                })
        return machines
    
    def detect_remote_os(self, pos_ip):
        """Detect operating system remotely"""
        # Try Linux first
        if test_ssh_connection(pos_ip):
            result = run_remote_command(pos_ip, 'uname -s')
            if 'Linux' in result:
                return 'linux'
        
        # Try Windows
        if test_windows_connection(pos_ip):
            result = run_remote_command(pos_ip, 'systeminfo')
            if 'Windows' in result:
                return 'windows'
        
        return 'unknown'
    
    def deploy_agent_to_pos(self, machine):
        """Deploy agent with OS-specific installation"""
        os_type = machine['os']
        
        # Copy universal Python agent
        self.copy_file(f'agent/pos_agent.py', machine['ip'])
        
        # Execute OS-specific install
        if os_type == 'linux':
            self.install_linux_service(machine)
        elif os_type == 'windows':
            self.install_windows_service(machine)
        elif os_type == 'android':
            self.install_android_service(machine)
        
        # Verify agent running
        self.verify_agent_status(machine)
```

#### 2. Universal POS Agent (`agent/pos_agent.py`)

**Purpose**: Cross-platform background service that reports GPS location

**Features**:
- **Auto-detects OS** (Linux/Windows/macOS/Android)
- Read GPS coordinates from serial/USB GPS device
- HTTP POST to discovery server every 30s
- Auto-register on startup
- Send heartbeats
- Handle network failures gracefully
- **OS-specific service installation**

**Implementation**:
```python
import platform
import sys

def get_platform():
    """Detect running platform and return config"""
    system = platform.system()
    
    if system == "Linux":
        return {
            'gps_port': '/dev/ttyUSB0',
            'service_type': 'systemd',
            'install_script': 'install_linux_service.sh'
        }
    elif system == "Windows":
        return {
            'gps_port': 'COM1',
            'service_type': 'task_scheduler',
            'install_script': 'install_windows_service.bat'
        }
    else:
        return {
            'gps_port': 'auto-detect',
            'service_type': 'manual',
            'install_script': None
        }

# Agent automatically adapts to platform
PLATFORM_CONFIG = get_platform()
DISCOVERY_SERVER_URL = "http://<PC_IP>:8080/api/register"
REPORT_INTERVAL = 30  # seconds
```

#### 3. Discovery Server (`server/discovery_server.py`)

**Purpose**: Central registry of all POS devices

**Features**:
- HTTP REST API
- Device registration endpoint
- Location update endpoint
- Device listing endpoint
- Health check/heartbeat handling
- Mark devices as offline after timeout

**Endpoints**:
- `POST /api/register` - Agent registers
- `PUT /api/update` - Agent sends location update
- `GET /api/devices` - Console fetches all devices
- `GET /api/devices/{device_id}` - Get specific device

#### 4. Web Console (`server/templates/index.html`)

**Purpose**: Real-time device dashboard

**Features**:
- List all POS devices
- Display GPS coordinates
- Show online/offline status
- Auto-refresh every 5 seconds
- Optional map view (OpenStreetMap or Google Maps API)

### GPS Integration Strategy

#### Hardware Options:
1. **USB GPS dongle** - Most common, plug-and-play
2. **GPS module via serial** - `/dev/ttyUSB0` or similar
3. **Network-based geolocation** - Fallback using IP geolocation API

#### Python Implementation:
```python
import pynmea2  # Parse NMEA sentences
import serial

def read_gps_coordinates():
    # Open serial port
    # Parse NMEA $GPGGA or $GPRMC sentence
    # Extract lat/lon
    # Return as dict
    pass
```

#### Fallback Geocoding:
```python
import geocoder

def get_ip_based_location():
    # Use IP geolocation
    # Less accurate but always available
    pass
```

### Network Communication Protocol

#### Registration Message (Agent → Server)
```json
{
  "device_id": "aa:bb:cc:dd:ee:ff",
  "hostname": "pos-001",
  "ip_address": "192.168.1.100",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

#### Location Update Message (Agent → Server)
```json
{
  "device_id": "aa:bb:cc:dd:ee:ff",
  "latitude": 37.7749,
  "longitude": -122.4194,
  "timestamp": "2024-01-15T10:30:30Z",
  "gps_available": true,
  "accuracy_meters": 5
}
```

#### Device List Response (Server → Console)
```json
{
  "devices": [
    {
      "device_id": "aa:bb:cc:dd:ee:ff",
      "hostname": "pos-001",
      "ip_address": "192.168.1.100",
      "latitude": 37.7749,
      "longitude": -122.4194,
      "last_seen": "2024-01-15T10:30:30Z",
      "status": "online"
    }
  ]
}
```

### Security Considerations

#### PoC Level:
- Shared secret key for authentication
- Network isolation (local LAN only)
- Basic IP whitelist

#### Production Level (Future):
- TLS/SSL encryption
- Certificate-based authentication
- Role-based access control
- Audit logging

### Deployment Workflow

1. **Admin runs deployment script**
   ```bash
   python deployment/deploy.py --network 192.168.1.0/24
   ```

2. **Script discovers POS machines**
   - Scans network for SSH
   - Attempts connection
   - Tests authentication

3. **Agent files pushed to POS**
   ```bash
   # Via SCP
   scp -r agent/ pos_user@192.168.1.100:/tmp/geotag/
   ```

4. **Installation script executes**
   ```bash
   # Via SSH
   ssh pos_user@192.168.1.100 'chmod +x /tmp/geotag/install.sh && /tmp/geotag/install.sh'
   ```

5. **Agent starts as service**
   - Systemd service (Linux)
   - Auto-starts on boot
   - Runs in background

### Development Phases

#### Phase 1: GPS Reading (2-3 days)
- Test with USB GPS device
- Read and parse NMEA data
- Extract lat/lon coordinates
- Unit tests

#### Phase 2: Agent-Server Communication (2-3 days)
- HTTP client in agent
- HTTP server with REST endpoints
- JSON message handling
- Registration logic

#### Phase 3: Deployment Script (1-2 days)
- Network scanning
- SCP/SFTP automation
- Remote script execution
- Error handling

#### Phase 4: Web Console (1-2 days)
- HTML/CSS dashboard
- JavaScript polling
- Device list rendering
- Status indicators

#### Phase 5: Integration & Testing (1-2 days)
- End-to-end testing
- Error scenarios
- Demo preparation

### Testing Strategy

1. **Unit Tests**: GPS parsing, JSON handling
2. **Integration Tests**: Agent-server communication
3. **System Tests**: Full deployment on 2-3 machines
4. **Demo Tests**: Rehearse presentation scenario

### Installation Requirements

**On Discovery PC:**
- Python 3.7+
- `pip install flask requests paramiko python-nmap`

**On POS Machines:**
- Python 3.7+ (if using Python agent)
- USB GPS device or serial GPS module
- Network connectivity to PC

### Demo Script

1. Show empty console
2. Run deployment script
3. Watch console populate with devices
4. Show GPS coordinates updating
5. Disconnect one device, show offline status
6. Reconnect, show back online

---

## Recommended Implementation Order

1. **Day 1-2**: GPS reading module + basic agent
2. **Day 3-4**: Discovery server + registration
3. **Day 5**: Deployment script
4. **Day 6**: Web console
5. **Day 7**: Integration testing & demo prep

