"""SkyGazerZ - Mission Skyfall Alpha - Singularity (beta)

Shows the Pico's own temperature and the running time on the display.
The Pico runs this file by itself whenever it gets power.
"""
from machine import ADC, I2C, Pin
import time

from i2c_lcd import I2cLcd, find_lcd

led = Pin(25, Pin.OUT)
chip_temperature = ADC(4)  # Sensor inside the Pico's main chip


def read_temperature():
    """Chip temperature in Celsius. It is a rough value, not the air's."""
    volts = chip_temperature.read_u16() * 3.3 / 65535
    return 27 - (volts - 0.706) / 0.001721


def connect_display():
    i2c = I2C(0, sda=Pin(4), scl=Pin(5), freq=100_000)
    address = find_lcd(i2c)
    if address is None:
        print("No display found - printing here only. Try 2_find_display.py")
        return None
    print("Display found at", hex(address))
    return I2cLcd(i2c, address)


def main():
    lcd = connect_display()
    if lcd:
        lcd.write_line(0, "SkyGazerZ")
        lcd.write_line(1, "Skyfall Alpha")
        time.sleep(3)

    start = time.ticks_ms()
    seconds = 0
    while True:
        # Adding up differences keeps working when ticks_ms wraps around
        now = time.ticks_ms()
        elapsed = time.ticks_diff(now, start) // 1000
        seconds += elapsed
        start = time.ticks_add(start, elapsed * 1000)

        line_1 = "Chip: {:.1f} C".format(read_temperature())
        line_2 = "Time: {} s".format(seconds)
        print(line_1, "|", line_2)
        if lcd:
            lcd.write_line(0, line_1)
            lcd.write_line(1, line_2)
        led.toggle()
        time.sleep(1)


if __name__ == "__main__":
    main()
