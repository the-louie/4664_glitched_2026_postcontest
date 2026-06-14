# Old-school rotating wireframe cube for an 8x8 WS2812B matrix.
#
# The 8 cube vertices are rotated around all three axes each frame, projected to
# the screen with perspective, and the 12 edges drawn with Bresenham lines. Edges
# are depth-shaded (nearer = brighter) for a sense of 3D. Chunky at 8x8, but it's
# the classic vector-demoscene look.

import math
import time
import config
from neomatrix import NeoMatrix

# Cube corners at (+-1, +-1, +-1); index = bit pattern of (x, y, z) signs.
VERTS = (
    (-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
    (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1),
)
EDGES = (
    (0, 1), (1, 2), (2, 3), (3, 0),     # back face
    (4, 5), (5, 6), (6, 7), (7, 4),     # front face
    (0, 4), (1, 5), (2, 6), (3, 7),     # connecting edges
)


def main(run_secs=None, fps=30, speed=1.0, dist=4.5, fscale=10.0):
    W, H = config.MATRIX_WIDTH, config.MATRIX_HEIGHT
    m = NeoMatrix(config.DATA_PIN, W, H,
                  serpentine=config.SERPENTINE, flip_x=config.FLIP_X,
                  flip_y=config.FLIP_Y, brightness=config.BRIGHTNESS)
    ocx, ocy = (W - 1) / 2.0, (H - 1) / 2.0
    sin, cos = math.sin, math.cos

    # Per-pixel depth shading, normalised per frame: front-most pixel = full
    # brightness, back-most = BACK_BRI, linear in between. zmin/zr are set each
    # frame before any line() call.
    BACK_BRI = 0.6
    zmin = 0.0
    zr = 1.0

    def line(x0, y0, x1, y1, z0, z1):
        dx = abs(x1 - x0)
        dyabs = abs(y1 - y0)
        dy = -dyabs
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        steps = dx if dx > dyabs else dyabs
        n = 0
        while True:
            if 0 <= x0 < W and 0 <= y0 < H:
                z = z0 if steps == 0 else z0 + (z1 - z0) * n / steps
                bri = 1.0 - (1.0 - BACK_BRI) * (z - zmin) / zr   # front=1.0, back=BACK_BRI
                c = int(255 * bri)
                m.set(x0, y0, (0, c, c))
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy
            n += 1

    ax = ay = az = 0.0
    dax, day, daz = 0.031 * speed, 0.019 * speed, 0.013 * speed

    deadline = None if run_secs is None else time.ticks_add(time.ticks_ms(), int(run_secs * 1000))
    frame_ms = 1000 // fps
    frames = 0
    start = time.ticks_ms()
    while True:
        fstart = time.ticks_ms()
        m.clear()

        sax, cax = sin(ax), cos(ax)
        say, cay = sin(ay), cos(ay)
        saz, caz = sin(az), cos(az)

        proj = []
        zs = []
        for (x, y, z) in VERTS:
            y1 = y * cax - z * sax          # rotate X
            z1 = y * sax + z * cax
            x2 = x * cay + z1 * say         # rotate Y
            z2 = -x * say + z1 * cay
            x3 = x2 * caz - y1 * saz        # rotate Z
            y3 = x2 * saz + y1 * caz
            d = z2 + dist
            proj.append((int(ocx + fscale * x3 / d + 0.5),
                         int(ocy + fscale * y3 / d + 0.5)))
            zs.append(z2)

        zmin = min(zs)
        zmax = max(zs)
        zr = zmax - zmin
        if zr < 1e-6:
            zr = 1e-6
        for (a, b) in EDGES:
            x0, y0 = proj[a]
            x1, y1 = proj[b]
            line(x0, y0, x1, y1, zs[a], zs[b])       # depth-shaded cyan
        m.show()

        ax += dax
        ay += day
        az += daz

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
        print("cube: %d frames in %.2fs = %.1f fps" % (frames, elapsed, frames / elapsed))


if __name__ == "__main__":
    main()
