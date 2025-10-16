import asyncio
import platform
import subprocess
import re
from typing import List, Dict
from datetime import datetime

# Check if running on Windows, Linux, or Mac
OS_TYPE = platform.system()


async def scan_wifi_devices() -> List[Dict]:
    """
    Scan for nearby WiFi devices and return their details
    Returns list of device dictionaries with MAC, SSID, RSSI, channel, etc.
    """
    if OS_TYPE == "Windows":
        return await scan_wifi_windows()
    elif OS_TYPE == "Linux":
        return await scan_wifi_linux()
    elif OS_TYPE == "Darwin":  # macOS
        return await scan_wifi_macos()
    else:
        print(f"⚠️ Unsupported OS: {OS_TYPE}")
        return []


async def scan_wifi_windows() -> List[Dict]:
    """Scan WiFi on Windows using netsh"""
    devices = []
    
    try:
        # Run netsh command to show networks
        result = subprocess.run(
            ["netsh", "wlan", "show", "networks", "mode=bssid"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        output = result.stdout
        
        # Parse the output
        current_ssid = None
        current_bssid = None
        current_signal = None
        current_channel = None
        
        for line in output.split('\n'):
            line = line.strip()
            
            if line.startswith("SSID"):
                ssid_match = re.search(r'SSID\s+\d+\s*:\s*(.+)', line)
                if ssid_match:
                    current_ssid = ssid_match.group(1).strip()
            
            elif "BSSID" in line:
                bssid_match = re.search(r'BSSID\s+\d+\s*:\s*([0-9a-fA-F:]+)', line)
                if bssid_match:
                    current_bssid = bssid_match.group(1).strip()
            
            elif "Signal" in line:
                signal_match = re.search(r'Signal\s*:\s*(\d+)%', line)
                if signal_match:
                    # Convert percentage to approximate dBm
                    signal_percent = int(signal_match.group(1))
                    current_signal = -100 + (signal_percent / 2)
            
            elif "Channel" in line:
                channel_match = re.search(r'Channel\s*:\s*(\d+)', line)
                if channel_match:
                    current_channel = int(channel_match.group(1))
            
            # When we have all info, add device
            if current_ssid and current_bssid and current_signal is not None:
                devices.append({
                    "mac_address": current_bssid,
                    "device_type": "wifi",
                    "ssid": current_ssid if current_ssid else "Hidden Network",
                    "rssi": current_signal,
                    "channel": current_channel,
                    "frequency": calculate_frequency(current_channel) if current_channel else None,
                    "vendor": get_vendor_from_mac(current_bssid),
                    "first_seen": datetime.utcnow(),
                    "last_seen": datetime.utcnow()
                })
                
                # Reset for next device
                current_bssid = None
                current_signal = None
                current_channel = None
    
    except subprocess.TimeoutExpired:
        print("⚠️ WiFi scan timed out")
    except Exception as e:
        print(f"❌ WiFi scan error (Windows): {e}")
    
    return devices


async def scan_wifi_linux() -> List[Dict]:
    """Scan WiFi on Linux using iwlist or nmcli"""
    devices = []
    
    try:
        # Try nmcli first (more common and doesn't need root)
        result = subprocess.run(
            ["nmcli", "-f", "BSSID,SSID,CHAN,SIGNAL", "dev", "wifi", "list"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        output = result.stdout
        lines = output.split('\n')[1:]  # Skip header
        
        for line in lines:
            if not line.strip():
                continue
            
            parts = line.split()
            if len(parts) >= 4:
                bssid = parts[0]
                ssid = parts[1] if parts[1] != "--" else "Hidden Network"
                channel = int(parts[-2]) if parts[-2].isdigit() else None
                signal = int(parts[-1]) if parts[-1].lstrip('-').isdigit() else -100
                
                devices.append({
                    "mac_address": bssid,
                    "device_type": "wifi",
                    "ssid": ssid,
                    "rssi": signal,
                    "channel": channel,
                    "frequency": calculate_frequency(channel) if channel else None,
                    "vendor": get_vendor_from_mac(bssid),
                    "first_seen": datetime.utcnow(),
                    "last_seen": datetime.utcnow()
                })
    
    except FileNotFoundError:
        print("⚠️ nmcli not found. Install network-manager or run as root with iwlist")
    except Exception as e:
        print(f"❌ WiFi scan error (Linux): {e}")
    
    return devices


async def scan_wifi_macos() -> List[Dict]:
    """Scan WiFi on macOS using airport utility"""
    devices = []
    
    try:
        # Run airport scan
        result = subprocess.run(
            ["/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport", "-s"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        output = result.stdout
        lines = output.split('\n')[1:]  # Skip header
        
        for line in lines:
            if not line.strip():
                continue
            
            parts = line.split()
            if len(parts) >= 3:
                ssid = parts[0]
                bssid = parts[1]
                rssi = int(parts[2]) if parts[2].lstrip('-').isdigit() else -100
                channel_info = parts[3] if len(parts) > 3 else None
                
                # Extract channel number
                channel = None
                if channel_info:
                    channel_match = re.search(r'(\d+)', channel_info)
                    if channel_match:
                        channel = int(channel_match.group(1))
                
                devices.append({
                    "mac_address": bssid,
                    "device_type": "wifi",
                    "ssid": ssid,
                    "rssi": rssi,
                    "channel": channel,
                    "frequency": calculate_frequency(channel) if channel else None,
                    "vendor": get_vendor_from_mac(bssid),
                    "first_seen": datetime.utcnow(),
                    "last_seen": datetime.utcnow()
                })
    
    except Exception as e:
        print(f"❌ WiFi scan error (macOS): {e}")
    
    return devices


def calculate_frequency(channel: int) -> float:
    """
    Calculate frequency in MHz from WiFi channel number
    """
    if channel >= 1 and channel <= 13:
        # 2.4 GHz band
        return 2407 + (channel * 5)
    elif channel == 14:
        return 2484
    elif channel >= 36 and channel <= 165:
        # 5 GHz band
        return 5000 + (channel * 5)
    else:
        return None


def get_vendor_from_mac(mac_address: str) -> str:
    """
    Get vendor name from MAC address (OUI lookup)
    For now returns a placeholder - can integrate with mac-vendor-lookup library
    """
    try:
        # Simple OUI prefix matching (add more as needed)
        oui_database = {
            "00:00:5E": "IANA",
            "00:50:56": "VMware",
            "08:00:27": "VirtualBox",
            "00:1B:44": "Cisco",
            "D8:9E:F3": "TP-Link",
            "B8:27:EB": "Raspberry Pi",
            "DC:A6:32": "Raspberry Pi",
        }
        
        # Extract first 3 octets
        oui = ':'.join(mac_address.split(':')[:3]).upper()
        
        return oui_database.get(oui, "Unknown Vendor")
    
    except:
        return "Unknown"


# Simulation mode for testing without actual WiFi hardware
async def scan_wifi_simulated() -> List[Dict]:
    """
    Simulated WiFi scan for testing purposes
    Returns fake devices for development
    """
    import random
    
    simulated_devices = [
        {
            "mac_address": "AA:BB:CC:DD:EE:01",
            "device_type": "wifi",
            "ssid": "HomeNetwork_5G",
            "rssi": random.uniform(-70, -30),
            "channel": 36,
            "frequency": 5180.0,
            "vendor": "TP-Link",
            "first_seen": datetime.utcnow(),
            "last_seen": datetime.utcnow()
        },
        {
            "mac_address": "AA:BB:CC:DD:EE:02",
            "device_type": "wifi",
            "ssid": "CoffeeShop_WiFi",
            "rssi": random.uniform(-80, -50),
            "channel": 6,
            "frequency": 2437.0,
            "vendor": "Cisco",
            "first_seen": datetime.utcnow(),
            "last_seen": datetime.utcnow()
        },
        {
            "mac_address": "AA:BB:CC:DD:EE:03",
            "device_type": "wifi",
            "ssid": "OfficeWiFi",
            "rssi": random.uniform(-75, -45),
            "channel": 11,
            "frequency": 2462.0,
            "vendor": "Netgear",
            "first_seen": datetime.utcnow(),
            "last_seen": datetime.utcnow()
        }
    ]
    
    return simulated_devices