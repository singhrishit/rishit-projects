"""Runs the Pico code against a pretend LCD. Not needed on the Pico itself.

On a computer with MicroPython:  micropython tests/test_pico.py
"""
import sys
import time

sys.path[:0] = ["pico", "pico/lib"]


class FakeLcdBus:
    """Decodes the I2C bytes the way a PCF8574 + HD44780 LCD would."""

    devices = [0x27]
    last = None

    def __init__(self, *args, **kwargs):
        self.pins = (kwargs["sda"].number, kwargs["scl"].number)
        self.previous = 0
        self.four_bit = False
        self.high = None
        self.memory = {}
        self.cursor = 0
        FakeLcdBus.last = self

    def scan(self):
        return self.devices

    def writeto(self, address, data):
        assert address in self.devices
        for byte in data:
            assert byte & 0x08, "backlight must stay on"
            assert not byte & 0x02, "must never be in read mode"
            if self.previous & 0x04 and not byte & 0x04:
                self.latch(self.previous >> 4, self.previous & 1)
            self.previous = byte

    def latch(self, nibble, rs):
        if not self.four_bit:
            self.four_bit = nibble == 2
        elif self.high is None:
            self.high = nibble
        else:
            value, self.high = self.high << 4 | nibble, None
            if rs:
                self.memory[self.cursor] = chr(value)
                self.cursor += 1
            elif value & 0x80:
                self.cursor = value & 0x7F
            elif value == 1:
                self.memory, self.cursor = {}, 0

    def row(self, number):
        return "".join(self.memory.get(0x40 * number + c, " ") for c in range(16))


class FakePin:
    OUT = 1

    def __init__(self, number, mode=None):
        self.number = number

    def toggle(self):
        pass


class FakeAdc:
    def __init__(self, channel):
        assert channel == 4

    def read_u16(self):
        return 14021  # 0.706 V, which the RP2040 datasheet says is 27 C


class FakeMachine:
    I2C, Pin, ADC = FakeLcdBus, FakePin, FakeAdc


class Finished(Exception):
    pass


class FakeTime:
    """A clock that starts just before ticks_ms wraps, and stops the loop."""

    def __init__(self, loops):
        self.now, self.loops = time.ticks_add(0, -4500), loops

    def ticks_ms(self):
        return self.now

    ticks_diff = staticmethod(time.ticks_diff)
    ticks_add = staticmethod(time.ticks_add)

    def sleep(self, seconds):
        self.now = time.ticks_add(self.now, int(seconds * 1000))
        if seconds == 1:
            self.loops -= 1
            if self.loops == 0:
                raise Finished


sys.modules["machine"] = FakeMachine
import main
from i2c_lcd import I2cLcd, find_lcd


def run_main():
    main.time = FakeTime(5)
    try:
        main.main()
    except Finished:
        pass


# The full program shows the right text, even across a clock wrap-around
run_main()
bus = FakeLcdBus.last
assert bus.pins == (4, 5)
assert bus.row(0) == "Chip: 27.0 C    ", bus.row(0)
assert bus.row(1) == "Time: 4 s       ", bus.row(1)

# Long text is cut, and short text wipes what was there before
lcd = I2cLcd(bus, 0x27)
lcd.write_line(0, "This is far too long for it")
assert bus.row(0) == "This is far too "
lcd.write_line(0, "Hi")
assert bus.row(0) == "Hi" + " " * 14

# Both adapter chips are found, other devices are ignored
FakeLcdBus.devices = [0x68, 0x3F]
assert find_lcd(bus) == 0x3F

# With no display connected, the program still runs
FakeLcdBus.devices = []
run_main()
print("All tests passed")
