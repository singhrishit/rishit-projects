"""Driver for a 16x2 LCD (JHD 162A) with a PCF8574 I2C adapter on its back.

The adapter's 8 outputs are wired to the LCD like this:
    bit 0 = RS, bit 1 = RW, bit 2 = E, bit 3 = backlight, bits 4-7 = D4-D7
"""
import time

RS = 0x01
ENABLE = 0x04
BACKLIGHT = 0x08


def find_lcd(i2c):
    """Return the address of the first PCF8574 adapter, or None."""
    for address in i2c.scan():
        # PCF8574 chips use 0x20-0x27, PCF8574A chips use 0x38-0x3F
        if 0x20 <= address <= 0x27 or 0x38 <= address <= 0x3F:
            return address
    return None


class I2cLcd:
    COLUMNS = 16
    ROWS = 2

    def __init__(self, i2c, address):
        self.i2c = i2c
        self.address = address
        time.sleep_ms(50)  # The LCD needs a moment after power-on
        # Standard wake-up sequence, ending in 4-bit mode
        for nibble, wait_ms in ((0x30, 5), (0x30, 1), (0x30, 1), (0x20, 1)):
            self._send_nibble(nibble, 0)
            time.sleep_ms(wait_ms)
        self._send(0x28, 0)  # 4-bit, 2 lines, small font
        self._send(0x0C, 0)  # Display on, cursor hidden
        self._send(0x06, 0)  # Move right after each letter
        self.clear()

    def _send_nibble(self, high_bits, mode):
        value = (high_bits & 0xF0) | mode | BACKLIGHT
        # The LCD reads the data when Enable goes from on to off
        self.i2c.writeto(self.address, bytes([value | ENABLE]))
        self.i2c.writeto(self.address, bytes([value]))

    def _send(self, value, mode):
        self._send_nibble(value, mode)
        self._send_nibble(value << 4, mode)

    def clear(self):
        self._send(0x01, 0)
        time.sleep_ms(2)

    def write_line(self, row, text):
        """Write text on row 0 or 1, padded or cut to exactly 16 letters."""
        if not 0 <= row < self.ROWS:
            raise ValueError("row must be 0 or 1")
        text = text[: self.COLUMNS]
        text += " " * (self.COLUMNS - len(text))
        self._send(0x80 | (0x40 * row), 0)
        for letter in text:
            self._send(ord(letter), RS)
