from sqlalchemy import Column, Integer, String, Float, DateTime, JSON, Text
from datetime import datetime
from .database import Base

class Device(Base):
    """Table to store detected wireless devices"""
    __tablename__ = "devices"
    
    id = Column(Integer, primary_key=True, index=True)
    mac_address = Column(String(17), unique=True, index=True)
    device_type = Column(String(20))  # 'wifi' or 'bluetooth'
    ssid = Column(String(100), nullable=True)
    rssi = Column(Float)  # Signal strength
    channel = Column(Integer, nullable=True)
    frequency = Column(Float, nullable=True)  # MHz
    vendor = Column(String(100), nullable=True)
    device_name = Column(String(100), nullable=True)
    first_seen = Column(DateTime, default=datetime.utcnow)
    last_seen = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Device {self.mac_address} - {self.device_type}>"


class RSSIHistory(Base):
    """Table to store RSSI history for signal analysis"""
    __tablename__ = "rssi_history"
    
    id = Column(Integer, primary_key=True, index=True)
    device_mac = Column(String(17), index=True)
    rssi = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)
    channel = Column(Integer, nullable=True)
    
    def __repr__(self):
        return f"<RSSI {self.device_mac} - {self.rssi}dBm>"


class SimulationSession(Base):
    """Table to store transceiver simulation sessions"""
    __tablename__ = "simulation_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    session_name = Column(String(100), nullable=True)
    device_mac = Column(String(17), nullable=True)
    
    # Simulation parameters
    modulation_type = Column(String(20))  # 'AM' or 'FM'
    carrier_freq = Column(Float)  # MHz
    bandwidth = Column(Float)  # MHz
    snr = Column(Float)  # dB
    noise_level = Column(Float)
    
    # Results
    ber = Column(Float, nullable=True)  # Bit Error Rate
    calculated_snr = Column(Float, nullable=True)
    
    # Additional data
    parameters = Column(JSON)  # Store all config as JSON
    signal_source = Column(String(50))  # 'real_signal', 'audio', 'synthetic'
    audio_file = Column(String(255), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    duration = Column(Float, nullable=True)  # seconds
    
    def __repr__(self):
        return f"<Simulation {self.id} - {self.modulation_type}>"


class ExportLog(Base):
    """Table to track exported reports"""
    __tablename__ = "export_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    export_type = Column(String(20))  # 'pdf', 'csv'
    simulation_id = Column(Integer, nullable=True)
    file_path = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Export {self.export_type} - {self.created_at}>"