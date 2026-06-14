# Old-school "Matrix" digital-rain effect for an 8x8 WS2812B matrix.
#
# Each column runs an independent falling drop: a bright near-white head with a
# green tail that fades out behind it. Drops have random speeds, tail lengths and
# start gaps so the columns fall out of sync. When a drop's tail clears the bottom
# it respawns above the top after a random gap.

import time
import random
import config
from neomatrix import NeoMatrix

HEAD = (190, 255, 190)   # bright, slightly white-green leading pixel
TAIL = (0, 255, 0)       # green tail, faded by distance from the head


def main(run_secs=None, fps=30, tail_min=5, tail_max=8,
         speed_min=0.2, speed_max=0.55):
    W, H = config.MATRIX_WIDTH, config.MATRIX_HEIGHT
    m = NeoMatrix(config.DATA_PIN, W, H,
                  serpentine=config.SERPENTINE, flip_x=config.FLIP_X,
                  flip_y=config.FLIP_Y, brightness=config.BRIGHTNESS)
    rnd = random.random

    def respawn(c):
        c[0] = -rnd() * H              # start above the top (random gap)
        c[1] = speed_min + (speed_max - speed_min) * rnd()
        c[2] = int(tail_min + (tail_max - tail_min + 1) * rnd())
        c[3] = 0.8 + 0.4 * rnd()       # per-drop brightness/intensity (+-20%)

    # Each column: [head_y, speed, tail_len, brightness].
    cols = []
    for _ in range(W):
        c = [0.0, 0.0, 0, 0.0]
        respawn(c)
        c[0] = rnd() * H              # spread initial heads across the screen
        cols.append(c)

    deadline = None if run_secs is None else time.ticks_add(time.ticks_ms(), int(run_secs * 1000))
    frame_ms = 1000 // fps
    frames = 0
    start = time.ticks_ms()
    while True:
        fstart = time.ticks_ms()
        m.clear()
        for x in range(W):
            c = cols[x]
            head = c[0]
            tail = c[2]
            bri = c[3]
            hy = int(head)
            for k in range(tail + 1):
                py = hy - k
                if 0 <= py < H:
                    if k == 0:
                        hr = int(HEAD[0] * bri)
                        hg = int(HEAD[1] * bri)
                        hb = int(HEAD[2] * bri)
                        m.set(x, py, (hr if hr < 255 else 255,
                                      hg if hg < 255 else 255,
                                      hb if hb < 255 else 255))
                    else:
                        f = 1.0 - k / (tail + 1)     # fade toward the tail end
                        g = int(255 * f * bri)
                        gc = g if g < 255 else 255
                        if k == 1:
                            w = int(gc * 0.2)         # 20% white tint just behind the head
                            m.set(x, py, (w, gc, w))
                        else:
                            m.set(x, py, (0, gc, 0))
            c[0] = head + c[1]
            if head - tail >= H:                     # tail fully past the bottom
                respawn(c)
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
        print("matrixrain: %d frames in %.2fs = %.1f fps" % (frames, elapsed, frames / elapsed))


if __name__ == "__main__":
    main()
