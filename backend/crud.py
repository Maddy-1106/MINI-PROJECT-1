from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime, timedelta
from models import Animal, Telemetry, Alert, AlertLevel
from schemas import TelemetryCreate, AnimalCreate

def get_animal(db: Session, animal_id: int):
    return db.query(Animal).filter(Animal.id == animal_id).first()

def get_animal_by_tag(db: Session, tag: str):
    return db.query(Animal).filter(Animal.tag == tag).first()

def get_animals(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Animal).offset(skip).limit(limit).all()

def create_animal(db: Session, animal: AnimalCreate):
    db_animal = Animal(**animal.dict())
    db.add(db_animal)
    db.commit()
    db.refresh(db_animal)
    return db_animal

def get_telemetry(db: Session, animal_id: int, limit: int = 100):
    """Fetch recent telemetry for an animal."""
    return db.query(Telemetry).filter(
        Telemetry.animal_id == animal_id
    ).order_by(desc(Telemetry.timestamp)).limit(limit).all()

def get_telemetry_range(db: Session, animal_id: int, hours: int = 24):
    """Fetch telemetry from the last N hours."""
    cutoff = datetime.utcnow() - timedelta(hours=hours)
    return db.query(Telemetry).filter(
        Telemetry.animal_id == animal_id,
        Telemetry.timestamp >= cutoff
    ).order_by(Telemetry.timestamp).all()

def create_telemetry(db: Session, telemetry: TelemetryCreate):
    """Insert telemetry and check for alerts."""
    db_telemetry = Telemetry(**telemetry.dict())
    db.add(db_telemetry)
    db.flush()  # Get the ID without committing yet

    # Simple alert logic
    alert_level = None
    alert_message = None

    if telemetry.temperature_c > 39.5:
        alert_level = AlertLevel.critical
        alert_message = f"High fever: {telemetry.temperature_c}°C"
    elif telemetry.temperature_c > 39:
        alert_level = AlertLevel.warning
        alert_message = f"Elevated temperature: {telemetry.temperature_c}°C"

    if telemetry.heart_rate > 100:
        if alert_level is None:
            alert_level = AlertLevel.warning
            alert_message = f"High heart rate: {telemetry.heart_rate} bpm"

    if telemetry.battery_pct < 20:
        if alert_level is None:
            alert_level = AlertLevel.info
            alert_message = f"Low battery: {telemetry.battery_pct}%"

    if alert_level:
        db_alert = Alert(
            animal_id=telemetry.animal_id,
            telemetry_id=db_telemetry.id,
            level=alert_level,
            message=alert_message
        )
        db.add(db_alert)

    db.commit()
    db.refresh(db_telemetry)
    return db_telemetry

def get_recent_alerts(db: Session, limit: int = 50):
    return db.query(Alert).order_by(desc(Alert.timestamp)).limit(limit).all()

def get_alerts_for_animal(db: Session, animal_id: int, limit: int = 20):
    return db.query(Alert).filter(
        Alert.animal_id == animal_id
    ).order_by(desc(Alert.timestamp)).limit(limit).all()
