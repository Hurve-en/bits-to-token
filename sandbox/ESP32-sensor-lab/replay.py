import csv
import time
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.request import Request, urlopen

csv_path = Path(__file__).resolve().parent.parent / "sample-data" / "day-02-dht22-readings.csv"

device_id = "room-01"
recording = "day02"

simulated_start = datetime(2026, 12, 7, 0, 0, tzinfo=timezone.utc)
interval_seconds = 0.5

with csv_path.open(encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)
    for row in reader:
        sample = int(row["sample"])
        event_id = f"{device_id}-{recording}-{sample:03d}"
        timestamp = simulated_start + timedelta(seconds=(sample - 1) * interval_seconds)
        payload = {"temperature_c": float(row["temperature_c"]) , "humidity_pct": float(row["humidity_pct"])}
        print(payload)
        request = Request(
            "http://127.0.0.1:8000/readings",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request) as response:
            print("API response:", response.status)
        print(f"{timestamp.isoformat()} | {event_id}: {row['temperature_c']} °C, {row['humidity_pct']}% humidity")
        time.sleep(interval_seconds)