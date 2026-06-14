# Old-school C64/Amiga "raster bars" (copper bars) for an 8x8 WS2812B matrix.
#
# Several full-width horizontal bars sweep up and down in sine motion. Each bar
# is a glossy vertical gradient (dark -> bright core -> dark) in its own colour,
# moving at a slightly different rate so the bars weave and cross. Where bars
# overlap their colours add and brighten, like real copper bars.

import math
import time
import config
from neomatrix import NeoMatrix

# Bright C64/Amiga-ish bar colours.
BARS = (
    (255, 0, 0),       # red
    (255, 180, 0),     # amber
    (0, 255, 0),       # green
    (0, 180, 255),     # cyan
    (255, 0, 200),     # magenta
)


def main(run_secs=None, fps=30, speed=0.06, amp=3.3, thickness=2.0):
    W, H = config.MATRIX_WIDTH, config.MATRIX_HEIGHT
    m = NeoMatrix(config.DATA_PIN, W, H,
                  serpentine=config.SERPENTINE, flip_x=config.FLIP_X,
                  flip_y=config.FLIP_Y, brightness=config.BRIGHTNESS)
    cy = (H - 1) / 2.0
    sin = math.sin
    nb = len(BARS)
    # Phase spreads the bars out; slightly different rates make them weave/cross.
    phase = [2 * math.pi * i / nb for i in range(nb)]
    rate = [1.0 + 0.13 * i for i in range(nb)]

    t = 0.0
    deadline = None if run_secs is None else time.ticks_add(time.ticks_ms(), int(run_secs * 1000))
    frame_ms = 1000 // fps
    frames = 0
    start = time.ticks_ms()
    while True:
        fstart = time.ticks_ms()
        m.clear()
        centers = [cy + amp * sin(t * rate[i] + phase[i]) for i in range(nb)]
        for y in range(H):
            r = g = b = 0
            for i in range(nb):
                dy = centers[i] - y
                if dy < 0:
                    dy = -dy
                if dy < thickness:
                    f = 1.0 - dy / thickness
                    f *= f                       # sharpen into a glossy highlight
                    col = BARS[i]
                    r += col[0] * f
                    g += col[1] * f
                    b += col[2] * f
            if r or g or b:
                ri = int(r) if r < 255 else 255
                gi = int(g) if g < 255 else 255
                bi = int(b) if b < 255 else 255
                color = (ri, gi, bi)
                for x in range(W):
                    m.set(x, y, color)
        m.show()

        t += speed
        frames += 1
        if deadline is not None and time.ticks_diff(time.ticks_ms(), deadline) >= 0:
            break
        dt = time.ticks_diff(time.ticks_ms(), fstart)
        if dt < frame_ms:
            time.sleep_ms(frame_ms - dt)

    elapsed = time.ticks_diff(time.ticks_ms(), start) / 1000.0
    m.clear()
    m.show()
    if elapsed > 0:
        print("rasterbars: %d frames in %.2fs = %.1f fps" % (frames, elapsed, frames / elapsed))


if __name__ == "__main__":
    main()
