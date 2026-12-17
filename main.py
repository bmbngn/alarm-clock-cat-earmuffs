#!/usr/bin/env python3
"""Megaphone, bells, sweat -- the cat brought earmuffs.

One original square 1024x1024 caption-free picture, drawn
procedurally with the Python standard library only and written to
/output/entry.png (an optional first argument overrides the path for
local testing). Gate: whole PNG, 1024x1024, at most 1 MiB. There is
no text of any kind in the picture: no caption, no letters, no
numerals on the clock face (tick marks only), not even sleep Z's --
the cat's dream is a fish in a thought bubble instead.

The frozen moment, readable at thumbnail size in one glance:
  * Left: a round twin-bell alarm clock throwing everything it has
    at the job. Bells rattling with motion arcs, eyes squeezed shut,
    mouth wide open mid-shout, sweat drops flying, one arm flailing
    and the other holding a megaphone right up to the cat's ear.
  * Right: an enormous orange cat curled on a purple cushion,
    blissfully asleep through all of it -- closed curved eyes, a
    small contented smile, rosy cheek, tail wrapped round its paws.
  * The twist that explains the failure: the cat is wearing fluffy
    teal earmuffs. The megaphone's sound arcs bounce straight off
    the near earmuff in a little star burst, and the cat dreams on
    about a fish.

Presentation: two large saturated subjects (coral-red clock, orange
cat) against a warm cream wall and teal rug, ink outlines on every
main shape so the frantic-versus-blissful contrast survives thumbnail
size. One simple scene, no clutter: a tipped empty cup by the
clock's feet is the only prop, the last thing it tried.

Rendering: RGB buffer at 2x supersampling, scanline span fills,
circle-stamped thick lines, 2x2 box downsample, hand-written PNG
encoder (zlib + struct). Deterministic bytes on every run.
"""

import math
import struct
import sys
import zlib

W = H = 1024
SS = 2
BW, BH = W * SS, H * SS

INK = (56, 36, 40)
WALL_T = (255, 226, 182)
WALL_B = (255, 204, 152)
GLOW = (255, 242, 205)
FLOOR = (244, 164, 110)
RUG = (0, 150, 150)
RUG_D = (0, 118, 122)
CUSHION = (128, 96, 208)
CUSHION_D = (104, 74, 182)
CAT = (248, 142, 42)
CAT_D = (214, 102, 24)
CAT_L = (255, 176, 92)
CREAM = (255, 240, 214)
PINK = (255, 140, 160)
BLUSH = (255, 164, 150)
CLOCK = (238, 72, 72)
CLOCK_D = (204, 48, 56)
FACE = (255, 246, 224)
GOLD = (255, 196, 48)
GOLD_D = (232, 162, 28)
TEAL = (0, 168, 176)
TEAL_D = (0, 128, 138)
WHITE = (255, 255, 255)
MOUTH = (140, 40, 48)
SWEAT = (110, 200, 255)

buf = bytearray(BW * BH * 3)


def _span(y, x0, x1, col):
    if y < 0 or y >= BH:
        return
    x0 = max(0, int(x0))
    x1 = min(BW - 1, int(x1))
    if x1 < x0:
        return
    row = (y * BW + x0) * 3
    buf[row:row + (x1 - x0 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0 * SS), int(y1 * SS)):
        _span(y, x0 * SS, x1 * SS, col)


def ellipse(cx, cy, rx, ry, col, outline=0):
    if outline:
        ellipse(cx, cy, rx + outline, ry + outline, INK)
    for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        t = ((yy / SS) - cy) / ry
        if abs(t) >= 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _span(yy, (cx - dx) * SS, (cx + dx) * SS, col)


def circle(cx, cy, r, col, outline=0):
    ellipse(cx, cy, r, r, col, outline)


def rrect(x0, y0, x1, y1, r, col, outline=0):
    if outline:
        rrect(x0 - outline, y0 - outline, x1 + outline, y1 + outline,
              r + outline, INK)
    rect(x0 + r, y0, x1 - r, y1, col)
    rect(x0, y0 + r, x1, y1 - r, col)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, col)


def poly(points, col, outline=0):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        xs = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(yy, xs[i] * SS, xs[i + 1] * SS, col)
    if outline:
        for i in range(len(points)):
            line(points[i], points[(i + 1) % len(points)], outline, INK)


def line(p, q, width, col):
    dist = math.hypot(q[0] - p[0], q[1] - p[1])
    steps = max(1, int(dist * SS / 2))
    for i in range(steps + 1):
        t = i / steps
        circle(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t,
               width / 2, col)


def arc(cx, cy, r, a0, a1, width, col, ry=None):
    ry = r if ry is None else ry
    steps = max(8, int(abs(a1 - a0) * r / 3))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(a), cy + ry * math.sin(a), width / 2, col)


def star(cx, cy, r, col):
    pts = []
    for i in range(16):
        a = math.pi * i / 8
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    poly(pts, col, outline=5)


def background():
    # Warm cream wall, soft glow disc behind the pair, peach floor,
    # teal rug with a darker ring, purple cushion for the cat.
    for yy in range(BH):
        t = yy / BH
        col = tuple(int(WALL_T[i] + (WALL_B[i] - WALL_T[i]) * t)
                    for i in range(3))
        _span(yy, 0, BW - 1, col)
    circle(530, 500, 445, GLOW)
    rect(0, 842, W, H, FLOOR)
    line((0, 842), (W, 842), 7, INK)
    ellipse(540, 908, 492, 118, RUG, outline=7)
    arc(540, 908, 420, 0.15, math.pi - 0.15, 12, RUG_D, ry=92)
    ellipse(706, 852, 332, 96, CUSHION, outline=7)
    arc(706, 852, 292, 0.2, math.pi - 0.2, 11, CUSHION_D, ry=74)
    for dx in (-220, -110, 0, 110, 220):
        circle(706 + dx, 884, 9, CUSHION_D)


def cat():
    # Enormous orange cat curled asleep on the cushion, right side.
    # Tail wrapped round the front first, cream tip, dark stripes.
    tail = [(940, 800), (900, 884), (770, 922), (612, 910), (520, 866)]
    for i in range(len(tail) - 1):
        line(tail[i], tail[i + 1], 78, INK)
    for i in range(len(tail) - 1):
        line(tail[i], tail[i + 1], 64, CAT)
    circle(512, 862, 36, CREAM, outline=6)
    for tx, ty in ((884, 872), (790, 908), (680, 916)):
        arc(tx, ty, 30, 2.7, 5.5, 13, CAT_D)

    # Body and cream belly patch, back stripes.
    ellipse(706, 756, 312, 202, CAT, outline=8)
    ellipse(700, 812, 196, 128, CREAM)
    for dx, dy in ((150, -128), (228, -84), (268, -18)):
        arc(706 + dx, 756 + dy, 44, -0.4, 1.9, 15, CAT_D)
    # Tucked front paws under the chin.
    ellipse(560, 852, 74, 42, CAT_L, outline=6)
    ellipse(672, 862, 74, 42, CAT_L, outline=6)
    for px in (560, 672):
        for dx in (-28, 0, 28):
            line((px + dx, 826), (px + dx, 850), 7, INK)

    # Ears, then the big round head resting toward the clock.
    poly([(540, 566), (512, 428), (640, 500)], CAT, outline=8)
    poly([(770, 566), (798, 428), (670, 500)], CAT, outline=8)
    poly([(552, 536), (540, 468), (612, 510)], PINK)
    poly([(758, 536), (770, 468), (698, 510)], PINK)
    circle(655, 655, 170, CAT, outline=8)
    for dx in (-52, 0, 52):
        line((655 + dx, 512), (655 + dx, 556), 15, CAT_D)

    # Blissful sleeping face: closed curved eyes, rosy cheek, small
    # nose, contented smile, whiskers drooping in sleep.
    ellipse(655, 716, 104, 70, CREAM)
    ellipse(548, 700, 38, 23, BLUSH)
    ellipse(762, 700, 38, 23, BLUSH)
    for ex in (590, 720):
        arc(ex, 638, 34, math.pi * 0.12, math.pi * 0.88, 12, INK)
    poly([(636, 692), (674, 692), (655, 714)], PINK, outline=5)
    arc(655, 716, 34, math.pi * 0.15, math.pi * 0.85, 10, INK)
    for sgn in (-1, 1):
        for dy, tilt in ((-8, 14), (12, 30)):
            line((655 + sgn * 76, 700 + dy),
                 (655 + sgn * 196, 700 + dy + tilt), 7, WHITE)

    # The twist: fluffy teal earmuffs. Band over the head, two big
    # discs over the ears, cream fluff trim round each disc.
    arc(655, 640, 168, math.pi * 1.08, math.pi * 1.92, 26, INK, ry=176)
    arc(655, 640, 168, math.pi * 1.08, math.pi * 1.92, 17, TEAL_D,
        ry=176)
    for ex in (502, 808):
        ellipse(ex, 606, 54, 70, TEAL, outline=7)
        ellipse(ex, 606, 36, 50, TEAL_D)
        for i in range(10):
            a = 2 * math.pi * i / 10
            circle(ex + 54 * math.cos(a), 606 + 70 * math.sin(a), 13,
                   CREAM)

    # Dream bubble rising from the cat: a fish, no letters anywhere.
    circle(806, 452, 17, WHITE, outline=5)
    circle(842, 408, 25, WHITE, outline=5)
    ellipse(862, 298, 126, 92, WHITE, outline=7)
    ellipse(848, 298, 62, 36, TEAL)
    poly([(902, 298), (952, 262), (952, 334)], TEAL_D, outline=6)
    circle(820, 288, 8, INK)
    arc(848, 298, 40, -1.1, 1.1, 8, TEAL_D, ry=30)
    for bx, by in ((792, 330), (806, 352)):
        circle(bx, by, 7, SWEAT)


def clock():
    cx, cy = 232, 592
    # Legs and shoes first, one foot stamping with effort.
    line((172, 726), (152, 810), 24, INK)
    line((292, 726), (324, 810), 24, INK)
    ellipse(146, 824, 46, 21, TEAL_D, outline=6)
    ellipse(334, 824, 46, 21, TEAL_D, outline=6)
    # Flailing left arm thrown wide, fingers splayed, clear of the bell.
    line((96, 620), (50, 516), 30, INK)
    line((96, 620), (50, 516), 20, CLOCK)
    circle(48, 502, 24, FACE, outline=6)
    for dx, dy in ((-26, -26), (-8, -38), (14, -34), (28, -12)):
        line((48, 502), (48 + dx, 502 + dy), 11, INK)
    # Twin bells rattling on top, hammer between them, handle arc,
    # motion arcs showing how hard they are shaking.
    arc(cx, 452, 96, math.pi * 1.12, math.pi * 1.88, 15, INK, ry=66)
    for bx in (138, 326):
        circle(bx, 440, 60, GOLD, outline=7)
        arc(bx, 440, 42, math.pi * 1.15, math.pi * 1.7, 11, GOLD_D)
    circle(cx, 424, 19, CLOCK_D, outline=6)
    arc(138, 440, 88, 2.5, 4.1, 10, INK)
    arc(138, 440, 112, 2.6, 4.0, 10, INK)
    arc(326, 440, 88, -1.0, 0.65, 10, INK)
    arc(326, 440, 112, -0.9, 0.55, 10, INK)

    # Round coral body, cream face, tick marks only (no numerals),
    # hands at seven o'clock sharp.
    circle(cx, cy, 158, CLOCK, outline=8)
    circle(cx, cy, 128, FACE, outline=6)
    for i in range(12):
        a = math.pi * i / 6
        r1 = 104 if i % 3 == 0 else 112
        line((cx + r1 * math.cos(a), cy + r1 * math.sin(a)),
             (cx + 120 * math.cos(a), cy + 120 * math.sin(a)), 9, INK)
    line((cx, cy), (cx, cy - 92), 15, INK)
    line((cx, cy), (cx - 54, cy + 62), 17, INK)
    circle(cx, cy, 17, GOLD, outline=5)

    # Desperate shouting face over the dial: squeezed-shut eyes,
    # angled brows, flushed cheeks, mouth wide open.
    for ex, sgn in ((176, 1), (288, -1)):
        line((ex - 24 * sgn, 522), (ex + 20 * sgn, 542), 12, INK)
        line((ex + 20 * sgn, 542), (ex - 24 * sgn, 562), 12, INK)
        line((ex - 28 * sgn, 498), (ex + 24 * sgn, 514), 13, INK)
    circle(152, 622, 25, BLUSH)
    circle(312, 622, 25, BLUSH)
    ellipse(cx, 678, 28, 37, MOUTH, outline=6)
    ellipse(cx, 696, 17, 15, PINK)
    # Sweat drops flying off in every direction.
    for sx, sy, tilt in ((66, 652, -18), (376, 520, 20), (352, 372, 14)):
        poly([(sx + tilt, sy - 34), (sx - 17, sy + 12),
              (sx + 17, sy + 12)], SWEAT, outline=5)
        circle(sx, sy + 12, 17, SWEAT)

    # Right arm stretched out holding a megaphone right up to the
    # cat's near earmuff; sound arcs bounce off it in a star burst.
    line((368, 636), (392, 584), 30, INK)
    line((368, 636), (392, 584), 20, CLOCK)
    poly([(366, 528), (440, 466), (440, 642), (366, 580)], TEAL,
         outline=7)
    ellipse(440, 554, 25, 88, TEAL_D, outline=6)
    ellipse(440, 554, 13, 64, INK)
    rrect(352, 578, 384, 626, 9, GOLD, outline=6)
    arc(452, 566, 36, -0.75, 0.75, 10, GOLD_D)
    arc(452, 566, 60, -0.7, 0.7, 10, GOLD_D)
    star(488, 540, 30, GOLD)

    # The last thing it tried: a tipped empty cup and its spill.
    ellipse(452, 888, 62, 16, (150, 92, 52))
    poly([(366, 814), (424, 828), (416, 884), (358, 870)], WHITE,
         outline=6)
    ellipse(396, 848, 30, 12, (150, 92, 52))
    arc(424, 856, 22, -1.2, 1.2, 9, INK)


def encode_png():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * BW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            raw += bytes((r // 4, g // 4, b // 4))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    background()
    cat()
    clock()
    png = encode_png()
    if len(png) > 1048576:
        raise ValueError(f"gate fail: {len(png)} bytes over 1 MiB")
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    with open(out, "wb") as fh:
        fh.write(png)
    print(f"wrote {W}x{H} PNG, {len(png)} bytes to {out}")


if __name__ == "__main__":
    main()
