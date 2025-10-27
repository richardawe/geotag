# GeoTag - POS Location Discovery System

A cross-platform application that enables real-time discovery and tracking of POS (Point of Sale) machines across a network by reporting their GPS coordinates to a central discovery server.

## 📋 Overview

**GeoTag** consists of two main components:

1. **Discovery Server** (PC): Web-based console that shows all connected POS machines and their GPS locations
2. **POS Agent** (POS machines): Lightweight background service that reports GPS coordinates

### Demo Use Case

Perfect for businesses that need to:
- Track POS machine locations in real-time
- Monitor which devices are online/offline
- View GPS coordinates of all devices
- Deploy agents automatically across varied OS environments

## 🚀 Quick Start (Demo)

### Prerequisites

- Python 3.7+ installed on both PC and POS machines
- Python packages installed: `pip install -r requirements.txt`
- Network connectivity between PC and POS machines

### Step 1: Start Discovery Server

On your PC (discovery server):

```bash
cd GeoTag/server
python discovery_server.py
```

Server will start at: `http://localhost:8080`

You should see:
```
Starting GeoTag Discovery Server on 0.0.0.0:8080
Web console: http://localhost:8080
```

### Step 2: Deploy Agent to POS Machines

#### Option A: Automatic Deployment

```bash
python deploy.py
```

The script will:
1. Ask for POS machine IP addresses
2. Create deployment packages in `deployments/` directory
3. Provide installation instructions

#### Option B: Manual Installation

**For Linux POS machines:**

```bash
# Copy agent files to POS machine
scp -r agent/ pos_user@POS_IP:/tmp/geotag/

# SSH to POS machine
ssh pos_user@POS_IP

# On POS machine:
cd /tmp/geotag
pip3 install -r requirements.txt
export DISCOVERY_SERVER_URL=http://PC_IP:8080
python3 pos_agent.py &
```

**For Windows POS machines:**

```powershell
# Copy agent files to POS machine
xcopy C:\GeoTag\agent C:\geotag\ /E /I

# On POS machine:
cd C:\geotag
pip install -r requirements.txt
set DISCOVERY_SERVER_URL=http://PC_IP:8080
python pos_agent.py
```

### Step 3: View Results

Open your browser and navigate to:
```
http://localhost:8080
```

You'll see:
- List of all connected POS machines
- GPS coordinates for each device
- Online/offline status
- Real-time updates (auto-refreshes every 5 seconds)

## 📁 Project Structure

```
GeoTag/
├── agent/                    # POS agent files
│   ├── pos_agent.py         # Universal agent (cross-platform)
│   ├── gps_reader.py        # GPS coordinate reading
│   └── requirements.txt     # Agent dependencies
├── server/                   # Discovery server
│   ├── discovery_server.py  # Flask API server
│   ├── templates/           # Web console
│   │   └── index.html       # UI
│   └── static/              # CSS/JS files
├── deployment/              # Deployment scripts
├── deploy.py               # Main deployment tool
├── requirements.txt        # All dependencies
├── README.md              # This file
└── PRD.md                 # Product Requirements
```

## 🌍 Cross-Platform Support

The POS agent automatically detects and adapts to:

- **Linux** (Ubuntu, Debian, Raspberry Pi, etc.)
- **Windows** (Windows 10, Windows IoT, Windows Embedded)
- **macOS** (for testing)
- **Android** (with SL4A or similar)

See `MULTI_OS_INSTALL.md` for detailed deployment strategies.

## 🎯 Features

### Discovery Server
- ✅ RESTful API for device registration
- ✅ Real-time device tracking
- ✅ Automatic offline detection (2-minute timeout)
- ✅ Web-based console
- ✅ Statistics dashboard

### POS Agent
- ✅ Auto-detects platform (Linux/Windows/macOS)
- ✅ GPS hardware support (USB serial GPS)
- ✅ IP geolocation fallback (when GPS unavailable)
- ✅ Demo mode with mock coordinates (for testing without hardware)
- ✅ Background service mode
- ✅ Automatic reconnection
- ✅ Comprehensive logging

## 📡 GPS Hardware Support

The system supports multiple GPS input methods:

1. **USB GPS devices** (primary)
   - Automatic detection: `/dev/ttyUSB0`, `COM1`, etc.
   - Standard NMEA protocol

2. **IP Geolocation** (fallback)
   - When GPS hardware unavailable
   - Uses IP address geolocation
   - ~1km accuracy

3. **Demo Mode** (for testing)
   - Generates mock coordinates per machine
   - Perfect for demo without GPS hardware

## 🔧 Configuration

### Environment Variables

**POS Agent:**
- `DISCOVERY_SERVER_URL`: URL of discovery server (default: `http://localhost:8080`)
- `REPORT_INTERVAL`: Update interval in seconds (default: 30)
- `DEVICE_ID`: Manual device ID (auto-generated if not set)

**Discovery Server:**
- `SERVER_HOST`: Server host (default: `0.0.0.0`)
- `SERVER_PORT`: Server port (default: `8080`)

### Example Configuration

```bash
# On POS machine, set discovery server IP
export DISCOVERY_SERVER_URL=http://192.168.1.100:8080

# Run agent
python3 pos_agent.py
```

## 📊 API Endpoints

### Register Device
```bash
POST /api/register
Body: {
  "device_id": "aa:bb:cc:dd:ee:ff",
  "hostname": "pos-001",
  "ip_address": "192.168.1.10"
}
```

### Update Location
```bash
PUT /api/update
Body: {
  "device_id": "aa:bb:cc:dd:ee:ff",
  "latitude": 37.7749,
  "longitude": -122.4194,
  "accuracy_meters": 5
}
```

### Get All Devices
```bash
GET /api/devices
Response: {
  "count": 3,
  "devices": [...]
}
```

### Get Statistics
```bash
GET /api/stats
Response: {
  "total_devices": 3,
  "online_devices": 2,
  "offline_devices": 1
}
```

## 🧪 Testing Without GPS Hardware

The system works perfectly for demos without GPS hardware:

1. **Mock Coordinates**: Agent generates consistent mock coordinates per machine
2. **IP Geolocation**: Uses IP address for approximate location
3. **Demo Mode**: Fully functional with simulated GPS data

Just run the agent without connecting any GPS device!

## 🎬 Demo Scenario

1. Start discovery server on PC
2. Open console at `http://localhost:8080`
3. Run agents on 2-3 POS machines (or simulate with multiple terminal windows)
4. Watch devices appear in console with GPS coordinates
5. Show real-time updates and offline detection

## 📝 Troubleshooting

### Agent Not Connecting

```bash
# Check if discovery server is reachable
curl http://PC_IP:8080/api/stats

# Check agent logs
tail -f agent/logs/pos_agent.log
```

### No GPS Data

```bash
# Agent will use IP geolocation or demo coordinates
# Check logs to see source of coordinates:
grep "source" agent/logs/pos_agent.log
```

### Device Shows Offline

- Check network connectivity
- Verify DISCOVERY_SERVER_URL is correct
- Check if agent process is running: `ps aux | grep pos_agent`

## 📚 Documentation

- `PRD.md` - Product Requirements Document
- `TECHNICAL_PLAN.md` - Technical architecture and implementation
- `DEPLOYMENT_STRATEGY.md` - Multi-OS deployment strategies
- `MULTI_OS_INSTALL.md` - Installation reference

## 🔒 Security Notes (Demo Version)

This is a proof-of-concept/demo version. For production use:
- Add TLS/SSL encryption
- Implement authentication
- Use secure communication channels
- Add rate limiting and input validation

## 📄 License

MIT License - Free for commercial and private use

## 🤝 Support

For questions or issues:
1. Check logs in `agent/logs/pos_agent.log`
2. Review documentation in `docs/` directory
3. Check server console output

---

**Built for cross-platform POS discovery and location tracking**

