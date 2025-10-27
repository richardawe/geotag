# GeoTag - Quick Start Guide
## Get Running in 5 Minutes

### What You Need
- Python 3.7+ installed
- Two or more machines on the same network (or simulate with multiple terminals)

---

## 🎯 Demo Setup (No Hardware Required)

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Start Discovery Server

On your PC (terminal 1):

```bash
cd server
python3 discovery_server.py
```

You'll see:
```
Starting GeoTag Discovery Server on 0.0.0.0:8080
Web console: http://localhost:8080
```

### Step 3: Simulate POS Agents

In new terminal windows, run the agent multiple times:

**Terminal 2** (simulating POS #1):
```bash
export DISCOVERY_SERVER_URL=http://localhost:8080
cd agent
python3 pos_agent.py
```

**Terminal 3** (simulating POS #2):
```bash
export DISCOVERY_SERVER_URL=http://localhost:8080
cd agent
python3 pos_agent.py
```

**Terminal 4** (simulating POS #3):
```bash
export DISCOVERY_SERVER_URL=http://localhost:8080
cd agent
python3 pos_agent.py
```

### Step 4: View Console

Open browser: http://localhost:8080

You should see all three "POS machines" with their GPS coordinates!

---

## 🌐 Network Deployment (Multiple Machines)

### Prerequisites
- PC and POS machines on same network (e.g., 192.168.1.0/24)
- Python installed on POS machines
- SSH/WinRM access to POS machines (optional)

### Step 1: Start Discovery Server on PC

```bash
cd server
python3 discovery_server.py
```

Note the PC's IP address:
```bash
# On Linux/Mac
ipconfig getifaddr en0

# On Windows
ipconfig
```

Example: PC is at `192.168.1.100`

### Step 2: Deploy to POS Machines

**Option A: Using Deployment Script**

```bash
python3 deploy.py --server-ip 192.168.1.100
```

Follow the prompts to add POS machine IPs.

**Option B: Manual Deployment**

Copy agent to POS machine:

```bash
# Create directory on POS
ssh pos_user@POS_IP 'mkdir -p /tmp/geotag'

# Copy files
scp agent/* pos_user@POS_IP:/tmp/geotag/

# SSH to POS
ssh pos_user@POS_IP
cd /tmp/geotag
pip3 install -r requirements.txt
export DISCOVERY_SERVER_URL=http://192.168.1.100:8080
python3 pos_agent.py &
```

### Step 3: View Results

Open browser on PC:
```
http://192.168.1.100:8080
```

See all POS machines with their GPS locations!

---

## 📋 Quick Reference

### Start Discovery Server
```bash
cd server && python3 discovery_server.py
```

### Run Agent
```bash
cd agent
export DISCOVERY_SERVER_URL=http://PC_IP:8080
python3 pos_agent.py
```

### View Console
```
http://localhost:8080
```

### Check Agent Status
```bash
# View logs
tail -f agent/logs/pos_agent.log

# Check if running
ps aux | grep pos_agent
```

---

## ⚡ One-Liner Test

Want to test everything quickly?

**Terminal 1** (Server):
```bash
cd server && python3 discovery_server.py
```

**Terminal 2** (Agent):
```bash
cd agent && DISCOVERY_SERVER_URL=http://localhost:8080 python3 pos_agent.py
```

**Browser**: http://localhost:8080

Done! You should see your device on the console.

---

## 🐛 Troubleshooting

### "Cannot connect to discovery server"
- Check server is running: `curl http://localhost:8080/api/stats`
- Check DISCOVERY_SERVER_URL is correct
- Check firewall isn't blocking port 8080

### "No GPS hardware available"
- This is fine! Agent uses IP geolocation or demo coordinates
- Check logs to see which source is used

### Agent shows "offline"
- Server marks devices offline after 2 minutes of no updates
- Restart agent to come back online

### Dependencies Missing
```bash
pip install -r requirements.txt
```

---

## 🎬 Demo Script

For a professional demo:

1. **Setup** (2 minutes)
   ```bash
   pip install -r requirements.txt
   ```

2. **Start Server** (10 seconds)
   ```bash
   cd server && python3 discovery_server.py
   ```

3. **Simulate 3 POS Machines** (30 seconds)
   ```bash
   # Terminal 1
   cd agent && DISCOVERY_SERVER_URL=http://localhost:8080 python3 pos_agent.py
   
   # Terminal 2
   cd agent && DISCOVERY_SERVER_URL=http://localhost:8080 python3 pos_agent.py
   
   # Terminal 3
   cd agent && DISCOVERY_SERVER_URL=http://localhost:8080 python3 pos_agent.py
   ```

4. **Show Console** (1 minute)
   - Open http://localhost:8080
   - Point out GPS coordinates
   - Show online/offline status
   - Wait for updates (auto-refreshes every 5s)

5. **Show Offline Detection** (30 seconds)
   - Kill one agent (Ctrl+C in terminal)
   - Wait 2 minutes
   - Show it turns offline in console

**Total Demo Time: ~5 minutes**

---

## ✅ Success Criteria

You know it's working when:
- ✓ Console shows devices
- ✓ GPS coordinates are displayed
- ✓ Status shows "online" (green badge)
- ✓ Coordinates update in real-time
- ✓ Statistics show correct device count

---

**Ready for demo! 🎉**

