# Multi-OS Installation - Quick Reference

## How Installation Works on Varied POS Systems

### The Challenge
POS machines run different operating systems:
- Ubuntu/Debian (Linux)
- Windows 10 IoT / Windows Embedded
- Android tablets
- Proprietary embedded OS

### The Solution: Universal Python Agent

We use a **single Python script** that works across all platforms and auto-detects its environment.

## Installation Flow

```
┌─────────────────────────────────────┐
│  1. Deploy Script (from PC)         │
│     - Scans network                 │
│     - Detects OS per POS            │
└─────────────────────────────────────┘
              │
              ▼
    ┌─────────┴─────────┐
    │                   │
┌───▼────┐         ┌───▼────┐
│ Linux  │         │Windows │
│ POS    │         │ POS    │
└────────┘         └────────┘
    │                   │
    ▼                   ▼
Same Python      Same Python
Agent File       Agent File
    │                   │
    ▼                   ▼
Auto-detects    Auto-detects
Creates         Creates
systemd         Task Scheduler
service         service
```

## Platform Detection & Adaptation

### At Deployment Time (from PC):

```python
# deployment/deploy.py

# Step 1: Discover POS machines
machines = scan_network('192.168.1.0/24')
# Returns: [{'ip': '192.168.1.10', 'os': 'linux'}, 
#           {'ip': '192.168.1.11', 'os': 'windows'}]

# Step 2: Detect OS for each
for machine in machines:
    os_type = detect_remote_os(machine['ip'])
    # Tries: ssh → uname (Linux)
    #        winrm → systeminfo (Windows)
    
# Step 3: Deploy universal agent
for machine in machines:
    copy_file('agent/pos_agent.py', machine['ip'])
    # Same file to all machines!
    
# Step 4: Install platform-specific service
for machine in machines:
    if machine['os'] == 'linux':
        execute_remote(machine, 'systemctl enable geotag-agent')
    elif machine['os'] == 'windows':
        execute_remote(machine, 'schtasks /create ...')
```

### At Runtime (on POS machine):

```python
# agent/pos_agent.py

import platform

# Auto-detect OS
current_os = platform.system()

if current_os == "Linux":
    # Use Linux-specific GPS port
    GPS_PORT = '/dev/ttyUSB0'
    # Install as systemd service
    
elif current_os == "Windows":
    # Use Windows GPS port
    GPS_PORT = 'COM1'
    # Install as scheduled task
    
elif current_os == "Darwin":  # macOS
    GPS_PORT = '/dev/cu.usbserial'
    # Install as launchd service
```

## Service Installation Methods

### Linux (systemd)

```bash
# Agent creates service file
sudo tee /etc/systemd/system/geotag-agent.service << EOF
[Unit]
Description=GeoTag POS Agent
After=network.target

[Service]
Type=simple
ExecStart=/usr/bin/python3 /opt/geotag/pos_agent.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Enable and start
sudo systemctl daemon-reload
sudo systemctl enable geotag-agent
sudo systemctl start geotag-agent
```

### Windows (Task Scheduler)

```batch
REM Agent creates scheduled task
schtasks /create /tn "GeoTag Agent" /tr "python C:\geotag\pos_agent.py" /sc onstart /ru SYSTEM /f
```

### Android (Service)

```python
# Using SL4A or similar
# Runs as background service
```

## Example: Deploying to 3 Different POS Machines

```bash
# From PC, run deployment script
python deployment/deploy.py

# Output:
# Scanning network 192.168.1.0/24...
# Found machine at 192.168.1.10 - Linux (Ubuntu 20.04)
# Found machine at 192.168.1.11 - Windows (Windows 10 IoT)
# Found machine at 192.168.1.12 - Linux (Raspberry Pi)
#
# Deploying agent to 192.168.1.10 (Linux)...
#   → Copied agent
#   → Installed systemd service
#   → Started service
#   ✓ Success
#
# Deploying agent to 192.168.1.11 (Windows)...
#   → Copied agent
#   → Installed scheduled task
#   → Started task
#   ✓ Success
#
# Deploying agent to 192.168.1.12 (Linux)...
#   → Copied agent
#   → Installed systemd service
#   → Started service
#   ✓ Success
#
# All agents deployed and running!
```

## Handling Edge Cases

### Case 1: No Python Installed on POS
**Solution**: Bundle portable Python with agent
```bash
# Include embedded Python in agent package
agent/
├── python.exe          # Windows portable Python
└── pos_agent.py

# Install script detects and uses bundled Python
```

### Case 2: No SSH/Root Access
**Solution**: HTTP download + user-level installation
```bash
# POS downloads agent from PC
curl http://PC_IP:8080/download/agent.py -o /tmp/agent.py
python3 /tmp/agent.py --install
```

### Case 3: Proprietary/Embedded OS
**Solution**: Pre-compiled binaries or web-based agent
```bash
# Provide platform-specific builds
agent/
├── agent_linux_x86_64
├── agent_windows_x86_64.exe
├── agent_armv7_android
```

## Quick Start for Demo

### For Proof of Concept:

1. **Assumption**: Most POS machines run Linux
2. **Approach**: Universal Python agent
3. **Deployment**: SSH-based, auto-detects OS

### If Testing on Different Platforms:

```bash
# Test on Linux POS:
ssh pos_user@linux_pos_ip
python3 /opt/geotag/pos_agent.py

# Test on Windows POS:
ssh pos_user@windows_pos_ip  # or WinRM
python3 C:\geotag\pos_agent.py

# Both run the same code, adapt to platform automatically!
```

## Key Advantages of This Approach

✅ **Single codebase** - one Python file for all platforms
✅ **Auto-detection** - agent knows what OS it's on
✅ **Flexible** - works with or without GPS hardware
✅ **Easy updates** - push new version to all POS at once
✅ **No compilation** - pure Python, runs everywhere

## What Gets Installed Where

### On PC (Discovery Server):
```bash
GeoTag/
├── deployment/deploy.py          # Deploys to POS
├── server/discovery_server.py     # Receives location data
└── server/templates/index.html    # Web console
```

### On POS Machines:
```bash
# Linux:
/opt/geotag/
├── pos_agent.py                   # Same file everywhere
├── gps_reader.py
└── requirements.txt

# Windows:
C:\geotag\
├── pos_agent.py                   # Same file!
├── gps_reader.py
└── requirements.txt

# Android:
/data/local/tmp/geotag/
├── pos_agent.py                   # Same file!
└── requirements.txt
```

All running the **exact same code**, just adapted to their environment!

