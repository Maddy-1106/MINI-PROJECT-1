from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class TelemetryCreate(BaseModel):
    animal_id: int
    temperature_c: float
    heart_rate: float
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    battery_pct: float
    device_id: Optional[str] = None

class TelemetryResponse(BaseModel):
    id: int
    animal_id: int
    timestamp: datetime
    temperature_c: float
    heart_rate: float
    latitude: Optional[float]
    longitude: Optional[float]
    battery_pct: float
    device_id: Optional[str]

    class Config:
        from_attributes = True

class AnimalCreate(BaseModel):
    tag: str
    name: str
    species: str
    breed: Optional[str] = None
    age: Optional[int] = None

class AnimalResponse(BaseModel):
    id: int
    tag: str
    name: str
    species: str
    breed: Optional[str]
    age: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True

class AlertResponse(BaseModel):
    id: int
    animal_id: int
    timestamp: datetime
    level: str
    message: str
    telemetry_id: Optional[int]

    class Config:
        from_attributes = True

class ControlCommand(BaseModel):
    animal_id: int
    command: str  # e.g., "medicate", "isolate", "check"
    parameters: Optional[dict] = None
