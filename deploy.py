#!/usr/bin/env python3
"""
GeoTag Deployment Script
Deploys POS agent to POS machines on the network
"""

import os
import sys
import argparse
import subprocess
import socket
import platform
from concurrent.futures import ThreadPoolExecutor, as_completed
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class POSDeployer:
    """Deploy GeoTag agent to POS machines"""
    
    def __init__(self, discovery_server_ip, network_range=None):
        self.discovery_server_ip = discovery_server_ip
        self.network_range = network_range
        self.discovered_machines = []
        
    def discover_machines(self):
        """Scan network for potential POS machines"""
        logger.info("Scanning network for POS machines...")
        
        if self.network_range is None:
            # Auto-detect network range
            local_ip = self.get_local_ip()
            subnet = '.'.join(local_ip.split('.')[:-1]) + '.0/24'
            self.network_range = subnet
        
        logger.info(f"Scanning network: {self.network_range}")
        
        # Simple network scan (for demo, accept user input)
        print("\n=== POS Machine Discovery ===")
        print(f"Your IP: {self.get_local_ip()}")
        print(f"Discovery Server: http://{self.discovery_server_ip}:8080")
        print("\nEnter POS machine IP addresses (one per line, press Enter when done):")
        
        machines = []
        while True:
            ip = input("POS IP (or Enter to finish): ").strip()
            if not ip:
                break
            
            if self.is_valid_ip(ip) and self.is_reachable(ip):
                machines.append(ip)
                print(f"✓ Added {ip}")
            else:
                print(f"✗ Cannot reach {ip}")
        
        self.discovered_machines = machines
        return machines
    
    def get_local_ip(self):
        """Get local IP address"""
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except:
            return "127.0.0.1"
    
    def is_valid_ip(self, ip):
        """Check if IP address is valid"""
        try:
            socket.inet_aton(ip)
            return True
        except:
            return False
    
    def is_reachable(self, ip):
        """Check if host is reachable (port 22 or 5985)"""
        try:
            # Try SSH (Linux/Mac)
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((ip, 22))
            sock.close()
            if result == 0:
                return True
            
            # Try WinRM (Windows)
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((ip, 5985))
            sock.close()
            if result == 0:
                return True
            
            return False
        except:
            return False
    
    def deploy_to_machine(self, pos_ip):
        """Deploy agent to a single POS machine"""
        try:
            logger.info(f"Deploying to {pos_ip}...")
            
            # Create deployment package
            deployment_dir = self.create_deployment_package(pos_ip)
            
            # For demo purposes, we'll provide simple copy-paste instructions
            print(f"\n=== Deployment Instructions for {pos_ip} ===")
            print(f"1. Copy the agent directory to the POS machine")
            print(f"2. SSH/WinRM to: {pos_ip}")
            print(f"3. Run these commands on the POS machine:")
            print()
            print(f"   cd /tmp/geotag  # or C:\\temp\\geotag on Windows")
            print(f"   pip install -r requirements.txt")
            print(f"   export DISCOVERY_SERVER_URL=http://{self.discovery_server_ip}:8080")
            print(f"   python3 pos_agent.py")
            print()
            print(f"   OR make it a service:")
            print(f"   sudo python3 pos_agent.py &")
            print()
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to deploy to {pos_ip}: {e}")
            return False
    
    def create_deployment_package(self, pos_ip):
        """Create deployment package for POS machine"""
        import shutil
        
        deployment_dir = f"deployments/{pos_ip}"
        os.makedirs(deployment_dir, exist_ok=True)
        
        # Copy agent files
        agent_files = ['agent/pos_agent.py', 'agent/gps_reader.py']
        for file in agent_files:
            if os.path.exists(file):
                shutil.copy(file, f"{deployment_dir}/")
        
        # Create requirements.txt
        with open(f"{deployment_dir}/requirements.txt", 'w') as f:
            f.write("""requests
pyserial
geocoder
pynmea2
""")
        
        # Create installer script
        installer_content = f"""#!/bin/bash
# GeoTag POS Agent Installer

echo "Installing GeoTag POS Agent..."

# Install dependencies
pip3 install -r requirements.txt

# Set environment variable
export DISCOVERY_SERVER_URL=http://{self.discovery_server_ip}:8080
echo "export DISCOVERY_SERVER_URL=http://{self.discovery_server_ip}:8080" >> ~/.bashrc

# Run agent in background
nohup python3 pos_agent.py > agent.log 2>&1 &

echo "Agent installed and running!"
echo "Check agent.log for status"
"""
        
        with open(f"{deployment_dir}/install.sh", 'w') as f:
            f.write(installer_content)
        os.chmod(f"{deployment_dir}/install.sh", 0o755)
        
        return deployment_dir
    
    def deploy_all(self):
        """Deploy to all discovered machines"""
        machines = self.discover_machines()
        
        if not machines:
            logger.warning("No machines to deploy to")
            return
        
        print(f"\n=== Deploying to {len(machines)} machines ===")
        
        for pos_ip in machines:
            self.deploy_to_machine(pos_ip)
        
        print("\n=== Deployment Summary ===")
        print(f"Discovery Server: http://{self.discovery_server_ip}:8080")
        print(f"Web Console: http://{self.discovery_server_ip}:8080")
        print(f"\n✓ Deployed to {len(machines)} POS machines")
        print(f"✓ Deployment packages created in deployments/ directory")
        print(f"\nNext steps:")
        print(f"1. Copy deployment packages to POS machines")
        print(f"2. Run install.sh on each POS machine")
        print(f"3. View console at http://{self.discovery_server_ip}:8080")


def main():
    parser = argparse.ArgumentParser(description='Deploy GeoTag POS Agent')
    parser.add_argument('--server-ip', default=None, help='Discovery server IP address')
    parser.add_argument('--network', default=None, help='Network range to scan (e.g., 192.168.1.0/24)')
    parser.add_argument('--help-install', action='store_true', help='Show installation instructions')
    
    args = parser.parse_args()
    
    if args.help_install:
        print("=== Manual Installation Instructions ===")
        print()
        print("For Linux POS machines:")
        print("1. Copy agent files to POS machine")
        print("2. Install Python dependencies: pip3 install -r requirements.txt")
        print("3. Set environment: export DISCOVERY_SERVER_URL=http://PC_IP:8080")
        print("4. Run: python3 pos_agent.py")
        print()
        print("For Windows POS machines:")
        print("1. Copy agent files to C:\\geotag")
        print("2. Install Python dependencies: pip install -r requirements.txt")
        print("3. Set environment: set DISCOVERY_SERVER_URL=http://PC_IP:8080")
        print("4. Run: python pos_agent.py")
        print()
        return
    
    # Get local IP if not provided
    if args.server_ip is None:
        deployer = POSDeployer(None, args.network)
        local_ip = deployer.get_local_ip()
        discovery_server_ip = local_ip
    else:
        discovery_server_ip = args.server_ip
    
    deployer = POSDeployer(discovery_server_ip, args.network)
    deployer.deploy_all()


if __name__ == '__main__':
    main()

