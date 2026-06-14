# Old-school solid (filled) rotating cube for an 8x8 WS2812B matrix.
#
# The cube is rotated on all three axes and projected with perspective. Each of
# the six faces is filled in a distinct colour (R, G, B, C, M, Y) using the
# painter's algorithm: faces are drawn far-to-near so nearer faces cover the ones
# behind them. Scaled to fill the matrix.

import math
import time
import config
from neomatrix import NeoMatrix

VERTS = (
    (-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
    (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1),
)

# Each face: (4 vertex indices in loop order, colour). Colours are RGBCMY.
FACES = (
    ((0, 1, 2, 3), (255, 0, 0)),       # back   - red
    ((4, 5, 6, 7), (0, 255, 0)),       # front  - green
    ((0, 3, 7, 4), (0, 0, 255)),       # left   - blue
    ((1, 2, 6, 5), (0, 255, 255)),     # right  - cyan
    ((0, 1, 5, 4), (255, 0, 255)),     # bottom - magenta
    ((3, 2, 6, 7), (255, 255, 0)),     # top    - yellow
)


def _in_quad(px, py, q):
    """True if integer point (px,py) is inside convex quad q (any winding)."""
    pos = neg = 0
    for i in range(4):
        x0, y0 = q[i]
        x1, y1 = q[(i + 1) & 3]
        cross = (x1 - x0) * (py - y0) - (y1 - y0) * (px - x0)
        if cross > 0:
            pos += 1
        elif cross < 0:
            neg += 1
    return pos == 0 or neg == 0


def main(run_secs=None, fps=30, speed=1.0, dist=4.5, fscale=10.0):
    W, H = config.MATRIX_WIDTH, config.MATRIX_HEIGHT
    m = NeoMatrix(config.DATA_PIN, W, H,
                  serpentine=config.SERPENTINE, flip_x=config.FLIP_X,
                  flip_y=config.FLIP_Y, brightness=config.BRIGHTNESS)
    ocx, ocy = (W - 1) / 2.0, (H - 1) / 2.0
    sin, cos = math.sin, math.cos
    floor, ceil = math.floor, math.ceil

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
        v3 = []
        for (x, y, z) in VERTS:
            y1 = y * cax - z * sax
            z1 = y * sax + z * cax
            x2 = x * cay + z1 * say
            z2 = -x * say + z1 * cay
            x3 = x2 * caz - y1 * saz
            y3 = x2 * saz + y1 * caz
            d = z2 + dist
            proj.append((ocx + fscale * x3 / d, ocy + fscale * y3 / d))
            v3.append((x3, y3, z2))

        # Back-face culling: only the (<=3) camera-facing faces are filled. The
        # cube is convex, so visible faces don't overlap -> no depth sort needed.
        for idx, color in FACES:
            a = v3[idx[0]]
            b = v3[idx[1]]
            c = v3[idx[2]]
            dd = v3[idx[3]]
            e1x, e1y, e1z = b[0] - a[0], b[1] - a[1], b[2] - a[2]
            e2x, e2y, e2z = c[0] - a[0], c[1] - a[1], c[2] - a[2]
            nx = e1y * e2z - e1z * e2y
            ny = e1z * e2x - e1x * e2z
            nz = e1x * e2y - e1y * e2x
            cxf = (a[0] + b[0] + c[0] + dd[0]) * 0.25
            cyf = (a[1] + b[1] + c[1] + dd[1]) * 0.25
            czf = (a[2] + b[2] + c[2] + dd[2]) * 0.25
            if nx * cxf + ny * cyf + nz * czf < 0:   # make the normal point outward
                nx, ny, nz = -nx, -ny, -nz
            # face -> camera (camera sits at z = -dist); skip if facing away
            if nx * (-cxf) + ny * (-cyf) + nz * (-dist - czf) <= 0:
                continue
            q = [proj[i] for i in idx]
            xs = [p[0] for p in q]
            ys = [p[1] for p in q]
            minx = max(0, int(floor(min(xs))))
            maxx = min(W - 1, int(ceil(max(xs))))
            miny = max(0, int(floor(min(ys))))
            maxy = min(H - 1, int(ceil(max(ys))))
            for py in range(miny, maxy + 1):
                for px in range(minx, maxx + 1):
                    if _in_quad(px, py, q):
                        m.set(px, py, color)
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
        print("solidcube: %d frames in %.2fs = %.1f fps" % (frames, elapsed, frames / elapsed))


if __name__ == "__main__":
    main()
