# Product Requirements Document (PRD)
## POS Location Discovery System - Proof of Concept

### 1. Executive Summary
A network-based system that enables automatic discovery and geographic tracking of Point of Sale (POS) machines within the same local network. The system consists of two primary components: an agent that runs on POS machines to report their GPS location, and a management console that discovers and visualizes these POS devices.

### 2. Product Overview

#### Problem Statement
Organizations with distributed POS networks need real-time visibility into:
- Which POS machines are online in the network
- Geographic location of each POS device
- Network health and connectivity status

#### Solution
A lightweight, auto-deployable agent that:
- Installs automatically on POS machines via network script execution
- Reports GPS coordinates to a centralized discovery service
- Provides persistent connectivity status

### 3. User Personas
**Primary User**: Network Administrator / IT Operations Manager
- Needs to track all POS locations in real-time
- Requires simple deployment mechanism
- Must have reliable visibility into device status

### 4. Core Features & Requirements

#### 4.1 Agent Deployment (`priority: P0 - critical`)
- **Auto-installation via network script**
  - Must execute automatically when sent to POS
  - No manual intervention required
  - Supports Linux systems
- **Minimal system footprint**
  - Low CPU/memory usage
  - Non-intrusive background operation

#### 4.2 GPS Location Reporting (`priority: P0 - critical`)
- **Coordinate Acquisition**
  - Reads GPS coordinates from available hardware
  - Falls back to network-based geolocation if GPS unavailable
  - Reports lat/long with timestamp
- **Periodic Updates**
  - Configurable reporting interval (default: 30 seconds)
  - Event-driven updates on location change

#### 4.3 Agent-Controller Communication (`priority: P0 - critical`)
- **Discovery Protocol**
  - Agent broadcasts presence or registers with discovery service
  - Secure identification using device MAC/IP
- **Data Transmission**
  - JSON payload: `{device_id, latitude, longitude, timestamp, network_info}`
  - Uses standard TCP/UDP on configurable port

#### 4.4 Discovery Console (`priority: P0 - critical`)
- **Real-time POS List**
  - Displays all discovered POS machines
  - Shows status (online/offline) with last seen timestamp
  - Updates automatically as devices connect/disconnect
- **Geographic Visualization**
  - Optional: Map view showing POS locations
  - Basic list view with coordinates

#### 4.5 Security & Reliability (`priority: P1 - high`)
- **Authentication**
  - Shared secret or certificate-based auth
  - Network ACL restrictions
- **Error Handling**
  - Graceful degradation if GPS unavailable
  - Network reconnection logic
  - Logging of critical events

### 5. Technical Specifications

#### 5.1 System Architecture

```
┌─────────────────┐
│  Discovery PC   │
│  (Controller)   │
│                 │
│  - Discovery    │ ◄──────► Network
│    Server       │           Broadcast
│  - Web Console  │
└─────────────────┘
         ▲
         │
         │ TCP/UDP Messages
         │
┌────────┴────────┐
│  POS Machine    │
│   (Agent)       │
│                 │
│  - GPS Reader   │
│  - Location     │
│    Reporter     │
└─────────────────┘
```

#### 5.2 Technology Stack
- **POS Agent**: C++ (native, minimal dependencies)
- **Discovery Server**: C++ server application
- **Web Console**: HTML/CSS/JavaScript (or simple HTTP server)
- **Network Protocol**: Custom over TCP/UDP
- **Data Format**: JSON

#### 5.3 Deployment Flow

**Initial Setup:**
1. User runs deployment script on PC
2. Script scans network for potential POS machines
3. Script pushes agent binary to POS machines via SSH/SFTP
4. Agent auto-executes and registers with discovery service

**Ongoing Operation:**
1. Agent periodically reads GPS coordinates
2. Agent sends coordinates to discovery server
3. Server updates device registry
4. Console queries server for current device list
5. Console displays locations in real-time

### 6. Data Models

#### Device Information
```json
{
  "device_id": "string (MAC address)",
  "hostname": "string",
  "ip_address": "string",
  "latitude": "float",
  "longitude": "float",
  "timestamp": "ISO 8601",
  "status": "online|offline|error",
  "gps_available": "boolean"
}
```

#### Network Message Format
```json
{
  "type": "register|update|heartbeat",
  "device_id": "string",
  "data": { /* Device Information */ }
}
```

### 7. Success Metrics (PoC)
- ✅ Agent auto-installs on 3+ POS machines
- ✅ GPS coordinates received within 60 seconds
- ✅ All devices visible in console
- ✅ Location accuracy within 10 meters (GPS-dependent)
- ✅ No manual intervention required

### 8. Implementation Phases

#### Phase 1: Core Agent (`week 1`)
- GPS reading functionality
- Basic TCP communication
- JSON message formatting
- Simple registration with discovery server

#### Phase 2: Discovery Server (`week 1`)
- TCP/UDP listener
- Device registry
- JSON API for queries
- Basic authentication

#### Phase 3: Deployment & Console (`week 2`)
- Network deployment script
- Auto-installation mechanism
- Simple HTML console
- Real-time device list

#### Phase 4: Polish & Testing (`week 2`)
- Error handling
- Reconnection logic
- Logging
- Demo preparation

### 9. Out of Scope (PoC)
- Advanced security (encryption)
- User management/roles
- Historical location tracking
- Mobile apps
- Complex analytics

### 10. Risk & Dependencies
- **GPS Availability**: Devices must have GPS hardware
- **Network Configuration**: POS and PC must be on same LAN
- **Permission Requirements**: Script execution may need sudo
- **Platform Variations**: Linux distro-specific considerations

### 11. Demo Scenario
1. Start with 1 PC (controller) and 2-3 POS machines on network
2. Run deployment script from PC
3. Watch POS agents auto-install
4. Open console, see all POS locations appear
5. Display GPS coordinates and status in real-time

---

## Next Steps
1. **Choose implementation approach** (see technical options below)
2. **Set up development environment**
3. **Implement Phase 1** (Agent core)
4. **Iterate and test**

