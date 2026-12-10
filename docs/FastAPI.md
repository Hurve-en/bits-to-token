# Day 4 · Give the room monitor an API

On Day 3, the replay script printed readings in one terminal. For a dashboard to show a temperature, another program needs a way to ask for it. Today the replay script sends one temperature at a time to a local server. A browser can ask that server for the most recent value.

## Follow sample 8

1. The CSV contains the text `36.4` in the temperature column of row 8.
2. The replay script converts it to a number and sends the message `{"temperature_c": 36.4}` to the server.
3. The server checks the message, remembers the reading and sends a success response to the replay script.
4. Until another valid reading arrives, a browser asking for the latest reading gets 36.4°C. By the end of the replay it gets 30.0°C.

## Meet the two programs

**Client · replay.py.** A client starts a request. This Python script reads the saved CSV and sends a message for each row. The browser can also act as a client when you test the API manually.

**Server · api.py.** FastAPI defines what requests the app accepts. Uvicorn runs the app and listens for incoming requests. Leave it running in its own terminal.

**HTTP and JSON.** HTTP is the set of rules clients and servers use to exchange requests and responses. JSON is a text format for the data inside a message. An API is the interface you agree to use. An endpoint combines an action such as POST with a path such as /readings.

## What counts as finished?

A valid POST returns 200. An invalid POST returns 422 and preserves the previous reading. All 23 replayed temperatures reach the server, and the final GET returns 30.0°C. The project uses memory for now, so restarting or reloading the app clears the latest reading.

---

# 1 · Make one Python function work

Start in the bits-to-token repository. Commands in these notes use the folder’s actual spelling, ESP32-sensor-lab. The CLI is the command-line interface where you type commands in Terminal. A prompt ending in % tells you the shell is ready for another command.

```python
def get_status():
    return {"status": "ready"}

print(get_status())
```

**def** defines a function, a named set of instructions. The empty parentheses mean this function takes no inputs. The colon opens its body, and indentation shows which lines belong to it. Calling get_status() runs those instructions.

**return** hands a value back to the caller. **print** displays a value in the terminal. Read the last line from the inside out. First get_status() produces a value, then print displays it.

**Dictionary** is Python’s name for a collection of keys and values. In the braces above, "status" is the key and "ready" is its value. Here the colon pairs them. The same character after a function definition has a different job.

```bash
python3 sandbox/ESP32-sensor-lab/api.py
```

In this early exercise the command prints {'status': 'ready'}. The final server file has no top-level print call. Later you start it with Uvicorn so it can answer HTTP requests.

**What happened in our run?** An early api.py contained import replay. Importing a Python file runs its top-level statements, including the replay loop, so temperatures appeared before the status message. Removing that unnecessary import kept the two programs independent.

---

# 2 · Prepare the environment and start the server

Run these setup commands from the repo root. A virtual environment is a folder containing a Python environment for one project. Create it once. Activate it in each new terminal where you want to use its installed packages.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install fastapi uvicorn
python -c "import fastapi, uvicorn; print('API tools ready')"
```

**Read the command.** The -m option runs a Python module. The first line runs venv and names the folder .venv. The source command activates it in the current shell. The third line runs pip, the package installer, through the active Python. The -c option executes a short instruction supplied in quotes. The last command printed “API tools ready.”

**An error we saw.** Typing python -pip install fastapi uvicorn produced “Unknown option: -p”. Use python -m pip install fastapi uvicorn. The notice about a newer pip version appeared after installation succeeded.

The longer activation command used in the second terminal does the same thing from any directory on this Mac:

```bash
source /Users/hurveen/Documents/GitHub/bits-to-token/.venv/bin/activate
```

Once api.py contains the app on the next page, run this in terminal 1:

```bash
python -m uvicorn api:app --app-dir sandbox/ESP32-sensor-lab --reload
```

**api:app** tells Uvicorn to load the variable app from api.py. **--app-dir** says where to find that file. **--reload** restarts the app after saved code changes. Leave this terminal open. Ctrl+C stops the server when you finish.

**Where to go.** Open http://127.0.0.1:8000/status to check readiness. The address 127.0.0.1 means this computer and 8000 is the listening port. Open http://127.0.0.1:8000/docs for the interactive testing page. GET / and GET /favicon.ico returned 404 because those paths had no routes.

---

# 3 · Read the complete server

```python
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
```

**Class and type.** Import brings names into the file. FastAPI() creates the app. The class Reading(BaseModel) defines a kind of data using Pydantic’s validation rules. The field annotation temperature_c: float requires a value that can be interpreted as a decimal number. With no default, the field must be supplied.

**Decorator.** A line beginning with @ attaches behavior to the function below it. Here @app.get("/status") registers get_status to handle a GET at that path. GET asks for data. POST submits data. Path spelling matters: /readings/latest includes the s.

**Parameter.** In receive_reading(reading: Reading), lowercase reading is the function’s input name. Capitalized Reading tells FastAPI which model to use when checking the JSON request body. An invalid body receives an error before the function runs.

**State.** None is the initial “no reading yet” value. The dictionary lives outside the functions so it survives between requests in this server process. Brackets on the left of = write the latest reading. Brackets after return look it up. Returning a value sends a response; the assignment is what remembers it. A GET before any valid POST returns JSON null in this implementation.

---

# 4 · Test the routes by hand

Open /docs with Uvicorn running. Expand POST /readings, click Try it out, enter the JSON in Request body, and click Execute. Look under Server response for the actual result. The Curl box shows an equivalent terminal command generated by the page.

![Day 4 request body containing 30.0 degrees Celsius](../sandbox/ESP32-sensor-lab/assets/day-4-request.png)

**First test.** Send {"temperature_c": 30.0}. Expect 200 and the same temperature back. The browser may display 30. Open GET /readings/latest, click Try it out and Execute. This separate request checks what the server remembered.

![Day 4 successful POST with status 200 and temperature 30](../sandbox/ESP32-sensor-lab/assets/day-4-success.png)

**Replacement test.** POST {"temperature_c": 36.4} and GET again. Now the latest value should be 36.4. This shows that the app replaces the old reading.

**Validation test.** POST {}. This is valid JSON with no fields. Expect 422, then GET again. Expect 36.4 because the invalid POST never reached the assignment. You can also try {"temperature_c": "hot"} to test a value that cannot be read as a number.

![Day 4 validation response identifying the missing temperature field](../sandbox/ESP32-sensor-lab/assets/day-4-validation.png)

---

# 5 · Read the complete replay client

```python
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
interval_seconds = 2

with csv_path.open(encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)
    for row in reader:
        sample = int(row["sample"])
        event_id = f"{device_id}-{recording}-{sample:03d}"
        timestamp = simulated_start + timedelta(seconds=(sample - 1) * interval_seconds)
        payload = {"temperature_c": float(row["temperature_c"])}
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
```

Run the replay in terminal 2 while Uvicorn stays open in terminal 1:

```bash
python3 sandbox/ESP32-sensor-lab/replay.py
```

The loop runs once per CSV row. Everything indented under for repeats, including the POST and the pause. The following page traces the expressions inside that loop.

---

# 6 · Decode one trip through the loop

**Find the file.** Path(__file__) starts at replay.py. resolve() gives its full path. Each .parent moves up one folder, first to ESP32-sensor-lab and then to sandbox. Here / joins path pieces. Opening with UTF-8 reads text, and newline="" lets csv handle line endings. The with block closes the file afterward.

**Read a row.** DictReader uses the CSV headers as dictionary keys. The loop assigns one row at a time to row. In sample 8, row["sample"] gives the text "8". int() converts that to the integer 8. The f before a quoted string allows values in braces. In {sample:03d}, d means decimal integer and 03 pads to three digits with zeros. The ID becomes room-01-day02-008.

**Build the time.** The CSV has no timestamps. The chosen start is midnight UTC on December 7, 2026. timedelta represents a duration: (8 - 1) × 2 seconds = 14 seconds. Adding that duration to the start produces 00:00:14. isoformat() turns it into text for the log. sleep(2) makes the script actually wait between sends.

**Build the body.** float(row["temperature_c"]) converts "36.4" into a number. The payload is a Python dictionary. json.dumps(payload) converts it into JSON text. encode("utf-8") turns the text into bytes for the HTTP request. The printed sample ID, humidity and simulated timestamp stay in the terminal. Only temperature_c is in the payload.

**Build and send the request.** Request(...) describes the URL, body, headers and POST method. A header is information about the message. Content-Type: application/json tells the server how to interpret the body. urlopen(request) sends it; with ... as response gives the reply a name and closes it afterward. response.status is the HTTP status code.

**The debugging clue.** Our first version sent only when sample == 8. The payload printed correctly, then urlopen raised HTTPError 422. The saved header said appliaction/json. Correcting it to application/json let the same sample receive 200. A correct Python printout proved the CSV conversion worked; the server response checked the next step.

**From one event to all 23.** Removing the if and moving the request block left one indentation level kept it inside the for loop. Every sample then received 200. The last sample sent 30.0°C, and a separate GET returned {"temperature_c":30.0} with 200. This verifies the latest value. A history of all readings would need additional storage.

---

# 7 · Draw the flow and explain it back

![My diagram tracing sample 8 from the CSV through replay.py to FastAPI, and from FastAPI to the browser](../sandbox/ESP32-sensor-lab/assets/day-4-sample-8-flow.png)

In the replay.py box, the conversion is `float("36.4")`: it turns the CSV text into the number 36.4. The browser sees this value while sample 8 is the latest accepted reading.

Draw four boxes in Excalidraw. Put 1, 2 and 3 across the top. Put 4 below box 3. Label box 3 with the dictionary so it is clear where the reading lives.

```text
[1  Day 2 CSV] ---> [2  replay.py] ---> [3  FastAPI + sensor_state]
                        client                server
                                                 ^
                                                 |
                                                 v
                                        [4  Browser /docs]
```

1. Arrow 1 → 2: “Read row 8: 36.4°C.” Box 2 turns the CSV text into a number.
2. Arrow 2 → 3: “POST /readings with temperature_c = 36.4.” Add a short arrow back labeled “200 + accepted reading.”
3. Inside box 3: “Valid? Save as latest.” Add a side note: “Missing field → 422 to sender; latest stays unchanged.”
4. Arrow 4 → 3: “GET /readings/latest.” Arrow 3 → 4: “200 + latest temperature.” Draw these as two separate arrows when you transcribe them.

## Readiness check

If the API echoes 36.4, which line proves it will remember that value later? Find the assignment to sensor_state. Why does an empty request leave it alone? Validation runs first. If your terminal prints 40% humidity, how can you tell whether the API received it? Inspect the keys in payload.

## My reflection

**What I learned.** I learned how to send a temperature from my Python script to an API and read it back. Seeing the last valid reading stay there after I sent an empty request helped me understand when the app actually saves a value.

**My experience.** This one was hard for me. I’m still getting used to Python, so it took me a while to follow what happened between the CSV row and the response. It was fun seeing 200 in the terminal and then finding that same temperature in the browser.
