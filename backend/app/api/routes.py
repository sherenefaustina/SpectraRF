from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta
from ..database import get_db
from ..models import Device, RSSIHistory, SimulationSession
from pydantic import BaseModel

router = APIRouter()

# Pydantic schemas for request/response
class DeviceResponse(BaseModel):
    id: int
    mac_address: str
    device_type: str
    ssid: Optional[str]
    rssi: float
    channel: Optional[int]
    vendor: Optional[str]
    last_seen: datetime
    
    class Config:
        from_attributes = True

class SimulationRequest(BaseModel):
    device_mac: Optional[str] = None
    modulation_type: str  # 'AM' or 'FM'
    carrier_freq: float
    bandwidth: float
    snr: float
    signal_source: str  # 'real_signal', 'audio', 'synthetic'
    noise_level: float = 0.1

class SimulationResponse(BaseModel):
    id: int
    modulation_type: str
    carrier_freq: float
    snr: float
    ber: Optional[float]
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============= DEVICE ENDPOINTS =============

@router.get("/devices", response_model=List[DeviceResponse])
async def get_devices(
    device_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all detected devices"""
    query = db.query(Device)
    
    if device_type:
        query = query.filter(Device.device_type == device_type)
    
    devices = query.order_by(Device.last_seen.desc()).all()
    return devices


@router.get("/devices/{mac_address}", response_model=DeviceResponse)
async def get_device(mac_address: str, db: Session = Depends(get_db)):
    """Get specific device details"""
    device = db.query(Device).filter(Device.mac_address == mac_address).first()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    return device


@router.get("/devices/{mac_address}/history")
async def get_device_history(
    mac_address: str,
    hours: int = 24,
    db: Session = Depends(get_db)
):
    """Get RSSI history for a device"""
    since = datetime.utcnow() - timedelta(hours=hours)
    
    history = db.query(RSSIHistory).filter(
        RSSIHistory.device_mac == mac_address,
        RSSIHistory.timestamp >= since
    ).order_by(RSSIHistory.timestamp.asc()).all()
    
    return {
        "mac_address": mac_address,
        "history": [
            {
                "rssi": h.rssi,
                "timestamp": h.timestamp.isoformat(),
                "channel": h.channel
            }
            for h in history
        ]
    }


@router.delete("/devices/{mac_address}")
async def delete_device(mac_address: str, db: Session = Depends(get_db)):
    """Delete a device from database"""
    device = db.query(Device).filter(Device.mac_address == mac_address).first()
    
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    
    # Delete associated history
    db.query(RSSIHistory).filter(RSSIHistory.device_mac == mac_address).delete()
    
    db.delete(device)
    db.commit()
    
    return {"message": "Device deleted successfully"}


# ============= SIMULATION ENDPOINTS =============

@router.post("/simulate", response_model=SimulationResponse)
async def create_simulation(
    simulation: SimulationRequest,
    db: Session = Depends(get_db)
):
    """Create and run a new transceiver simulation"""
    # Create simulation session
    new_session = SimulationSession(
        device_mac=simulation.device_mac,
        modulation_type=simulation.modulation_type,
        carrier_freq=simulation.carrier_freq,
        bandwidth=simulation.bandwidth,
        snr=simulation.snr,
        noise_level=simulation.noise_level,
        signal_source=simulation.signal_source,
        parameters={
            "modulation": simulation.modulation_type,
            "carrier": simulation.carrier_freq,
            "bandwidth": simulation.bandwidth
        }
    )
    
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    
    return new_session


@router.get("/simulations", response_model=List[SimulationResponse])
async def get_simulations(
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get all simulation sessions"""
    simulations = db.query(SimulationSession)\
        .order_by(SimulationSession.created_at.desc())\
        .limit(limit)\
        .all()
    
    return simulations


@router.get("/simulations/{simulation_id}", response_model=SimulationResponse)
async def get_simulation(simulation_id: int, db: Session = Depends(get_db)):
    """Get specific simulation details"""
    simulation = db.query(SimulationSession)\
        .filter(SimulationSession.id == simulation_id)\
        .first()
    
    if not simulation:
        raise HTTPException(status_code=404, detail="Simulation not found")
    
    return simulation


@router.delete("/simulations/{simulation_id}")
async def delete_simulation(simulation_id: int, db: Session = Depends(get_db)):
    """Delete a simulation session"""
    simulation = db.query(SimulationSession)\
        .filter(SimulationSession.id == simulation_id)\
        .first()
    
    if not simulation:
        raise HTTPException(status_code=404, detail="Simulation not found")
    
    db.delete(simulation)
    db.commit()
    
    return {"message": "Simulation deleted successfully"}


# ============= AUDIO UPLOAD ENDPOINT =============

@router.post("/upload-audio")
async def upload_audio(file: UploadFile = File(...)):
    """Upload audio file for transceiver simulation"""
    # Validate file type
    allowed_types = ["audio/wav", "audio/mp3", "audio/mpeg", "audio/x-wav"]
    
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: WAV, MP3"
        )
    
    # Save file
    import os
    upload_dir = "uploads/audio"
    os.makedirs(upload_dir, exist_ok=True)
    
    file_path = os.path.join(upload_dir, file.filename)
    
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)
    
    return {
        "filename": file.filename,
        "path": file_path,
        "size": len(content)
    }


# ============= STATISTICS ENDPOINT =============

@router.get("/stats")
async def get_statistics(db: Session = Depends(get_db)):
    """Get overall statistics"""
    total_devices = db.query(Device).count()
    wifi_devices = db.query(Device).filter(Device.device_type == "wifi").count()
    bt_devices = db.query(Device).filter(Device.device_type == "bluetooth").count()
    total_simulations = db.query(SimulationSession).count()
    
    # Recent activity (last 24 hours)
    since = datetime.utcnow() - timedelta(hours=24)
    recent_devices = db.query(Device).filter(Device.last_seen >= since).count()
    recent_simulations = db.query(SimulationSession)\
        .filter(SimulationSession.created_at >= since).count()
    
    return {
        "total_devices": total_devices,
        "wifi_devices": wifi_devices,
        "bluetooth_devices": bt_devices,
        "total_simulations": total_simulations,
        "recent_devices_24h": recent_devices,
        "recent_simulations_24h": recent_simulations
    }