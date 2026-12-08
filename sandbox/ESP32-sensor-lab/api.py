from fastapi import FastAPI
from pydantic import BaseModel

class Reading(BaseModel):
    temperature_c: float 

app = FastAPI()

sensor_state = {"latest": None}

@app.get("/status")
def get_status():
    return {'status': 'ready'}

@app.post("/readings")
def receive_reading(reading: Reading):
    sensor_state["latest"] = reading
    return reading

@app.get("/readings/latest")
def get_latest_reading():
    return sensor_state["latest"]