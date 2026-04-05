from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from db import Base
import enum

class AlertLevel(str, enum.Enum):
    critical = "critical"
    warning = "warning"
    info = "info"
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"

class Animal(Base):
    __tablename__ = "animals"

    id = Column(Integer, primary_key=True, index=True)
    tag = Column(String(100), unique=True, index=True)
    name = Column(String(255))
    species = Column(String(100))
    breed = Column(String(100), nullable=True)
    age = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    telemetry = relationship("Telemetry", back_populates="animal", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="animal", cascade="all, delete-orphan")

class Telemetry(Base):
    __tablename__ = "telemetry"

    id = Column(Integer, primary_key=True, index=True)
    animal_id = Column(Integer, ForeignKey("animals.id"), index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    temperature_c = Column(Float)
    heart_rate = Column(Float)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    battery_pct = Column(Float)
    device_id = Column(String(100), nullable=True)

    animal = relationship("Animal", back_populates="telemetry")
    alert = relationship("Alert", back_populates="telemetry", uselist=False)

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    animal_id = Column(Integer, ForeignKey("animals.id"), index=True)
    telemetry_id = Column(Integer, ForeignKey("telemetry.id"), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    level = Column(SQLEnum(AlertLevel), default=AlertLevel.info)
    message = Column(String(500))

    animal = relationship("Animal", back_populates="alerts")
    telemetry = relationship("Telemetry", back_populates="alert")
