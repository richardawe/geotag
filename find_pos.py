#!/usr/bin/env python3
"""
Network Scanner - Find POS machines on WiFi network
"""

import socket
import subprocess
import platform
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed


def ping_host(ip):
    """Ping a host to check if it's alive"""
    try:
        if platform.system() == "Windows":
            cmd = ['ping', '-n', '1', '-w', '1000', ip]
        else:
            cmd = ['ping', '-c', '1', '-W', '1', ip]
        
        result = subprocess.run(cmd, capture_output=True, timeout=2)
        return result.returncode == 0
    except:
        return False


def check_port(ip, port, timeout=1):
    """Check if a port is open"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((ip, port))
        sock.close()
        return result == 0
    except:
        return False


def detect_os(ip):
    """Try to detect OS type of a host"""
    # Check for SSH (Linux/Mac)
    if check_port(ip, 22):
        return 'linux', 'ssh'
    
    # Check for WinRM (Windows)
    if check_port(ip, 5985):
        return 'windows', 'winrm'
    
    # Check for SSH on non-standard port
    for port in [2222, 8022]:
        if check_port(ip, port):
            return 'linux', 'ssh'
    
    return 'unknown', 'unknown'


def get_local_network():
    """Get local network IP range"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except:
        ip = "192.168.1.1"
    finally:
        s.close()
    
    # Extract network prefix
    parts = ip.split('.')
    network = '.'.join(parts[:3])
    return f"{network}.1", f"{network}.254"


def scan_network(network_start=1, network_end=254):
    """Scan local network for devices"""
    print("🔍 Scanning network for devices...")
    print(f"Scanning IPs {network_start}-{network_end}")
    print("This may take a minute...\n")
    
    # Get local IP to determine network
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
    except:
        local_ip = "unknown"
    
    network_base = '.'.join(local_ip.split('.')[:3])
    candidates = []
    
    with ThreadPoolExecutor(max_workers=50) as executor:
        futures = []
        for i in range(network_start, min(network_end + 1, 255)):
            ip = f"{network_base}.{i}"
            futures.append(executor.submit(ping_host, ip))
        
        results = {}
        for i, future in enumerate(futures):
            ip = f"{network_base}.{network_start + i}"
            if future.result():
                os_type, access_method = detect_os(ip)
                candidates.append({
                    'ip': ip,
                    'os': os_type,
                    'access': access_method,
                    'reachable': True
                })
    
    return candidates


def main():
    parser = argparse.ArgumentParser(description='Find POS machines on network')
    parser.add_argument('--scan', action='store_true', help='Scan network for devices')
    parser.add_argument('--ip', type=str, help='Check specific IP address')
    parser.add_argument('--range', type=str, help='IP range (e.g., 192.168.1.1-254)')
    
    args = parser.parse_args()
    
    if args.ip:
        print(f"Checking {args.ip}...")
        if ping_host(args.ip):
            os_type, access = detect_os(args.ip)
            print(f"✓ Found: {args.ip}")
            print(f"  OS: {os_type}")
            print(f"  Access: {access}")
            
            if access in ['ssh', 'winrm']:
                print(f"\n✅ Ready to deploy!")
                print(f"   Run: python3 deploy_to_pos.py --ip {args.ip}")
        else:
            print(f"✗ {args.ip} is not reachable")
    
    else:
        devices = scan_network()
        
        if devices:
            print("\n✅ Found devices on network:")
            print("=" * 60)
            for device in devices:
                status = "✓" if device['reachable'] else "✗"
                print(f"{status} {device['ip']:15} OS: {device['os']:8} Access: {device['access']}")
            
            print("\n" + "=" * 60)
            print(f"\nTotal: {len(devices)} device(s)")
            print("\n💡 To deploy to a device, run:")
            print(f"   python3 deploy_to_pos.py --ip <DEVICE_IP>")
            print("\nOr use the agent directly:")
            print(f"   ssh user@{device['ip']}")
            print(f"   # Then install agent on POS")
        else:
            print("\n❌ No devices found on network")
            print("\n💡 Try specifying IP manually:")
            print("   python3 find_pos.py --ip 192.168.1.100")


if __name__ == '__main__':
    main()

