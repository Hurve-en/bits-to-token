from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime, timezone

class Reading(BaseModel):
    temperature_c: float 
    humidity_pct: float

app = FastAPI()

sensor_state = {"latest": None}

@app.get("/status")
def get_status():
    return {'status': 'ready'}

@app.post("/readings")
def receive_reading(reading: Reading):
    saved_reading = reading.model_dump()
    saved_reading["received_at"] = datetime.now(timezone.utc).isoformat()
    sensor_state["latest"] = saved_reading
    return saved_reading

@app.get("/readings/latest")
def get_latest_reading():
    return sensor_state["latest"]