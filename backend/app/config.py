from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    PROJECT_NAME: str = "SpectraRF"
    VERSION: str = "1.0.0"
    DATABASE_URL: str = "sqlite:///./spectraf.db"
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]
    
    # Scanning Settings
    SCAN_INTERVAL: float = 2.0  # seconds
    MAX_DEVICES: int = 100
    
    # Transceiver Settings
    DEFAULT_CARRIER_FREQ: float = 2400.0  # MHz
    DEFAULT_BANDWIDTH: float = 20.0  # MHz
    DEFAULT_SNR: float = 10.0  # dB
    SAMPLE_RATE: int = 44100  # Hz for audio
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()