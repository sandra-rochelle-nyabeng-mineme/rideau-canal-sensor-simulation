import os
import json
import time
import random
from datetime import datetime, timezone

from dotenv import load_dotenv
from azure.iot.device import IoTHubDeviceClient, Message

# Load environment variables from .env file
load_dotenv()

SEND_INTERVAL = int(os.getenv("SEND_INTERVAL_SECONDS", "10"))

# Device configuration: env var name -> deviceId + location
DEVICE_CONFIGS = [
    {
        "env_var": "IOTHUB_CONNECTION_STRING_DOWS",
        "device_id": "device-dows-lake",
        "location": "Dows Lake"
    },
    {
        "env_var": "IOTHUB_CONNECTION_STRING_FIFTH",
        "device_id": "device-fifth-avenue",
        "location": "Fifth Avenue"
    },
    {
        "env_var": "IOTHUB_CONNECTION_STRING_NAC",
        "device_id": "device-nac",
        "location": "NAC"
    },
]

def create_clients():
    """Create IoTHubDeviceClient for each device using env var connection strings."""
    clients = []

    for cfg in DEVICE_CONFIGS:
        conn_str = os.getenv(cfg["env_var"])
        if not conn_str:
            print(f"[WARN] {cfg['env_var']} is not set, skipping {cfg['device_id']}.")
            continue

        try:
            client = IoTHubDeviceClient.create_from_connection_string(conn_str)
            clients.append({
                "client": client,
                "device_id": cfg["device_id"],
                "location": cfg["location"]
            })
            print(f"[INFO] Connected client for {cfg['device_id']} ({cfg['location']})")
        except Exception as e:
            print(f"[ERROR] Failed to create client: {e}")

    return clients

def generate_payload(device_id, location):
    """Generate realistic sensor telemetry JSON."""
    now = datetime.now(timezone.utc).isoformat()

    return {
        "deviceId": device_id,
        "location": location,
        "iceThickness": round(random.uniform(20.0, 40.0), 2),
        "surfaceTemperature": round(random.uniform(-10.0, 2.0), 2),
        "snowAccumulation": round(random.uniform(0.0, 15.0), 2),
        "externalTemperature": round(random.uniform(-20.0, 5.0), 2),
        "timestamp": now
    }

def main():
    clients = create_clients()

    if not clients:
        print("[FATAL] No IoT clients created. Check your .env variables.")
        return

    print(f"[INFO] Starting simulation for {len(clients)} devices.")
    print(f"[INFO] Sending data every {SEND_INTERVAL} seconds.\n")

    try:
        while True:
            for entry in clients:
                payload = generate_payload(entry["device_id"], entry["location"])
                message = Message(json.dumps(payload))

                try:
                    entry["client"].send_message(message)
                    print(f"[SENT] {entry['device_id']}: {payload}")
                except Exception as e:
                    print(f"[ERROR] Failed to send message: {e}")

            time.sleep(SEND_INTERVAL)

    except KeyboardInterrupt:
        print("\n[INFO] Simulation stopped.")

if __name__ == "__main__":
    main()
