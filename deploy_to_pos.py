#!/usr/bin/env python3
"""
Deploy GeoTag agent to a specific POS machine
"""

import os
import sys
import argparse
import subprocess
import platform
import socket
try:
    import paramiko
except ImportError:
    paramiko = None
from pathlib import Path


def detect_remote_os(ip, username):
    """Detect OS on remote machine"""
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(ip, username=username, timeout=5)
        
        stdin, stdout, stderr = ssh.exec_command('uname -s')
        result = stdout.read().decode().strip()
        
        if 'Linux' in result:
            return 'linux'
        elif 'Darwin' in result:
            return 'macos'
        else:
            return 'unknown'
    except:
        return 'unknown'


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


def deploy_via_scp(ip, username, password=None, key_file=None):
    """Deploy agent files via SCP"""
    
    if paramiko is None:
        print("⚠️  paramiko not installed. Using manual method.")
        return False
    
    print(f"\n📦 Deploying agent to {ip}...")
    
    # Files to copy
    agent_files = [
        'agent/pos_agent.py',
        'agent/gps_reader.py',
        'agent/requirements.txt'
    ]
    
    target_dir = '/tmp/geotag'
    
    try:
        # Create SSH client
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        if key_file:
            # Use SSH key
            ssh.connect(ip, username=username, key_filename=key_file)
        else:
            # Use password
            ssh.connect(ip, username=username, password=password)
        
        # Create directory
        print(f"Creating directory: {target_dir}")
        ssh.exec_command(f'mkdir -p {target_dir}')
        
        # Copy files
        sftp = ssh.open_sftp()
        for file in agent_files:
            if os.path.exists(file):
                filename = os.path.basename(file)
                print(f"  Copying {filename}...")
                sftp.put(file, f'{target_dir}/{filename}')
        
        sftp.close()
        
        # Create install script
        install_script = f"""#!/bin/bash
cd {target_dir}
pip3 install -r requirements.txt 2>&1
"""
        
        print("\n✅ Files deployed!")
        print(f"\n📋 Manual installation steps:")
        print(f"   1. SSH to the POS: ssh {username}@{ip}")
        print(f"   2. Run:")
        print(f"      cd {target_dir}")
        print(f"      pip3 install -r requirements.txt")
        print(f"      export DISCOVERY_SERVER_URL=http://YOUR_PC_IP:8080")
        print(f"      python3 pos_agent.py &")
        
        ssh.close()
        return True
        
    except Exception as e:
        print(f"❌ Deployment failed: {e}")
        print("\n💡 Try manual deployment:")
        return False


def deploy_via_manual(ip, username):
    """Provide manual deployment instructions"""
    
    local_ip = get_local_ip()
    
    print(f"\n📋 Manual Deployment Instructions for {ip}")
    print("=" * 60)
    
    print("\nStep 1: Copy agent files to POS machine")
    print(f"  On your machine, run:")
    print(f"    scp -r agent {username}@{ip}:/tmp/")
    
    print("\nStep 2: SSH to POS machine")
    print(f"    ssh {username}@{ip}")
    
    print("\nStep 3: Install and run agent on POS")
    print(f"    cd /tmp/agent")
    print(f"    pip3 install -r requirements.txt")
    print(f"    export DISCOVERY_SERVER_URL=http://{local_ip}:8080")
    print(f"    python3 pos_agent.py &")
    
    print("\nStep 4: Verify on your PC")
    print(f"    Open: http://localhost:8080")
    print(f"    You should see the POS device appear!")
    
    print("\n" + "=" * 60)


def get_local_ip():
    """Get local IP address"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "localhost"


def main():
    import socket
    
    parser = argparse.ArgumentParser(description='Deploy GeoTag agent to POS machine')
    parser.add_argument('--ip', required=True, help='POS machine IP address')
    parser.add_argument('--user', default='pos', help='SSH username (default: pos)')
    parser.add_argument('--password', help='SSH password')
    parser.add_argument('--key', help='SSH key file')
    parser.add_argument('--manual', action='store_true', help='Show manual instructions only')
    
    args = parser.parse_args()
    
    if args.manual:
        deploy_via_manual(args.ip, args.user)
        return
    
    print(f"🚀 Deploying to POS at {args.ip}")
    print("=" * 60)
    
    # Check if reachable
    if not ping_host(args.ip):
        print(f"❌ Cannot reach {args.ip}")
        print("   Trying manual deployment instead...")
        deploy_via_manual(args.ip, args.user)
        return
    
    print(f"✅ {args.ip} is reachable")
    
    # Try automatic deployment
    success = deploy_via_scp(args.ip, args.user, args.password, args.key)
    
    if not success:
        print("\n⚠️  Automatic deployment failed, showing manual steps...")
        deploy_via_manual(args.ip, args.user)


if __name__ == '__main__':
    main()

