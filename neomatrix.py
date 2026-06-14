# Driver for an 8x8 WS2812B matrix.
#
# Callers use logical coordinates: (0,0) top-left, x right, y down. _index maps
# those to strip order, accounting for the panel's serpentine wiring and flips.

import machine
import neopixel


class NeoMatrix:
    def __init__(self, pin, width=8, height=8,
                 serpentine=True, flip_x=False, flip_y=False, brightness=0.15):
        self.width = width
        self.height = height
        self.serpentine = serpentine
        self.flip_x = flip_x
        self.flip_y = flip_y
        self.brightness = brightness
        self.np = neopixel.NeoPixel(machine.Pin(pin), width * height)

    def _index(self, x, y):
        row, col = y, x
        if self.flip_y:
            row = self.height - 1 - row
        if self.flip_x:
            col = self.width - 1 - col
        if self.serpentine and (row % 2 == 1):   # odd rows are wired right-to-left
            col = self.width - 1 - col
        return row * self.width + col

    def _scale(self, color):
        b = self.brightness
        return (int(color[0] * b), int(color[1] * b), int(color[2] * b))

    def set(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.np[self._index(x, y)] = self._scale(color)

    def clear(self):
        self.np.fill((0, 0, 0))

    def show(self):
        self.np.write()
