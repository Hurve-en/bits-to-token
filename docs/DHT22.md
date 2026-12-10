# Day 2 · Read a room sensor

On Day 1, the ESP32 sent a signal to a light. On Day 2, it asked a simulated DHT22 for a measurement. The goal was to change the temperature in Wokwi, see the change appear in the serial monitor, and save a sequence of readings for the next experiment.

[Open the Day 2 Wokwi experiment](https://wokwi.com/projects/394587166776755201)

### What does the DHT22 measure?

Temperature tells us how warm the air is. Relative humidity tells us how much water vapor the air contains compared with the amount it could hold at that temperature, expressed as a percentage. A single sample contains both measurements. Fahrenheit is another way to express the same temperature.

### How the sensor connects

![Wokwi simulation with the DHT22 connected to the ESP32 and a 32.5°C reading in the serial monitor](../sandbox/ESP32-sensor-lab/assets/day-2-wokwi-dht22.png)

In this simulation, the red wire supplies 5 V, the green wire carries data to GPIO 16, and the black wire connects to ground. The connection diagram below shows a 3.3 V supply option.

![Connection diagram showing power, data and ground between the DHT22 and ESP32](../sandbox/ESP32-sensor-lab/assets/day-2-dht22-connections.png)

Follow the middle wire. The sensor and board exchange digital signals on this connection. Pin(16) in the starter code selects the matching ESP32 pin. The sensor also needs power and a shared electrical reference (ground). NC means “no connection.” The diagram groups wires by purpose. Use the printed pin labels to identify them.

The DHT22 accepts 3–5 V and provides a fresh sample about once every two seconds. A 3.3 V supply and a two-second pause suit this exercise.

[Sensor controls and pin names · Wokwi](https://docs.wokwi.com/parts/wokwi-dht22)

[DHT22 specifications and photograph · Adafruit](https://www.adafruit.com/product/385)

## Read the MicroPython program

This working example follows the linked starter project and uses descriptive variable names. MicroPython runs on the simulated ESP32. The serial monitor displays the messages that the program prints.

```python
from machine import Pin
from time import sleep
import dht

sensor = dht.DHT22(Pin(16))

while True:
    sleep(2)
    sensor.measure()
    temperature_c = sensor.temperature()
    humidity_pct = sensor.humidity()
    temperature_f = temperature_c * 9 / 5 + 32
    print("Temperature:", temperature_c, "°C")
    print("Temperature:", temperature_f, "°F")
    print("Humidity:", humidity_pct, "%")
```

### Why there are three imports

A module is reusable code. From machine, we import Pin to identify the board connection. From time, we import sleep so we can write sleep(2) directly. The dht module supplies the instructions for talking to the sensor. Calling dht.DHT22(Pin(16)) creates the object we name sensor.

### Follow one trip through the loop

while True repeats the indented lines. First, sleep(2) waits two seconds. Then measure() requests a new sample. temperature() and humidity() read the two values from that same sample. The next line converts Celsius to Fahrenheit. Finally, three print calls display the results together.

### Repeat the experiment

Press Start and watch the first group of three lines appear. Click the sensor and move only its temperature slider. Read the next group after the pause. Copy each group into one CSV row, keeping repeated readings in order.

## Read and check the results

The CSV contains all 23 samples from the run. Each row records a sample number, Celsius, the reported Fahrenheit value, and relative humidity. The table groups consecutive identical rows so the change is easy to see.

| Samples | Temperature °C | Reported °F | Humidity % |
| ------- | -------------- | ----------- | ---------- |
| 1–7     | 32.5           | 88.5        | 40.0       |
| 8       | 36.4           | 95.52       | 40.0       |
| 9       | 30.8           | 85.44       | 40.0       |
| 10–23   | 30.0           | 84.0        | 40.0       |

[Open the 23 original readings](../sandbox/sample-data/day-02-dht22-readings.csv)

### What changed during the run?

Samples 1–7 stayed at 32.5°C. Sample 8 reached 36.4°C, sample 9 dropped to 30.8°C, and samples 10–23 stayed at 30.0°C. Humidity read 40.0% throughout. The repeated rows show the simulator reporting the same settings across multiple samples.

### A conversion check

At 30.0°C, multiply 30 by 9/5 to get 54, then add 32 to get 86°F. The saved output reports 84°F. All 23 reported Fahrenheit values are 2°F lower than the standard conversion. The CSV preserves the original output. To investigate, compare the conversion line used during the run with the example on page 2 and test again at 30°C.

### My reflection

**What I learned**

**I learned how to connect a DHT22 to an ESP32 and use them to measure room temperature. The best part for me was getting to know the parts of both and seeing how the wiring helped the ESP32 get a reading from the sensor.**

**My experience**

**It didn’t take me too long to figure it out. It was fun to move the temperature slider and see the reading change on the screen. I enjoyed playing around with it in the simulator, and I think it would be even more fun to wire up a real one myself.**
