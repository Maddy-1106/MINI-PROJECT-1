from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager
import json
from datetime import datetime
import asyncio
from typing import List, Set

from db import Base, engine, get_db
from models import Animal, Telemetry, Alert
from schemas import TelemetryCreate, TelemetryResponse, AnimalResponse, AlertResponse, AnimalCreate
import crud

# Create tables on startup
Base.metadata.create_all(bind=engine)

class ConnectionManager:
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.discard(websocket)

    async def broadcast(self, message: dict):
        """Broadcast a message to all connected clients."""
        disconnected = set()
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                disconnected.add(connection)
        
        for conn in disconnected:
            self.disconnect(conn)

manager = ConnectionManager()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("FastAPI app started")
    yield
    # Shutdown
    print("FastAPI app stopped")

app = FastAPI(title="Livestock Dashboard API", lifespan=lifespan)

# allow cross‑origin access from the dashboard/frontends
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow local file and other origins during development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== ROUTES ====================

@app.get("/")
async def root():
    """Serve the frontend HTML."""
    return FileResponse("frontend/dashboard.html")

@app.get("/api/animals", response_model=List[AnimalResponse])
def list_animals(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Get all animals."""
    animals = crud.get_animals(db, skip=skip, limit=limit)
    return animals

@app.post("/api/animals", response_model=AnimalResponse)
def create_animal(animal: AnimalCreate, db: Session = Depends(get_db)):
    """Create a new animal."""
    existing = crud.get_animal_by_tag(db, animal.tag)
    if existing:
        raise HTTPException(status_code=400, detail="Animal tag already exists")
    return crud.create_animal(db, animal)

@app.get("/api/animals/{animal_id}", response_model=AnimalResponse)
def get_animal(animal_id: int, db: Session = Depends(get_db)):
    """Get a specific animal."""
    animal = crud.get_animal(db, animal_id)
    if not animal:
        raise HTTPException(status_code=404, detail="Animal not found")
    return animal

@app.get("/api/animals/{animal_id}/telemetry", response_model=List[TelemetryResponse])
def get_animal_telemetry(animal_id: int, limit: int = 100, hours: int = 24, db: Session = Depends(get_db)):
    """Get recent telemetry for an animal."""
    animal = crud.get_animal(db, animal_id)
    if not animal:
        raise HTTPException(status_code=404, detail="Animal not found")
    
    if hours:
        telemetry = crud.get_telemetry_range(db, animal_id, hours=hours)
    else:
        telemetry = crud.get_telemetry(db, animal_id, limit=limit)
    
    return telemetry

@app.post("/api/telemetry", response_model=TelemetryResponse)
async def post_telemetry(telemetry: TelemetryCreate, db: Session = Depends(get_db)):
    """Accept telemetry from simulator/devices. Broadcasts to WebSocket clients."""
    animal = crud.get_animal(db, telemetry.animal_id)
    if not animal:
        raise HTTPException(status_code=404, detail="Animal not found")
    
    db_telemetry = crud.create_telemetry(db, telemetry)
    
    # Broadcast to WebSocket clients
    message = {
        "type": "telemetry",
        "data": {
            "id": db_telemetry.id,
            "animal_id": db_telemetry.animal_id,
            "timestamp": db_telemetry.timestamp.isoformat(),
            "temperature_c": db_telemetry.temperature_c,
            "heart_rate": db_telemetry.heart_rate,
            "latitude": db_telemetry.latitude,
            "longitude": db_telemetry.longitude,
            "battery_pct": db_telemetry.battery_pct,
            "device_id": db_telemetry.device_id,
        }
    }
    await manager.broadcast(message)
    
    return db_telemetry

@app.get("/api/alerts", response_model=List[AlertResponse])
def get_alerts(limit: int = 50, db: Session = Depends(get_db)):
    """Get recent alerts."""
    alerts = crud.get_recent_alerts(db, limit=limit)
    return alerts

@app.get("/api/animals/{animal_id}/alerts", response_model=List[AlertResponse])
def get_animal_alerts(animal_id: int, limit: int = 20, db: Session = Depends(get_db)):
    """Get alerts for a specific animal."""
    animal = crud.get_animal(db, animal_id)
    if not animal:
        raise HTTPException(status_code=404, detail="Animal not found")
    
    alerts = crud.get_alerts_for_animal(db, animal_id, limit=limit)
    return alerts

@app.post("/api/control/{animal_id}")
def control_animal(animal_id: int, command: str, db: Session = Depends(get_db)):
    """Send control command to an animal (mock)."""
    animal = crud.get_animal(db, animal_id)
    if not animal:
        raise HTTPException(status_code=404, detail="Animal not found")
    
    # In a real scenario, this would send a command to hardware
    return {"status": "success", "command": command, "animal_id": animal_id}

# ==================== WEBSOCKET ====================

@app.websocket("/ws/telemetry")
async def websocket_telemetry(websocket: WebSocket):
    """WebSocket endpoint for real-time telemetry updates."""
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        print(f"WebSocket error: {e}")
        manager.disconnect(websocket)

# ==================== HEALTH CHECK ====================

@app.get("/api/health")
def health_check():
    """Simple health check."""
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, port=8000)
