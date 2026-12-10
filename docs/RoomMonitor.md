# Day 5 · Build a room monitor with React

On Day 4 you could ask FastAPI for a temperature and read its JSON reply. Today someone can click a button and answer three questions on one page. How warm is the room? How humid is it? How recently did the API hear from the sensor?

![Day 5 dashboard showing the final temperature, humidity, receipt time and stale warning](../sandbox/room-monitor/assets/day-5-dashboard.png)

This is the final CSV sample. The screenshot shows 30 °C and 40% humidity. The API received it at 1:39:34 PM Manila time. At the moment the button was clicked, 1,953 seconds had passed. Another click recalculates the age.

## 1 · Where do the numbers come from?

Follow sample 8. Each arrow is a separate movement of data. The POST happens during replay. The GET happens when someone clicks the dashboard button.

```text
CSV row 8  ->  replay.py    reads "36.4" and "40.0" as text
replay.py  ->  FastAPI      POST /readings with two numbers
FastAPI    ->  replay.py    200 and the saved reading

Browser    ->  Vite         GET /readings/latest on port 5173
Vite       ->  FastAPI      forwards that GET to port 8000
FastAPI    ->  Vite         latest reading as JSON
Vite       ->  Browser      same JSON; React displays its fields
```

**Why might I see 30 instead of 36.4?** The API has one slot, `sensor_state["latest"]`. Each accepted POST replaces it. A click while sample 8 is latest can show 36.4 °C. After sample 23, the same click shows 30 °C. Both samples carry 40% humidity. Refreshing the browser resets the page state. Restarting FastAPI clears the server's slot.

## 2 · How do I start it again?

Each terminal below starts at the `bits-to-token` repo root. Keep the first two running. Terminal C finishes after 23 samples.

**Terminal A · API.** `source` activates the project's Python environment. `-m` runs Uvicorn with that Python. `api:app` selects the `app` variable in `api.py`. `--app-dir` tells Uvicorn where to find the file. `--reload` restarts the server after Python edits.

```bash
source .venv/bin/activate
python -m uvicorn api:app --app-dir sandbox/ESP32-sensor-lab --reload
```

**Terminal B · page.** `cd` changes folder. `npm run dev` runs the `dev` command from `package.json`. Open the Local URL printed by Vite, usually `http://localhost:5173/`.

```bash
cd sandbox/room-monitor
npm run dev
```

**Terminal C · sender.** Run this to fill the API's latest slot. Click **Load Latest reading** while the replay runs and again after it finishes.

```bash
python3 sandbox/ESP32-sensor-lab/replay.py
```

**How was the frontend created the first time?** From `sandbox`, you ran `npm create vite@latest room-monitor -- --template react`. The first `--` forwards the following options to the generator. `--template react` selects React with JavaScript. You chose ESLint, skipped Vite DevTools and let npm install and start. On a fresh checkout, run `npm install` in `room-monitor` before `npm run dev`. Creating the starter was a one-time step.

## 3 · How does the API get humidity and a real arrival time?

**Which Python imports power the sender?** `Path` locates the CSV relative to the script. `csv.DictReader` reads each row by column name. `datetime`, `timedelta` and `timezone` build the simulated UTC timeline. `time.sleep` spaces out the replay. `json` formats the message. `Request` describes its destination, method, headers and body. `urlopen` sends it and gives you the HTTP response.

**Which imports does the receiver need?** `FastAPI` creates the app. `BaseModel` from Pydantic gives the Reading class its validation behavior. In `receive_reading(reading: Reading)`, the lowercase name holds the input and the uppercase name tells FastAPI how to check it. The decorator `@app.post("/readings")` connects that HTTP method and path to the function beneath it. The server imports `datetime` and `timezone` to record the UTC arrival time.

**What did the sender have to change?** The CSV reader already produced a dictionary for each row. `float(row["humidity_pct"])` turns the text `"40.0"` into a number. Adding that key to `payload` sends it beside temperature. `print(payload)` only displays it. `json.dumps(payload).encode("utf-8")` creates the bytes placed in the POST body. `urlopen(request)` sends them.

**Why add the field in two places?** The sender chooses what travels. The server's Pydantic `Reading` model declares which fields it keeps and checks. With only `temperature_c: float` declared, the POST returned 200 but humidity disappeared. Adding `humidity_pct: float` made both fields required. Sending `{}` now produces 422 before the handler changes the latest slot.

**Which clock answers “how recently did the API hear from the sensor”?** The replay prints a simulated December 7 timestamp and event ID. The POST body contains just temperature and humidity. The server records its own UTC time once per accepted POST:

```python
saved_reading = reading.model_dump()
saved_reading["received_at"] = datetime.now(timezone.utc).isoformat()
sensor_state["latest"] = saved_reading
return saved_reading
```

`model_dump()` turns the validated object into a dictionary. Brackets assign a third field. `isoformat()` makes the clock value readable as text with a UTC offset. Saving the enriched dictionary lets a later GET retrieve all three fields. Two GETs after replay ended both returned `2026-12-10T05:39:34.166170+00:00`.

## 4 · How does a browser reach Python?

**Why did the page first show 30.8 while the API returned 36.4?** The starter exercise used a local object in `App.jsx`. React displayed whatever you put in that object. The API was a separate program. You needed a route to it, a request, and somewhere to put its reply.

**What is the proxy for?** A port identifies which local program should receive a request. Vite serves the page on 5173. Uvicorn listens for FastAPI on 8000. The proxy is a forwarding rule in `vite.config.js`:

```js
server: {
  proxy: {
    "/readings": "http://127.0.0.1:8000",
  },
},
```

Open `http://localhost:5173/readings/latest`. Seeing JSON there verifies the forwarding rule. Opening `/` shows the React page. The button uses the relative path `/readings/latest`, so the browser asks the same host and port that served the page.

**How can I see the two parts of a reply myself?** In Chrome on the dashboard tab, press Command + Option + J. Type one line at a time in the Console:

```js
const response = await fetch("/readings/latest")
response.status
const latest = await response.json()
latest.temperature_c
```

`fetch` starts a GET. `await` waits for the result. `response.status` reads the HTTP code, such as 200. `response.json()` reads the body and turns it into a JavaScript value. With sample 23 loaded, the final line gives `30`. Chrome printing `undefined` after a `const` declaration is expected. Type the variable name to see its value.

## 5 · What starts React, and why are there imports?

An import lets this file use something defined elsewhere. In JavaScript, braces in an **import** select a named export. A quoted path starting with `./` points to a nearby project file.

**Who puts the component on the page?** In `main.jsx`, `createRoot` from `react-dom/client` connects React to the element named `root` in `index.html`. `.render(<App />)` displays your component there. `App` is a default import from `./App.jsx`, paired with `export default App` at the bottom of that file. `StrictMode` from `react` enables extra development checks. `import './index.css'` loads shared styles.

**Why import `useState` in `App.jsx`?** A component is a function that returns JSX describing the screen. It needs to remember things between calls. `import { useState } from "react"` brings in the function that gives it that memory. `import "./App.css"` loads this page's styles. `fetch`, `Date` and `Math` are already available in the browser.

```jsx
const [reading, setReading] = useState(null);
```

Read the brackets as a pair. `reading` holds the current value. `setReading(latest)` asks React to remember the new value and draw the page again. The starting value `null` means no reading has been loaded. The other state pairs answer separate questions:

- `isLoading` starts `false`. Is there a request in progress?
- `errorMessage` starts `""`. Is there a failure to explain?
- `ageSeconds` starts `null`. How old was the reading at the last successful load?

**Why two imports in the Vite config?** `defineConfig` from `vite` describes the settings with editor support. `react` from `@vitejs/plugin-react` is a plugin function. `plugins: [react()]` enables React development tooling in Vite.

## 6 · What happens from click to screen?

**How do I make the button run code?** In JSX, `{...}` evaluates JavaScript. `onClick={loadReading}` hands React the function to call on a click. Adding `()` there would run it while drawing the page. `disabled={isLoading}` blocks repeated clicks until the current request ends.

**How did we arrive at the order inside `loadReading()`?** Follow what the user should experience:

1. Clear the last error with `setErrorMessage("")`. Set loading to true so the button reads `Loading...`.
2. Fetch the reading. `async` on the function permits `await` inside. If `!response.ok`, the server returned an unsuccessful status. `throw new Error(...)` hands that failure to `catch`.
3. Decode the JSON and call `setReading(latest)`. If the API just restarted, the reply can be `null`. Calculate age only when a reading exists.
4. In `catch`, show a retry message. A failed load leaves the last successful reading visible. In `finally`, clear loading on both success and failure so the button works again.

**How do I draw only what exists?** `condition ? a : b` chooses between two values. The temperature paragraph chooses `No reading yet` or a temperature. Backticks make a text template, and `${reading.temperature_c}` inserts the number. `reading !== null && <p>...</p>` shows the paragraph only once a reading exists. That guard belongs around humidity and receipt time too. Each `<p>` is a separate paragraph. `role="alert"` identifies the retry message for assistive technology.

## 7 · How can a reading get older while the temperature stays the same?

```js
const receivedMs = Date.parse(latest.received_at);
setAgeSeconds(Math.floor((Date.now() - receivedMs) / 1000));
```

`Date.parse(...)` turns the server timestamp into milliseconds. `Date.now()` uses the same unit for the browser's current time. Subtract to get elapsed milliseconds, divide by 1000 for seconds, then use `Math.floor` to keep whole seconds. A difference of 5,300 milliseconds displays as 5 seconds. The label **Age when loaded** describes exactly when the calculation runs.

**Why does the time look different on the page?** `new Date(reading.received_at).toLocaleTimeString()` formats the saved instant using the browser's time zone. In our run, 05:39:34 UTC appeared as 1:39:34 PM in Manila. Repeated clicks retrieved the same receipt time while the calculated age rose from 1484 to 1489 seconds.

**What counts as stale?** The sandbox uses `ageSeconds >= 5`. That includes exactly five seconds. The replay sends a sample roughly every half second. A five-second gap signals that the dashboard is displaying an old reading. It cannot tell you why the sender paused. The warning updates when you click.

**Can I reproduce the threshold?** Run the sender, click during replay, stop or let it finish, wait five seconds, then click again. In the boundary test, age 4 hid the warning, age 5 showed it, and a fresh reading aged 0 hid it again. With the sender stopped, clicking repeatedly changes the age while the temperature and receipt time stay fixed.

## 8 · What should I check if something breaks?

- **The Console says `Unexpected token '<'`.** Inspect the requested URL and response. `/reading/latest` returned Vite's HTML page beginning with `<!doctype html>`. Use `/readings/latest` in `fetch` and `/readings` including the slash in the proxy rule.
- **The browser is blank before the first click.** React begins with `reading = null`. Accessing `reading.received_at` immediately throws. Put the time paragraph inside the same `reading !== null` guard as humidity.
- **Replay prints a good payload, then HTTP 500.** Look in the Uvicorn terminal for the Python exception. In this lab the timestamp line needed the `timezone` import and the exact spelling `isoformat()`.
- **A successful retry still shows the old error.** Clear `errorMessage` at the start of each attempt. We simulated a 503 after a successful 36.4 °C reading. The dashboard kept that temperature and re-enabled the button. Retrying cleared the alert and returned 200.
- **The button changes too fast to see.** A locally delayed test request showed `Loading...` with the button disabled. When the response arrived the button became available again.
- **How do I rebuild the flow from memory?** Ask three questions in order. What did the sender put in its POST body? What did FastAPI add and store? What should React display before, during and after the GET?

## Reflection

**What I learned**

_Which line finally helped me connect a button click to a sensor reading?_

**My experience**

_Which issue took time to understand, and what did I check to figure it out?_

## Project files

[Dashboard component](../sandbox/room-monitor/src/App.jsx) · [React entry point](../sandbox/room-monitor/src/main.jsx) · [Vite proxy](../sandbox/room-monitor/vite.config.js) · [Sender](../sandbox/ESP32-sensor-lab/replay.py) · [API](../sandbox/ESP32-sensor-lab/api.py) · [Recorded samples](../sandbox/sample-data/day-02-dht22-readings.csv)
