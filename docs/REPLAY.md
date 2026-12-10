# Day 3 · Replay your sensor readings

Yesterday the ESP32 collected temperature and humidity in Wokwi. Today Python runs on your computer and reads those saved measurements. Replaying means presenting each row again, in order, as if the sensor were sending it now.

### Follow sample 8 from file to screen

The CSV is a text file. Its first line names the columns. Below are that header and the eighth data row.

```csv
sample,temperature_c,temperature_f,humidity_pct
8,36.4,95.52,40.0
```

The script reads the row, builds a name for the event, assigns a simulated time, and prints one line. The Celsius and humidity values come directly from your recording.

```text
2026-12-07T00:00:14+00:00 | room-01-day02-008: 36.4 °C, 40.0% humidity
```

Read the line from left to right. The first field tells you when this event falls on the simulated clock. The next identifies the device, recording and sample. The last two values are the recorded measurements. The CSV also contains Fahrenheit; this script displays Celsius and humidity.

### Run it from the repository root

```bash
python3 sandbox/ESP32-sensor-lab/replay.py
```

One line appears about every two seconds. Let the command finish, then run it again. Both runs of the saved script produced the same 23 lines. Wokwi can stay closed throughout.

[Open replay.py](../sandbox/ESP32-sensor-lab/replay.py) · [Open the source CSV](../sandbox/sample-data/day-02-dht22-readings.csv) · [Day 2 sensor notes](DHT22.md)

## Set up the file and the clock

Read these first lines of replay.py from top to bottom. Python runs them once before it reaches the loop.

```python
import csv
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
```

`import csv` and `import time` make two modules available. A module is a collection of code you can reuse. In `time.sleep(2)`, the dot selects sleep from the time module, and the parentheses call it with the value 2.

`from ... import ...` picks specific names. Here, `datetime` creates a date and time, `timedelta` represents a duration, `timezone.utc` supplies the UTC time zone, and `Path` works with file and folder names.

### Locate the recording

```python
csv_path = Path(__file__).resolve().parent.parent / "sample-data" / "day-02-dht22-readings.csv"
```

`__file__` is the script’s filename. `Path(__file__)` turns it into a path, and `.resolve()` finds its full location. The first `.parent` reaches ESP32-sensor-lab; the second reaches sandbox. Here the slash joins folder and file names. The result points to your Day 2 CSV.

### Choose values shared by every row

```python
device_id = "room-01"
recording = "day02"

simulated_start = datetime(2026, 12, 7, 0, 0, tzinfo=timezone.utc)
interval_seconds = 2
```

The equals sign assigns a value to a name. Quotation marks make room-01 and day02 strings (text). The date arguments mean year, month, day, hour and minute. The CSV has no clock readings, so midnight UTC is a chosen starting point. Reusing that start makes the replay repeatable.

## Read one row and give it an ID

```python
with csv_path.open(encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)
    for row in reader:
        sample = int(row["sample"])
        event_id = f"{device_id}-{recording}-{sample:03d}"
```

`with ... as file:` opens the CSV and gives the open file the name file. Python closes it when the indented block ends. `encoding="utf-8"` tells Python how to decode text. `newline=""` lets the CSV reader handle line endings.

`csv.DictReader(file)` uses the header to label each value. A dictionary is a collection of names and their values. For sample 8, `row["temperature_c"]` retrieves the text "36.4". The square brackets look up a value by its column name.

`for row in reader:` takes the next row and repeats the indented instructions for it. A colon starts the block. Lines indented under the loop run once per row. This is why the program prints 23 lines.

### How sample 8 becomes room-01-day02-008

`row["sample"]` gives the text "8". `int(...)` converts it to the whole number 8, which can be used in arithmetic. The temperature and humidity fields can stay as text because the program only displays them.

The f before the quotation mark creates a formatted string. Python inserts the values inside braces. In `{sample:03d}`, d formats a decimal integer, 3 requests a minimum width of three characters, and 0 fills empty positions with zeros.

```text
device_id        recording       sample formatted as 03d
room-01          day02           008

event_id  ->  room-01-day02-008
```

Samples 1 and 2 both measured 32.5°C. Their different sample numbers still give them distinct IDs. Replaying sample 8 keeps its original ID because all three ingredients stay the same.

## Assign time and verify the replay

```python
        timestamp = simulated_start + timedelta(seconds=(sample - 1) * interval_seconds)
        print(f"{timestamp.isoformat()} | {event_id}: {row['temperature_c']} °C, {row['humidity_pct']}% humidity")
        time.sleep(interval_seconds)
```

The parentheses in `(sample - 1) * interval_seconds` make subtraction happen first. Sample 1 has zero intervals before it. Sample 8 has seven, so its offset is 7 × 2 = 14 seconds. Adding that duration to midnight gives 00:00:14.

`timestamp.isoformat()` turns the timestamp into readable text. T separates date and time; +00:00 means UTC. In the print line, braces insert values, while the vertical bar, units and punctuation are printed as written. The quotes inside each row lookup name the CSV column.

`time.sleep(interval_seconds)` pauses the running program after each print, including the last one. Sample 23 represents 44 seconds after the start, and the command finishes at about 46 seconds. Assigning a timestamp and waiting in real time are two separate operations.

### Checkpoints from both runs

```text
2026-12-07T00:00:00+00:00 | room-01-day02-001: 32.5 °C, 40.0% humidity
2026-12-07T00:00:14+00:00 | room-01-day02-008: 36.4 °C, 40.0% humidity
2026-12-07T00:00:44+00:00 | room-01-day02-023: 30.0 °C, 40.0% humidity
```

### My reflection

**What I learned**

**I learned how to read CSV data in Python and give each sensor reading its own timestamp and ID. That part was fun, even though it was a bit hard because I’m still getting used to Python syntax.**

**My experience**

**It took me a while to follow what was happening in the loop. I could see the ID and timestamp in the output, but figuring out how the code put them together was the tricky part for me.**
