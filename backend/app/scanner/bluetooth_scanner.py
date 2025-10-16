import asyncio
from typing import List, Dict
from datetime import datetime
import platform

try:
    from bleak import BleakScanner
    BLEAK_AVAILABLE = True
except ImportError:
    BLEAK_AVAILABLE = False
    print("⚠️ Bleak not installed. Bluetooth scanning will use simulation mode")

OS_TYPE = platform.system()


async def scan_bluetooth_devices(duration: int = 5) -> List[Dict]:
    """
    Scan for nearby Bluetooth devices
    
    Args:
        duration: Scan duration in seconds (default 5)
    
    Returns:
        List of device dictionaries with MAC, name, RSSI, etc.
    """
    if not BLEAK_AVAILABLE:
        print("⚠️ Using simulated Bluetooth scan")
        return await scan_bluetooth_simulated()
    
    devices = []
    
    try:
        print(f"🔵 Starting Bluetooth scan for {duration} seconds...")
        
        # Discover devices
        discovered_devices = await BleakScanner.discover(timeout=duration, return_adv=True)
        
        for device_address, (device, advertisement_data) in discovered_devices.items():
            # Extract device information
            device_name = device.name if device.name else "Unknown Device"
            rssi = advertisement_data.rssi if hasattr(advertisement_data, 'rssi') else -100
            
            # Get manufacturer data if available
            manufacturer = "Unknown"
            if hasattr(advertisement_data, 'manufacturer_data') and advertisement_data.manufacturer_data:
                # Get first manufacturer ID
                manufacturer_id = list(advertisement_data.manufacturer_data.keys())[0]
                manufacturer = get_bluetooth_manufacturer(manufacturer_id)
            
            devices.append({
                "mac_address": device.address,
                "device_type": "bluetooth",
                "device_name": device_name,
                "rssi": rssi,
                "vendor": manufacturer,
                "first_seen": datetime.utcnow(),
                "last_seen": datetime.utcnow()
            })
        
        print(f"✅ Found {len(devices)} Bluetooth devices")
    
    except Exception as e:
        print(f"❌ Bluetooth scan error: {e}")
        # Fallback to simulated data on error
        return await scan_bluetooth_simulated()
    
    return devices


async def scan_bluetooth_classic(duration: int = 5) -> List[Dict]:
    """
    Scan for Bluetooth Classic devices (not BLE)
    This requires different approach per OS
    """
    devices = []
    
    if OS_TYPE == "Linux":
        try:
            import subprocess
            
            # Use hcitool to scan (requires bluez)
            result = subprocess.run(
                ["hcitool", "scan"],
                capture_output=True,
                text=True,
                timeout=duration + 2
            )
            
            output = result.stdout
            lines = output.split('\n')[1:]  # Skip header
            
            for line in lines:
                if not line.strip():
                    continue
                
                parts = line.strip().split(maxsplit=1)
                if len(parts) >= 2:
                    mac_address = parts[0]
                    device_name = parts[1]
                    
                    devices.append({
                        "mac_address": mac_address,
                        "device_type": "bluetooth",
                        "device_name": device_name,
                        "rssi": -70,  # hcitool doesn't provide RSSI
                        "vendor": "Unknown",
                        "first_seen": datetime.utcnow(),
                        "last_seen": datetime.utcnow()
                    })
        
        except FileNotFoundError:
            print("⚠️ hcitool not found. Install bluez-tools")
        except Exception as e:
            print(f"❌ Bluetooth Classic scan error: {e}")
    
    elif OS_TYPE == "Windows":
        print("ℹ️ Bluetooth Classic scanning on Windows requires special libraries")
        # Windows Bluetooth scanning requires PyBluez or windows-specific APIs
    
    elif OS_TYPE == "Darwin":
        print("ℹ️ Bluetooth Classic scanning on macOS is limited")
    
    return devices


def get_bluetooth_manufacturer(manufacturer_id: int) -> str:
    """
    Get manufacturer name from Bluetooth Company Identifier
    
    Args:
        manufacturer_id: Company identifier code
    
    Returns:
        Manufacturer name
    """
    # Bluetooth SIG Company Identifiers (partial list)
    manufacturers = {
        0x004C: "Apple Inc.",
        0x0006: "Microsoft",
        0x00E0: "Google",
        0x0075: "Samsung Electronics",
        0x0087: "Garmin International",
        0x001D: "Qualcomm",
        0x000F: "Broadcom",
        0x0001: "Nokia",
        0x000A: "Qualcomm Technologies",
        0x0131: "Bose Corporation",
        0x02E5: "Fitbit Inc.",
        0x029F: "GoPro Inc.",
        0x0157: "Huawei Technologies",
        0x0171: "Xiaomi Inc.",
        0x0059: "Sony Corporation",
        0x0220: "OnePlus Technology",
    }
    
    return manufacturers.get(manufacturer_id, f"Unknown (0x{manufacturer_id:04X})")


async def scan_bluetooth_simulated() -> List[Dict]:
    """
    Simulated Bluetooth scan for testing purposes
    Returns fake devices for development
    """
    import random
    
    simulated_devices = [
        {
            "mac_address": "11:22:33:44:55:01",
            "device_type": "bluetooth",
            "device_name": "iPhone 13",
            "rssi": random.uniform(-80, -40),
            "vendor": "Apple Inc.",
            "first_seen": datetime.utcnow(),
            "last_seen": datetime.utcnow()
        },
        {
            "mac_address": "11:22:33:44:55:02",
            "device_type": "bluetooth",
            "device_name": "Galaxy Buds",
            "rssi": random.uniform(-75, -45),
            "vendor": "Samsung Electronics",
            "first_seen": datetime.utcnow(),
            "last_seen": datetime.utcnow()
        },
        {
            "mac_address": "11:22:33:44:55:03",
            "device_type": "bluetooth",
            "device_name": "Fitbit Charge 5",
            "rssi": random.uniform(-85, -55),
            "vendor": "Fitbit Inc.",
            "first_seen": datetime.utcnow(),
            "last_seen": datetime.utcnow()
        },
        {
            "mac_address": "11:22:33:44:55:04",
            "device_type": "bluetooth",
            "device_name": "Bose QC45",
            "rssi": random.uniform(-70, -50),
            "vendor": "Bose Corporation",
            "first_seen": datetime.utcnow(),
            "last_seen": datetime.utcnow()
        }
    ]
    
    # Randomly return 1-4 devices
    num_devices = random.randint(1, 4)
    return random.sample(simulated_devices, num_devices)


async def get_bluetooth_device_details(mac_address: str) -> Dict:
    """
    Get detailed information about a specific Bluetooth device
    
    Args:
        mac_address: Device MAC address
    
    Returns:
        Dictionary with detailed device info
    """
    if not BLEAK_AVAILABLE:
        return {
            "mac_address": mac_address,
            "error": "Bleak library not available"
        }
    
    try:
        devices = await BleakScanner.discover(return_adv=True)
        
        for addr, (device, adv_data) in devices.items():
            if addr.lower() == mac_address.lower():
                return {
                    "mac_address": device.address,
                    "name": device.name,
                    "rssi": adv_data.rssi if hasattr(adv_data, 'rssi') else None,
                    "manufacturer_data": dict(adv_data.manufacturer_data) if hasattr(adv_data, 'manufacturer_data') else {},
                    "service_uuids": adv_data.service_uuids if hasattr(adv_data, 'service_uuids') else [],
                    "tx_power": adv_data.tx_power if hasattr(adv_data, 'tx_power') else None
                }
        
        return {
            "mac_address": mac_address,
            "error": "Device not found"
        }
    
    except Exception as e:
        return {
            "mac_address": mac_address,
            "error": str(e)
        }


async def monitor_bluetooth_rssi(mac_address: str, duration: int = 10, interval: float = 1.0) -> List[Dict]:
    """
    Monitor RSSI changes for a specific Bluetooth device over time
    
    Args:
        mac_address: Device MAC address to monitor
        duration: Total monitoring duration in seconds
        interval: Time between RSSI measurements
    
    Returns:
        List of RSSI measurements with timestamps
    """
    measurements = []
    start_time = datetime.utcnow()
    
    print(f"📊 Monitoring RSSI for {mac_address} for {duration} seconds...")
    
    while (datetime.utcnow() - start_time).total_seconds() < duration:
        try:
            devices = await BleakScanner.discover(timeout=interval, return_adv=True)
            
            for addr, (device, adv_data) in devices.items():
                if addr.lower() == mac_address.lower():
                    rssi = adv_data.rssi if hasattr(adv_data, 'rssi') else None
                    
                    if rssi:
                        measurements.append({
                            "timestamp": datetime.utcnow().isoformat(),
                            "rssi": rssi
                        })
                        print(f"  📡 RSSI: {rssi} dBm")
        
        except Exception as e:
            print(f"❌ RSSI monitoring error: {e}")
        
        await asyncio.sleep(interval)
    
    print(f"✅ Collected {len(measurements)} RSSI measurements")
    return measurements