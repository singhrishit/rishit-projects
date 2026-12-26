"""Step 2: can the Pico see the display? Lists every I2C device it finds."""
from machine import I2C, Pin

i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=100_000)
found = i2c.scan()

if found:
    for address in found:
        print("Found a device at", hex(address))
    print("The display is normally 0x27 or 0x3f.")
else:
    print("Nothing found. Unplug USB, then check the four wires.")
