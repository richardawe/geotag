# GeoTag - Usage Guide

## ✅ Your System is Working!

The demo ran successfully - agents registered and fetched GPS coordinates!

---

## 🚀 How to Use the System

### Option 1: Automated Demo (Recommended)

Run everything together (server + 3 agents):

```bash
python3 test_demo.py
```

Then open browser to: http://localhost:8080

Press Ctrl+C to stop.

---

### Option 2: Manual Operation (For Real Deployment)

**Terminal 1** - Start Discovery Server:
```bash
cd server
python3 discovery_server.py
```

Leave this running - it serves the web console.

**Terminal 2** - Run POS Agent:
```bash
export DISCOVERY_SERVER_URL=http://localhost:8080
cd agent
python3 pos_agent.py
```

**Terminal 3** - Run Another Agent (optional):
```bash
export DISCOVERY_SERVER_URL=http://localhost:8080
cd agent
python3 pos_agent.py
```

**Browser**: Open http://localhost:8080

---

## 📊 What You'll See

The web console shows:
- ✅ Device hostname
- ✅ IP address  
- ✅ GPS coordinates (latitude, longitude)
- ✅ Status (online/offline)
- ✅ Last seen time
- ✅ OS type

Updates automatically every 5 seconds!

---

## 🔧 Troubleshooting

### Port Already in Use

If you see "Address already in use":
```bash
# Kill any process on port 8080
lsof -ti:8080 | xargs kill -9
```

### Server Not Starting

Check if Flask is installed:
```bash
pip install flask flask-cors
```

### Agents Not Appearing

1. Check agent is running: `ps aux | grep pos_agent`
2. Check logs: `tail -f agent/logs/pos_agent.log`
3. Verify URL: `export DISCOVERY_SERVER_URL=http://localhost:8080`

### No GPS Coordinates

**This is normal!** The system uses:
1. USB GPS hardware (if available)
2. IP geolocation (if no GPS)
3. Demo coordinates (for testing)

Check source in logs or console.

---

## 🌐 Network Deployment

### Start Server on Your PC

```bash
cd server
python3 discovery_server.py
```

Find your IP:
```bash
ifconfig | grep "inet " | grep -v 127.0.0.1
# Example: 192.168.1.100
```

### Deploy to POS Machines

On each POS machine:
```bash
# Linux/Mac
export DISCOVERY_SERVER_URL=http://192.168.1.100:8080
cd agent
python3 pos_agent.py &

# Windows  
set DISCOVERY_SERVER_URL=http://192.168.1.100:8080
cd C:\geotag\agent
python pos_agent.py
```

### View Console

Open browser on PC:
```
http://192.168.1.100:8080
```

Or from any machine on network.

---

## 🎯 Common Workflows

### Quick Test
```bash
python3 test_demo.py
# Open http://localhost:8080
```

### Deploy to Network
```bash
# On PC
cd server && python3 discovery_server.py

# On each POS
DISCOVERY_SERVER_URL=http://PC_IP:8080 python3 agent/pos_agent.py &
```

### Development/Testing
```bash
# Terminal 1: Server
cd server && python3 discovery_server.py

# Terminal 2: Agent
cd agent && DISCOVERY_SERVER_URL=http://localhost:8080 python3 pos_agent.py

# Terminal 3: Another agent
cd agent && DISCOVERY_SERVER_URL=http://localhost:8080 python3 pos_agent.py
```

---

## 📝 Configuration

### Change Update Frequency

Edit `agent/pos_agent.py`:
```python
REPORT_INTERVAL = 60  # Change from 30 to 60 seconds
```

### Change Server Port

Edit `server/discovery_server.py`:
```python
app.run(host='0.0.0.0', port=9000)  # Change from 8080
```

### Change Offline Timeout

Edit `server/discovery_server.py`:
```python
OFFLINE_TIMEOUT = 300  # Change from 120 (2 minutes to 5 minutes)
```

---

## 💡 Tips

### View All Logs
```bash
tail -f agent/logs/pos_agent.log
```

### Run Agent in Background
```bash
nohup python3 agent/pos_agent.py > agent.log 2>&1 &
```

### Install as Service (Linux)
```bash
sudo systemctl start geotag-agent
sudo systemctl enable geotag-agent
```

### Check API
```bash
curl http://localhost:8080/api/devices
```

---

## ✅ Success Checklist

- [ ] Server starts without errors
- [ ] Can open http://localhost:8080 in browser
- [ ] Agent registers successfully
- [ ] GPS coordinates appear in console
- [ ] Status shows "online"
- [ ] Updates happen automatically

---

## 🎉 You're Ready!

Your GeoTag system is working. Use it for:
- Demos to stakeholders
- Testing POS deployments
- Tracking devices on your network
- Proof of concept development

