import { useState } from "react";
import "./App.css";

function App() {
  const [reading, setReading] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState("");
  const [ageSeconds, setAgeSeconds] = useState(null);

  async function loadReading() {
    setErrorMessage("");
    try {
      setIsLoading(true);
      const response = await fetch("/readings/latest");
      if (!response.ok) throw new Error("Could not load the reading");
      const latest = await response.json();
      setReading(latest);
      if (latest !== null) {
        const receivedMs = Date.parse(latest.received_at);
        setAgeSeconds(Math.floor((Date.now() - receivedMs) / 1000));
      }
    } catch {
      setErrorMessage("Could not load the reading. Try again.");
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <>
      <section id="center">
        <div className="hero"></div>
        <div>
          <h1>Room Monitor</h1>
          <p>
            {reading === null
              ? "No reading yet"
              : `Temperature: ${reading.temperature_c} °C`}
          </p>

          {reading !== null && <p>Humidity: {reading.humidity_pct}%</p>}
          {reading !== null && (
            <p>
              Received at: {new Date(reading.received_at).toLocaleTimeString()}
            </p>
          )}

          {reading !== null && <p>Age when loaded: {ageSeconds} seconds</p>}

          {reading !== null && ageSeconds >= 5 && (
            <p>Reading was stale when loaded.</p>
          )}

          <button onClick={loadReading} disabled={isLoading}>
            {isLoading ? "Loading..." : "Load Latest reading"}
          </button>
          {errorMessage && <p role="alert">{errorMessage}</p>}
        </div>
      </section>
    </>
  );
}

export default App;
