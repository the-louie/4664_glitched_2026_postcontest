# Old-school fire effect for an 8x8 WS2812B matrix.
#
# A heat buffer is seeded hot along the bottom row each frame and propagates
# upward: every cell takes heat from the cell below, cooling by a random amount
# and drifting sideways as it rises, producing flickering flame licks. Heat maps
# through a black -> red -> orange -> yellow -> white palette. Same field/palette
# rendering as plasma, driven here by a cellular-automaton update.

import time
import random
import config
from neomatrix import NeoMatrix


def _fire_palette():
    """256-entry heat gradient: black -> red -> orange/yellow -> white."""
    pal = []
    for i in range(256):
        if i < 64:
            r, g, b = i * 4, 0, 0            # black -> red
        elif i < 128:
            r, g, b = 255, (i - 64) * 4, 0   # red -> yellow (orange in between)
        elif i < 192:
            r, g, b = 255, 255, (i - 128) * 4  # yellow -> white
        else:
            r, g, b = 255, 255, 255
        pal.append((r if r < 255 else 255, g if g < 255 else 255, b if b < 255 else 255))
    return pal


def main(run_secs=None, fps=6, cooling=70):
    W, H = config.MATRIX_WIDTH, config.MATRIX_HEIGHT
    m = NeoMatrix(config.DATA_PIN, W, H,
                  serpentine=config.SERPENTINE, flip_x=config.FLIP_X,
                  flip_y=config.FLIP_Y, brightness=config.BRIGHTNESS)

    b = config.BRIGHTNESS
    pal = [(int(r * b), int(g * b), int(bl * b)) for (r, g, bl) in _fire_palette()]

    # heat[r][x], r = 0 at the bottom (hottest seed) growing upward.
    heat = [[0] * W for _ in range(H)]
    # strip index for each heat cell: row r (bottom-up) -> logical y = H-1-r.
    idx = [[m._index(x, H - 1 - r) for x in range(W)] for r in range(H)]

    np = m.np
    getrandbits = random.getrandbits

    deadline = None if run_secs is None else time.ticks_add(time.ticks_ms(), int(run_secs * 1000))
    frame_ms = 1000 // fps
    frames = 0
    start = time.ticks_ms()
    while True:
        fstart = time.ticks_ms()

        # Seed the bottom row with a flickering yellow-white-hot fuel bed. Kept
        # just below pure white so white only flares as occasional sparks.
        bottom = heat[0]
        for x in range(W):
            bottom[x] = 180 + getrandbits(6)   # 180..243

        # Propagate upward with random cooling + sideways drift.
        for r in range(H - 1, 0, -1):
            row = heat[r]
            below = heat[r - 1]
            for x in range(W):
                rnd = getrandbits(6)            # 0..63
                sx = x + ((rnd >> 4) % 3) - 1   # drift -1, 0, +1
                if sx < 0:
                    sx = 0
                elif sx >= W:
                    sx = W - 1
                v = below[sx] - rnd % cooling   # cool by 0..cooling-1
                row[x] = v if v > 0 else 0

        # Render.
        for r in range(H):
            row = heat[r]
            irow = idx[r]
            for x in range(W):
                np[irow[x]] = pal[row[x]]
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
        print("fire: %d frames in %.2fs = %.1f fps" % (frames, elapsed, frames / elapsed))


if __name__ == "__main__":
    main()
