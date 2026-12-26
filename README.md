# SkyGazerZ - Mission Skyfall Alpha

Code for **Singularity (beta)**, a cube-sized satellite about as big as a
Rubik's cube, built around a Raspberry Pi Pico H.

Right now the Pico shows its chip temperature and running time on a 16x2 display.

## 1. Install Thonny on the Mac

1. Open <https://thonny.org> and pick the **macOS** download.
   Choose **Apple Silicon** for an M1 or newer Mac, or **Intel** for an older one
   (Apple menu > About This Mac tells you which).
2. Open the downloaded `.pkg` and follow the steps.
3. Open Thonny from Applications.

## 2. Put MicroPython on the Pico

1. Hold down the white **BOOTSEL** button on the Pico and plug in the USB cable.
   Let go once a drive called `RPI-RP2` appears on the Mac.
2. In Thonny, click the interpreter name in the bottom-right corner and choose
   **Configure interpreter...**
3. Choose **MicroPython (Raspberry Pi Pico)**, then click
   **Install or update MicroPython**.
4. Pick the `RPI-RP2` drive, family **RP2**, variant
   **Raspberry Pi Pico / Pico H** (not Pico W), and click **Install**.

If no drive appears, try another cable: some USB cables only charge.

## 3. Get this code and test the Pico

1. On GitHub, click **Code > Download ZIP** and unzip it.
2. In Thonny, open `pico/1_blink.py` and press the green Run button.
   The light on the Pico should blink.

No wires are needed for this step.

## 4. Connect the display

The JHD 162A is the screen. The black board on its back is most likely a
**PCF8574** I2C adapter, which cuts the wiring down to four wires. Look for that
number on its chip, and for four pins marked GND, VCC, SDA and SCL.

You need **4 female-to-female jumper wires**. **Unplug the USB cable first.**

| Display pin | Pico pin              |
|-------------|-----------------------|
| GND         | Pin 38 (GND)          |
| VCC         | Pin 36 (3V3 OUT)      |
| SDA         | Pin 6 (GP4)           |
| SCL         | Pin 7 (GP5)           |

Hold the Pico with the USB socket at the top: pins 1-20 run down the left side,
and pins 40-21 run down the right side.

> **Do not connect VCC to VBUS (5 V) with this wiring.** The adapter would pull
> SDA and SCL up to 5 V, and the Pico's pins are only made for 3.3 V.

Plug in the USB cable and run `pico/2_find_display.py`. It should find `0x27` or `0x3f`.

**The text may be faint or missing**, because this LCD is designed for 5 V. Turn
the small blue screw on the adapter slowly first. If it is still too faint, add a
**3.3 V to 5 V I2C level shifter**: then the display can use 5 V safely.

## 5. Run the satellite program

1. In Thonny, turn on **View > Files**.
2. Right-click `pico/lib` and choose **Upload to /**. This makes `/lib` on the Pico.
3. Right-click `pico/main.py` and choose **Upload to /**.
4. Open `main.py` and press Run. It also starts by itself whenever the Pico has power.

## Design checks before building

- **Breadboard:** a 400-point board is about 83 x 55 mm, but a Rubik's cube is
  about 57 mm wide, so it does not fit. Use a 170-point mini board (about
  47 x 35 mm) for small parts, or solder onto cut perfboard.
- **Ground station:** the Pico H has no Wi-Fi or radio. Sending data to a display
  on the ground needs a radio module at both ends, plus a second Pico.
- **Altitude:** an accelerometer measures landing impact, but not altitude. A
  pressure sensor such as the BME280 does, and it also covers temperature and humidity.
- **Foil:** metal foil blocks radio and GPS signals and can short-circuit wires.
  Leave the antennas uncovered and put insulation under the foil.
- **Camera:** video is too much for a Pico. Use a separate small camera board.
- **Drops:** have an adult there, keep the landing area clear of people, and test
  the parachute from low down first with a dummy of the same weight.

A good first set of parts: jumper wires, a level shifter, a BME280 and an
accelerometer such as the MPU6050.
