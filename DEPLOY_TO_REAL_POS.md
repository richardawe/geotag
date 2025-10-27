# Deploy GeoTag to Real POS Machine on WiFi

## 🎯 Quick Method (Recommended)

### Step 1: Find Your POS on the Network

```bash
# Run network scanner
python3 find_pos.py --scan
```

This will list all devices on your WiFi network that are reachable.

Example output:
```
✅ Found devices on network:
============================================================
✓ 192.168.1.1      OS: linux     Access: ssh
✓ 192.168.1.100    OS: linux     Access: ssh
✓ 192.168.1.101    OS: linux     Access: ssh
```

**Note**: Your POS machine will show up with an IP address like `192.168.1.XXX`

---

### Step 2: Find Your PC's IP

On your PC:
```bash
# Get your IP address
ifconfig | grep "inet " | grep -v 127.0.0.1
```

Or:
```bash
# On Mac
ipconfig getifaddr en0

# On Linux  
hostname -I
```

Example: Your PC is at `192.168.1.100`

---

### Step 3: Start the Discovery Server on Your PC

```bash
cd server
python3 discovery_server.py
```

Keep this running!

---

### Step 4: Copy Agent to POS Machine

**Option A: Using SCP (if you have SSH access)**

On your PC:
```bash
scp -r agent/ pos_user@POS_IP:/tmp/geotag/
```

Replace:
- `pos_user` with your POS username
- `POS_IP` with the IP from Step 1 (e.g., `192.168.1.101`)

**Option B: Manual Copy**

1. ZIP the agent folder on your PC
2. Transfer via USB/flash drive to POS
3. Extract to `/tmp/geotag/` on POS

---

### Step 5: Install Agent on POS Machine

SSH to your POS machine:
```bash
ssh pos_user@POS_IP
```

Then on the POS machine:
```bash
cd /tmp/geotag
pip3 install -r requirements.txt
export DISCOVERY_SERVER_URL=http://YOUR_PC_IP:8080
python3 pos_agent.py &
```

Replace `YOUR_PC_IP` with your PC's IP from Step 2.

Example:
```bash
export DISCOVERY_SERVER_URL=http://192.168.1.100:8080
python3 pos_agent.py &
```

---

### Step 6: Verify on Console

Open browser on your PC:
```
http://localhost:8080
```

**You should see your POS machine with GPS coordinates!** 🎉

---

## 🛠️ Alternative: Automated Deployment

### If you have SSH credentials:

```bash
# Install paramiko first
pip install paramiko

# Deploy automatically
python3 deploy_to_pos.py --ip POS_IP --user pos_user --password YOUR_PASSWORD
```

This will:
1. Copy agent files to POS
2. Install dependencies
3. Start the agent
4. Show you the POS in console

---

## 🔍 Step-by-Step Example

Let's say:
- Your PC IP: `192.168.1.100`
- POS IP: `192.168.1.101`
- POS Username: `pos`

### On Your PC:

```bash
# Terminal 1: Start server
cd server
python3 discovery_server.py
```

```bash
# Terminal 2: Find the POS
python3 find_pos.py --scan

# Output shows:
# ✓ 192.168.1.101    OS: linux     Access: ssh
```

```bash
# Terminal 3: Copy files to POS
scp -r agent/ pos@192.168.1.101:/tmp/geotag/
```

### On the POS Machine (SSH):

```bash
ssh pos@192.168.1.101

# Now on POS:
cd /tmp/geotag
pip3 install -r requirements.txt
export DISCOVERY_SERVER_URL=http://192.168.1.100:8080
python3 pos_agent.py &
```

### Back on Your PC:

Open browser: `http://localhost:8080`

**You'll see the POS device!** ✅

---

## 🎯 What You'll See

In the console:
- ✅ Device hostname (e.g., "pos-001")
- ✅ IP address: 192.168.1.101
- ✅ GPS coordinates (latitude, longitude)
- ✅ Status: ONLINE (green badge)
- ✅ Last seen: "30s ago"

And it updates every 30 seconds automatically!

---

## 💡 Tips

### If You Can't SSH to POS:

1. **Use USB transfer:**
   - Copy `agent/` folder to USB
   - Plug into POS machine
   - Copy to `/tmp/geotag/`

2. **Use SMB/FTP:**
   - Mount POS share on your PC
   - Copy files directly

3. **Manual install:**
   - Get files on POS any way you can
   - Run the install commands above

### Troubleshooting:

**Can't find POS on network:**
```bash
# Try specific IP
python3 find_pos.py --ip 192.168.1.101
```

**Agent not appearing in console:**
- Check agent is running: `ps aux | grep pos_agent`
- Check logs: `tail -f agent/logs/pos_agent.log`
- Verify DISCOVERY_SERVER_URL is correct

**Can't connect to POS:**
- Check firewall settings
- Try ping: `ping POS_IP`
- Check WiFi network (must be same network)

---

## ✅ Success Checklist

- [ ] POS found on network (using `find_pos.py`)
- [ ] Server running on your PC
- [ ] Agent files copied to POS
- [ ] Agent running on POS machine
- [ ] POS appears in console at http://localhost:8080
- [ ] GPS coordinates showing
- [ ] Status shows "online"

---

## 🚀 Quick Reference Commands

### On Your PC:
```bash
# Find POS
python3 find_pos.py --scan

# Get your IP
ifconfig | grep "inet " | grep -v 127.0.0.1

# Start server
cd server && python3 discovery_server.py

# Copy to POS
scp -r agent/ pos@POS_IP:/tmp/geotag/
```

### On POS Machine:
```bash
# Install
cd /tmp/geotag
pip3 install -r requirements.txt

# Set server URL (use YOUR PC's IP!)
export DISCOVERY_SERVER_URL=http://PC_IP:8080

# Run
python3 pos_agent.py &
```

---

## 🎉 That's It!

Your POS machine is now tracked with real-time GPS location on your discovery console!

