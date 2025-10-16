from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import List
import json
import asyncio

router = APIRouter()

# Store active WebSocket connections
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        print(f"✅ Client connected. Total connections: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        print(f"❌ Client disconnected. Total connections: {len(self.active_connections)}")
    
    async def broadcast(self, message: dict):
        """Send message to all connected clients"""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                print(f"Error sending to client: {e}")
                disconnected.append(connection)
        
        # Remove disconnected clients
        for conn in disconnected:
            if conn in self.active_connections:
                self.active_connections.remove(conn)
    
    async def send_personal(self, message: dict, websocket: WebSocket):
        """Send message to specific client"""
        try:
            await websocket.send_json(message)
        except Exception as e:
            print(f"Error sending personal message: {e}")

manager = ConnectionManager()


@router.websocket("/ws/scan")
async def websocket_scan_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time device scanning updates"""
    await manager.connect(websocket)
    
    try:
        while True:
            # Receive messages from client
            data = await websocket.receive_text()
            message = json.loads(data)
            
            command = message.get("command")
            
            if command == "start_scan":
                # Acknowledge scan start
                await manager.send_personal({
                    "type": "scan_started",
                    "message": "Scanning initiated"
                }, websocket)
                
                # Import scanner here to avoid circular imports
                from ..scanner.wifi_scanner import scan_wifi_devices
                from ..scanner.bluetooth_scanner import scan_bluetooth_devices
                
                # Start scanning in background
                asyncio.create_task(
                    run_continuous_scan(websocket, message.get("scan_type", "both"))
                )
            
            elif command == "stop_scan":
                await manager.send_personal({
                    "type": "scan_stopped",
                    "message": "Scanning stopped"
                }, websocket)
                break
            
            elif command == "ping":
                await manager.send_personal({
                    "type": "pong",
                    "timestamp": message.get("timestamp")
                }, websocket)
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        print("Client disconnected from scan WebSocket")
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(websocket)


@router.websocket("/ws/simulation")
async def websocket_simulation_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time simulation updates"""
    await manager.connect(websocket)
    
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            command = message.get("command")
            
            if command == "run_simulation":
                # Send acknowledgment
                await manager.send_personal({
                    "type": "simulation_started",
                    "simulation_id": message.get("simulation_id")
                }, websocket)
                
                # Run simulation
                from ..transceiver.simulator import run_simulation_task
                asyncio.create_task(
                    run_simulation_task(websocket, message.get("params"))
                )
            
            elif command == "stop_simulation":
                await manager.send_personal({
                    "type": "simulation_stopped"
                }, websocket)
                break
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        print("Client disconnected from simulation WebSocket")
    except Exception as e:
        print(f"WebSocket simulation error: {e}")
        manager.disconnect(websocket)


async def run_continuous_scan(websocket: WebSocket, scan_type: str = "both"):
    """Background task for continuous scanning"""
    from ..scanner.wifi_scanner import scan_wifi_devices
    from ..scanner.bluetooth_scanner import scan_bluetooth_devices
    from ..database import SessionLocal
    from ..models import Device, RSSIHistory
    from datetime import datetime
    
    db = SessionLocal()
    scan_count = 0
    
    try:
        while True:
            scan_count += 1
            devices_found = []
            
            # WiFi scanning
            if scan_type in ["both", "wifi"]:
                try:
                    wifi_devices = await scan_wifi_devices()
                    
                    for device_data in wifi_devices:
                        # Update or create device in database
                        device = db.query(Device).filter(
                            Device.mac_address == device_data["mac_address"]
                        ).first()
                        
                        if device:
                            device.rssi = device_data["rssi"]
                            device.last_seen = datetime.utcnow()
                        else:
                            device = Device(**device_data)
                            db.add(device)
                        
                        # Add RSSI history
                        rssi_record = RSSIHistory(
                            device_mac=device_data["mac_address"],
                            rssi=device_data["rssi"],
                            channel=device_data.get("channel")
                        )
                        db.add(rssi_record)
                        
                        devices_found.append(device_data)
                    
                    db.commit()
                except Exception as e:
                    print(f"WiFi scan error: {e}")
            
            # Bluetooth scanning
            if scan_type in ["both", "bluetooth"]:
                try:
                    bt_devices = await scan_bluetooth_devices()
                    
                    for device_data in bt_devices:
                        device = db.query(Device).filter(
                            Device.mac_address == device_data["mac_address"]
                        ).first()
                        
                        if device:
                            device.rssi = device_data["rssi"]
                            device.last_seen = datetime.utcnow()
                        else:
                            device = Device(**device_data)
                            db.add(device)
                        
                        rssi_record = RSSIHistory(
                            device_mac=device_data["mac_address"],
                            rssi=device_data["rssi"]
                        )
                        db.add(rssi_record)
                        
                        devices_found.append(device_data)
                    
                    db.commit()
                except Exception as e:
                    print(f"Bluetooth scan error: {e}")
            
            # Send update to client
            await manager.send_personal({
                "type": "scan_update",
                "scan_count": scan_count,
                "devices": devices_found,
                "timestamp": datetime.utcnow().isoformat()
            }, websocket)
            
            # Wait before next scan
            await asyncio.sleep(2)
    
    except Exception as e:
        print(f"Continuous scan error: {e}")
    finally:
        db.close()