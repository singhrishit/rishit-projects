"""Step 1: is the Pico alive? Blinks the small green light on the board."""
from machine import Pin
import time

led = Pin(25, Pin.OUT)  # The Pico H's built-in LED is on GP25

print("Blinking! Press Stop in Thonny to end.")
while True:
    led.toggle()
    time.sleep(0.5)
