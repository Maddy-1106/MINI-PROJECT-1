import requests
import time
import argparse
from datetime import datetime

# Default URLs
HARDWARE_URL = "http://192.168.4.1/data"
BACKEND_URL = "http://localhost:8000"

def get_hardware_data(hardware_url):
    """Fetch live JSON data from the hardware IP."""
    try:
        resp = requests.get(hardware_url, timeout=5)
        if resp.status_code == 200:
            return resp.json()
    except Exception as e:
        print(f"Failed to connect to hardware at {hardware_url}. Error: {e}")
    return None

def run_hardware_bridge(backend_url: str, hardware_url: str, rate_seconds: int = 2):
    """Continuously poll hardware and send to backend."""
    print(f"Starting Hardware Bridge...")
    print(f"Hardware URL: {hardware_url}")
    print(f"Backend URL: {backend_url}")
    print(f"Polling rate: 1 per {rate_seconds} seconds")
    print("Press Ctrl+C to stop.\n")

    # Pick an animal ID to assign this hardware data to. We will use the first animal in the DB.
    animal_id = None
    try:
        resp = requests.get(f"{backend_url}/api/animals")
        animals = resp.json()
        if not animals:
            print("No animals found in backend. Creating a default animal for the hardware device...")
            sample_animal = {"tag": "HW-COW-001", "name": "Hardware Device", "species": "Tracker", "breed": "Sensor"}
            requests.post(f"{backend_url}/api/animals", json=sample_animal)
            resp = requests.get(f"{backend_url}/api/animals")
            animals = resp.json()
        
        animal_id = animals[0]["id"]
        print(f"Assigned incoming hardware data to Animal ID: {animal_id} (Tag: {animals[0]['tag']})")
    except Exception as e:
        print(f"Error connecting to backend: {e}")
        return

    count = 0
    while True:
        try:
            hw_data = get_hardware_data(hardware_url)
            if hw_data:
                # Expected from hardware: {"temperature": 23.35, "bpm": 0, "lat": 0, "lon": 0, "speed": 0}
                telemetry = {
                    "animal_id": animal_id,
                    "temperature_c": hw_data.get("temperature", 0.0),
                    "heart_rate": hw_data.get("bpm", 0.0),
                    "latitude": hw_data.get("lat", 0.0),
                    "longitude": hw_data.get("lon", 0.0),
                    "battery_pct": 100.0, # Defaulting to 100% since hardware doesn't report battery
                    "device_id": "REAL-HW-001",
                }

                # Send to Backend
                post_resp = requests.post(f"{backend_url}/api/telemetry", json=telemetry)
                if post_resp.status_code == 200:
                    count += 1
                    ts = datetime.now().strftime("%H:%M:%S")
                    print(f"[{ts}] Forwarded data #{count}: Temp={telemetry['temperature_c']}°C, HR={telemetry['heart_rate']}bpm")
                else:
                    print(f"Backend Error: {post_resp.status_code} - {post_resp.text}")
            else:
                print(f"[{datetime.now().strftime('%H:%M:%S')}] Waiting for hardware... Please ensure you are connected to the hardware's WiFi network (192.168.4.1).")
        except KeyboardInterrupt:
            print("\nBridge stopped.")
            break
        except Exception as e:
            print(f"Unexpected error: {e}")
            
        time.sleep(rate_seconds)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Live Hardware Telemetry Bridge")
    parser.add_argument("--backend", default=BACKEND_URL, help="Backend API URL (default: http://localhost:8000)")
    parser.add_argument("--hardware", default=HARDWARE_URL, help="Hardware URL (default: http://192.168.4.1/data)")
    parser.add_argument("--rate", type=int, default=2, help="Polling rate in seconds (default: 2)")
    
    args = parser.parse_args()
    run_hardware_bridge(backend_url=args.backend, hardware_url=args.hardware, rate_seconds=args.rate)
