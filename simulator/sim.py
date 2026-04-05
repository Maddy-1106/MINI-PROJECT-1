import requests
import random
import time
import argparse
from datetime import datetime

# Default backend URL
BACKEND_URL = "http://localhost:8000"

def generate_telemetry(animal_id: int):
    """Generate fake sensor data."""
    return {
        "animal_id": animal_id,
        "temperature_c": round(random.uniform(37.5, 40.5), 2),
        "heart_rate": round(random.uniform(60, 120), 1),
        "latitude": round(random.uniform(-90, 90), 6),
        "longitude": round(random.uniform(-180, 180), 6),
        "battery_pct": round(random.uniform(10, 100), 1),
        "device_id": f"DEVICE-{animal_id:03d}",
    }

def simulate_telemetry(backend_url: str, rate_seconds: int = 5, duration_minutes: int = None):
    """
    Continuously send fake telemetry to the backend.
    
    Args:
        backend_url: URL of the FastAPI backend
        rate_seconds: Seconds between telemetry posts
        duration_minutes: Run for N minutes (None = infinite)
    """
    print(f"Starting simulator...")
    print(f"Backend URL: {backend_url}")
    print(f"Telemetry rate: 1 per {rate_seconds} seconds")
    if duration_minutes:
        print(f"Duration: {duration_minutes} minutes")
    else:
        print("Duration: infinite (Ctrl+C to stop)")
    
    # Get list of animals from backend
    try:
        resp = requests.get(f"{backend_url}/api/animals")
        animals = resp.json()
        if not animals:
            print("No animals found in backend. Creating sample animals...")
            # Create sample animals
            sample_animals = [
                {"tag": "COW-001", "name": "Bessie", "species": "Cattle", "breed": "Holstein", "age": 4},
                {"tag": "COW-002", "name": "Daisy", "species": "Cattle", "breed": "Jersey", "age": 3},
                {"tag": "SHEEP-001", "name": "Woolly", "species": "Sheep", "breed": "Merino", "age": 2},
                {"tag": "GOAT-001", "name": "Billy", "species": "Goat", "breed": "Boer", "age": 3},
            ]
            for animal_data in sample_animals:
                requests.post(f"{backend_url}/api/animals", json=animal_data)
            resp = requests.get(f"{backend_url}/api/animals")
            animals = resp.json()
        
        animal_ids = [a["id"] for a in animals]
        print(f"Found {len(animal_ids)} animals: {animal_ids}")
    except Exception as e:
        print(f"Error connecting to backend: {e}")
        return
    
    start_time = time.time()
    count = 0
    
    try:
        while True:
            # Check duration
            if duration_minutes:
                elapsed = (time.time() - start_time) / 60
                if elapsed > duration_minutes:
                    print(f"\nSimulation finished. Sent {count} telemetry records.")
                    break
            
            # Pick a random animal
            animal_id = random.choice(animal_ids)
            telemetry = generate_telemetry(animal_id)
            
            try:
                resp = requests.post(f"{backend_url}/api/telemetry", json=telemetry)
                if resp.status_code == 200:
                    count += 1
                    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    print(f"[{ts}] Sent telemetry #{count} for animal {animal_id}: "
                          f"T={telemetry['temperature_c']}°C, HR={telemetry['heart_rate']} bpm, "
                          f"Bat={telemetry['battery_pct']}%")
                else:
                    print(f"Error: {resp.status_code} - {resp.text}")
            except Exception as e:
                print(f"Error posting telemetry: {e}")
            
            time.sleep(rate_seconds)
    
    except KeyboardInterrupt:
        print(f"\nSimulation stopped. Sent {count} telemetry records.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Livestock telemetry simulator")
    parser.add_argument("--backend", default=BACKEND_URL, help="Backend API URL (default: http://localhost:8000)")
    parser.add_argument("--rate", type=int, default=5, help="Telemetry rate in seconds (default: 5)")
    parser.add_argument("--duration", type=int, default=None, help="Run duration in minutes (optional)")
    
    args = parser.parse_args()
    simulate_telemetry(backend_url=args.backend, rate_seconds=args.rate, duration_minutes=args.duration)
