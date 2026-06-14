# Parallax scrolling starfield for an 8x8 WS2812B matrix.
#
# Stars scroll horizontally across three depth layers. Far layers move slowly and
# dimly; near layers move fast and bright. The differing speeds give a parallax
# sense of depth. When a star scrolls off the left it wraps back in on the right
# at a new row.

import time
import random
import config
from neomatrix import NeoMatrix

# (speed px/frame, intensity 0..1) per layer: darker = slower. Three distinct
# brightness tiers so the layers read clearly apart.
LAYERS = (
    (0.072, 0.10),  # far  / slowest -> 10%
    (0.18, 0.35),   # mid            -> 35%
    (0.39, 0.64),   # near / fastest -> 64%
)
COUNTS = (7, 5, 2)   # stars per layer (total 14): ~50% slow / 35% medium / 15% fast


def main(run_secs=None, fps=30):
    W, H = config.MATRIX_WIDTH, config.MATRIX_HEIGHT
    m = NeoMatrix(config.DATA_PIN, W, H,
                  serpentine=config.SERPENTINE, flip_x=config.FLIP_X,
                  flip_y=config.FLIP_Y, brightness=config.BRIGHTNESS)
    rnd = random.random
    randrange = random.randrange

    # Each star: [x, y, speed, level]. Far layers first so nearer (brighter)
    # stars are drawn last and win when they share a pixel.
    stars = []
    for li in range(len(LAYERS)):
        speed, inten = LAYERS[li]
        lvl = int(255 * inten)
        for _ in range(COUNTS[li]):
            stars.append([rnd() * W, randrange(H), speed, lvl])

    deadline = None if run_secs is None else time.ticks_add(time.ticks_ms(), int(run_secs * 1000))
    frame_ms = 1000 // fps
    frames = 0
    start = time.ticks_ms()
    while True:
        fstart = time.ticks_ms()
        m.clear()
        for s in stars:
            s[0] -= s[2]
            if s[0] < 0:
                s[0] += W                 # wrap back in on the right
                s[1] = randrange(H)       # at a new row
            lvl = s[3]
            m.set(int(s[0]), s[1], (lvl, lvl, lvl))
        m.show()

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
        print("parallax: %d frames in %.2fs = %.1f fps" % (frames, elapsed, frames / elapsed))


if __name__ == "__main__":
    main()
