# Old-school plasma effect for an 8x8 WS2812B matrix.
#
# Per frame, each pixel's value is the sum of a few sines of its position offset
# by a time-varying phase; that value indexes a cycling rainbow palette. Classic
# demoscene plasma, scaled down to 64 pixels.
#
# Speed notes for the ESP32-C3: float sin() per pixel per frame would dominate,
# so we precompute a 256-entry sine lookup table and keep all per-pixel phase
# work in integers. The palette is pre-scaled by brightness and we write straight
# into the NeoPixel buffer via precomputed strip indices, skipping per-pixel
# bounds checks and brightness math in the hot loop.

import math
import time
import config
from neomatrix import NeoMatrix

# Sine lookup table. Length is a power of two so phase wrap is a cheap & mask.
_SINBITS = 8
_SINLEN = 1 << _SINBITS            # 256
_SINMASK = _SINLEN - 1
_SIN = [math.sin(2 * math.pi * i / _SINLEN) for i in range(_SINLEN)]


def _palette(n=256):
    """Smooth rainbow: three sines 120 degrees apart, 0..255 per channel."""
    pal = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = int(128 + 127 * math.sin(a))
        g = int(128 + 127 * math.sin(a + 2 * math.pi / 3))
        b = int(128 + 127 * math.sin(a + 4 * math.pi / 3))
        pal.append((r, g, b))
    return pal


def main(run_secs=None, fps=40):
    W, H = config.MATRIX_WIDTH, config.MATRIX_HEIGHT
    m = NeoMatrix(config.DATA_PIN, W, H,
                  serpentine=config.SERPENTINE, flip_x=config.FLIP_X,
                  flip_y=config.FLIP_Y, brightness=config.BRIGHTNESS)

    # Pre-scale the palette by brightness so the hot loop writes final values.
    b = config.BRIGHTNESS
    pal = [(int(r * b), int(g * b), int(bl * b)) for (r, g, bl) in _palette(256)]
    npal = len(pal)
    # value sum spans -4..4 (four sines); map that span across the palette.
    colscale = npal / 8.0

    # Per-pixel static phase contributions (integer LUT indices). Spatial
    # frequencies chosen to look good at 8x8. cx/cy is the radial centre.
    K1, K2, K3, KD = 22, 30, 18, 26
    cx, cy = (W - 1) / 2.0, (H - 1) / 2.0
    pix = []
    for y in range(H):
        for x in range(W):
            s1 = (x * K1) & _SINMASK
            s2 = (y * K2) & _SINMASK
            s3 = ((x + y) * K3) & _SINMASK
            dist = math.sqrt((x - cx) ** 2 + (y - cy) ** 2)
            sd = int(dist * KD) & _SINMASK
            pix.append((m._index(x, y), s1, s2, s3, sd))

    np = m.np
    sin = _SIN
    mask = _SINMASK

    # Per-source time offsets advance at slightly different rates each frame so
    # the pattern never repeats on a short cycle.
    t1 = t2 = t3 = t4 = 0
    frame_ms = 1000 // fps
    deadline = None if run_secs is None else time.ticks_add(time.ticks_ms(), int(run_secs * 1000))
    frames = 0
    start = time.ticks_ms()
    while True:
        fstart = time.ticks_ms()
        for (idx, s1, s2, s3, sd) in pix:
            v = (sin[(s1 + t1) & mask] + sin[(s2 + t2) & mask] +
                 sin[(s3 + t3) & mask] + sin[(sd + t4) & mask])
            np[idx] = pal[int((v + 4.0) * colscale) & 255]
        m.show()
        frames += 1
        t1 = (t1 + 2) & mask
        t2 = (t2 + 3) & mask
        t3 = (t3 + 1) & mask
        t4 = (t4 - 2) & mask
        if deadline is not None and time.ticks_diff(time.ticks_ms(), deadline) >= 0:
            break
        dt = time.ticks_diff(time.ticks_ms(), fstart)
        if dt < frame_ms:
            time.sleep_ms(frame_ms - dt)

    elapsed = time.ticks_diff(time.ticks_ms(), start) / 1000.0
    m.clear()
    m.show()
    if elapsed > 0:
        print("plasma: %d frames in %.2fs = %.1f fps" % (frames, elapsed, frames / elapsed))


if __name__ == "__main__":
    main()
