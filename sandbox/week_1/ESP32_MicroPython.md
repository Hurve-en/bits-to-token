# Day 1 · Blinking an LED with an ESP32

**Week 1 · Hardware simulation · Wokwi · MicroPython**

[Open the Day 1 ESP32 blink experiment in Wokwi](https://wokwi.com/projects/305452627045384768)

## What is an ESP32?

The ESP32 is a **microcontroller**, a small computer on a chip. It runs a program and uses electrical connections called **pins** to interact with other parts. A program can read a signal coming in (an **input**), decide what to do, and send a signal out (an **output**). The ESP32 used here also has Wi-Fi, so a program can send data to another computer.

## What am I trying to do?

**Today.** Make one instruction visible. When my program calls `led.on()`, the ESP32 changes the signal on GPIO 2 and the LED lights up. Changing the pause lets me see exactly which part of the blink my code controls.

**Over the month.** Build a room monitor. A DHT22 sensor will measure temperature and humidity. The simulated ESP32 will read those values, and I’ll use them to build a web dashboard. Later, my AI assistant will use stored readings to answer questions like “What was the highest temperature this morning?”

## What else can the ESP32 do?

| Example                    | What the program does                                                                                      |
| -------------------------- | ---------------------------------------------------------------------------------------------------------- |
| Count button presses       | Reads a pin as an input and increases a counter each time someone presses the button.                      |
| Read a room sensor         | Asks a connected DHT22 for a reading and prints the temperature and humidity. This is my Day 2 experiment. |
| Update a small screen      | Sends the latest temperature to a connected display so someone can read it on the device.                  |
| Report readings over Wi-Fi | Connects to a network and sends a reading to a web server so a dashboard can show it.                      |

## What I did

I ran a MicroPython program on a simulated ESP32 in Wokwi. I changed the wait after `led.on()` from half a second to two seconds and kept the wait after `led.off()` at half a second. I sketched how the instruction travels from my code to the light.

## How to read the board

![ESP32 development board with seven numbered labels for the power light, connectors, module, USB bridge, buttons and port](assets/esp32-board.png)

The entire board in the photo is a **development board**. The **ESP32** is the microcontroller, a small computer inside the silver-covered module (③). **MicroPython** is the version of Python running on that computer. **Wokwi** simulates the board so I can run the experiment in my browser.

| Photo label | Part               | What it does                                                                                                                                                                    |
| ----------- | ------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| ①           | 5V power LED       | A tiny light that shows the board has power. In the Wokwi exercise, the program controls a separate LED.                                                                        |
| ②           | I/O connector      | Rows of pins where wires can connect. Some pins supply power or ground. A GPIO pin is a general-purpose input/output connection that code can use to read or send a signal.     |
| ③           | ESP32-WROOM-32E    | The module under the silver cover contains the ESP32 chip that runs the blink loop.                                                                                             |
| ④           | USB-to-UART bridge | A chip that translates between the computer’s USB connection and the ESP32’s serial connection. On the physical board, this lets messages such as `Blink 1` reach the computer. |
| ⑤           | Boot button        | Used with reset to put the ESP32 into a mode where a computer can install firmware, the software stored on the board.                                                           |
| ⑥           | USB-to-UART port   | The socket for the USB cable. It carries power and data. The socket is where the cable plugs in, and the bridge in ④ handles the translation.                                   |
| ⑦           | EN button          | The reset button. Pressing and releasing it restarts the ESP32 and runs the program again.                                                                                      |

**Two different uses of “2”** — The red ② in the photo labels the entire connector. The `2` in `Pin(2, Pin.OUT)` selects **GPIO 2**, one particular signal pin. Look for **D2** near the lower right edge of the board in the Wokwi screenshot.

[Espressif board reference and original photograph](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html)

## My sketch

```text
ESP32 runs my code
        ↓
GPIO 2 sends an on/off signal
        ↓
LED lights up or goes dark
```

## My code · main.py

```python
import time
from machine import Pin

print("Hello, ESP32!")

led = Pin(2, Pin.OUT)
counter = 0

while True:
    led.on()
    time.sleep(2)
    led.off()
    time.sleep(0.5)
    counter += 1
    print("Blink", counter)
```

## Follow one blink

| Point in the loop | What happens                                                                                       |
| ----------------- | -------------------------------------------------------------------------------------------------- |
| Start             | `led.on()` sets GPIO 2 high. The LED lights up.                                                    |
| Next 2 seconds    | `time.sleep(2)` pauses the program. The LED stays on.                                              |
| Next 0.5 seconds  | `led.off()` sets the pin low. The LED stays dark during `time.sleep(0.5)`.                         |
| End of the cycle  | `counter += 1` adds one to the count. `print` displays it, and `while True` starts the loop again. |

**One full blink takes about 2.5 seconds** because the loop includes both waits. The two-second setting controls how long the light stays on.

## Reading my Wokwi screenshot

The board appears above the black **serial monitor**, where the program prints text. The screenshot shows the red power light and the blue LED lit. The monitor shows `Hello, ESP32!` once and the numbered lines from `Blink 1` through `Blink 9`. Each numbered line marks a completed on-and-off cycle.

## My reflection

**What I learned**

_The ESP32 is a small computer I can program with MicroPython to control hardware. When i changed the first pause to two seconds, the LED stayed on longer small changes but the experience of learning it was fun and worth it._

**My experience**

_It took me a while to understand what an ESP32 was. Seeing the LED respind to change I made in the code helped it click. I like learning this way because I can try something small and see what happens._
