#!/usr/bin/env python3
"""Grandpa Napping Through His Own Birthday Surprise.

A warm flat illustration drawn procedurally with the Python standard
library only: a pixel buffer, simple shape rasterisers, and a PNG
encoder built on zlib/struct. Writes /output/entry.png (1024x1024).
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)

# palette
INK = (58, 38, 44)
WALL = (255, 231, 196)
WALL2 = (255, 214, 165)
FLOOR = (183, 106, 72)
FLOOR2 = (160, 88, 60)
RED = (232, 72, 85)
TEAL = (32, 164, 168)
YELLOW = (255, 196, 64)
PINK = (255, 128, 171)
PURPLE = (139, 92, 246)
GREEN = (88, 190, 110)
BLUE = (70, 130, 230)
CREAM = (255, 248, 235)
SKIN = (255, 203, 164)
SKIN2 = (240, 178, 132)
SKIN3 = (196, 132, 92)
WHITE = (255, 255, 255)
CHAIR = (178, 58, 72)
CHAIR2 = (150, 42, 58)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    y0, y1 = max(0, int(y0)), min(H, int(y1))
    row = bytes(c) * max(0, x1 - x0)
    for y in range(y0, y1):
        i = (y * W + x0) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, c, outline=None, ow=7):
    for y in range(int(cy - ry - ow), int(cy + ry + ow) + 1):
        for x in range(int(cx - rx - ow), int(cx + rx + ow) + 1):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                px(x, y, c)
            elif outline and d <= ((rx + ow) / rx) ** 2 and \
                    ((x - cx) / (rx + ow)) ** 2 + ((y - cy) / (ry + ow)) ** 2 <= 1.0:
                px(x, y, outline)


def circle(cx, cy, r, c, outline=None, ow=7):
    ellipse(cx, cy, r, r, c, outline, ow)


def poly(points, c, outline=None, ow=6):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    for y in range(int(min(ys)) - ow, int(max(ys)) + ow + 1):
        for x in range(int(min(xs)) - ow, int(max(xs)) + ow + 1):
            inside = False
            j = len(points) - 1
            for i in range(len(points)):
                xi, yi = points[i]
                xj, yj = points[j]
                if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                px(x, y, c)
    if outline:
        for i in range(len(points)):
            line(points[i], points[(i + 1) % len(points)], outline, ow)


def line(p, q, c, w=6):
    x0, y0 = p
    x1, y1 = q
    steps = max(1, int(math.hypot(x1 - x0, y1 - y0)))
    r = w / 2
    for s in range(steps + 1):
        t = s / steps
        cx, cy = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        for y in range(int(cy - r), int(cy + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    px(x, y, c)


def arc(cx, cy, rx, ry, a0, a1, c, w=7):
    steps = 60
    prev = None
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        pt = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev, pt, c, w)
        prev = pt


def rrect(x0, y0, x1, y1, r, c, outline=None, ow=7):
    rect(x0 + r, y0, x1 - r, y1, c)
    rect(x0, y0 + r, x1, y1 - r, c)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, c)
    if outline:
        line((x0 + r, y0), (x1 - r, y0), outline, ow)
        line((x0 + r, y1), (x1 - r, y1), outline, ow)
        line((x0, y0 + r), (x0, y1 - r), outline, ow)
        line((x1, y0 + r), (x1, y1 - r), outline, ow)
        arc(x0 + r, y0 + r, r, r, math.pi, 1.5 * math.pi, outline, ow)
        arc(x1 - r, y0 + r, r, r, 1.5 * math.pi, 2 * math.pi, outline, ow)
        arc(x0 + r, y1 - r, r, r, 0.5 * math.pi, math.pi, outline, ow)
        arc(x1 - r, y1 - r, r, r, 0, 0.5 * math.pi, outline, ow)


def party_hat(cx, cy, c, tilt=0, size=1.0):
    """Cone hat; tilt shifts the tip sideways."""
    w, h = 52 * size, 105 * size
    tip = (cx + tilt, cy - h)
    poly([(cx - w, cy), (cx + w, cy), tip], c, INK, 6)
    # stripes
    for t in (0.35, 0.62):
        y = cy - h * t
        half = w * (1 - t)
        mid = cx + tilt * t
        line((mid - half + 4, y), (mid + half - 4, y), WHITE, int(11 * size))
    circle(tip[0], tip[1], 17 * size, YELLOW, INK, 5)
    ellipse(cx, cy, w, 13 * size, WHITE, INK, 5)


def balloon(cx, cy, rx, ry, c, string_to):
    # wavy string first
    prev = (cx, cy + ry + 12)
    for s in range(1, 41):
        t = s / 40
        x = cx + (string_to[0] - cx) * t + math.sin(t * 9) * 14 * (1 - t)
        y = cy + ry + 12 + (string_to[1] - cy - ry - 12) * t
        line(prev, (x, y), INK, 4)
        prev = (x, y)
    ellipse(cx, cy, rx, ry, c, INK, 7)
    ellipse(cx - rx * 0.35, cy - ry * 0.35, rx * 0.28, ry * 0.32, WHITE)
    poly([(cx - 13, cy + ry + 2), (cx + 13, cy + ry + 2), (cx, cy + ry + 20)], c, INK, 5)


def face(cx, cy, r, skin, hair, mood="grin"):
    circle(cx, cy, r, skin, INK, 7)
    # hair cap
    arc(cx, cy - r * 0.08, r * 0.98, r * 0.92, math.pi * 1.02, math.pi * 1.98, hair, int(r * 0.42))
    # eyes: wide surprised dots with white
    for dx in (-0.36, 0.36):
        circle(cx + dx * r, cy - r * 0.05, r * 0.17, WHITE, INK, 4)
        circle(cx + dx * r, cy - r * 0.02, r * 0.08, INK)
    # raised brows
    for dx in (-0.36, 0.36):
        arc(cx + dx * r, cy - r * 0.34, r * 0.2, r * 0.14, math.pi * 1.1, math.pi * 1.9, INK, 6)
    # cheeks
    ellipse(cx - r * 0.55, cy + r * 0.3, r * 0.2, r * 0.13, (255, 160, 150))
    ellipse(cx + r * 0.55, cy + r * 0.3, r * 0.2, r * 0.13, (255, 160, 150))
    if mood == "grin":  # open shouting-then-frozen mouth
        ellipse(cx, cy + r * 0.42, r * 0.3, r * 0.36, (120, 40, 50), INK, 6)
        ellipse(cx, cy + r * 0.58, r * 0.18, r * 0.15, PINK)
        rect(cx - r * 0.28, cy + r * 0.1, cx + r * 0.28, cy + r * 0.26, WHITE)
    elif mood == "shush":
        ellipse(cx, cy + r * 0.45, r * 0.16, r * 0.2, (120, 40, 50), INK, 5)
    else:  # stifled giggle: wavy line
        prev = None
        for s in range(31):
            t = s / 30
            pt = (cx - r * 0.35 + r * 0.7 * t, cy + r * 0.45 + math.sin(t * 12) * r * 0.07)
            if prev:
                line(prev, pt, INK, 7)
            prev = pt


def draw():
    # ---- room ----
    rect(0, 0, W, 790, WALL)
    rect(0, 790, W, H, FLOOR)
    for i in range(6):
        line((0, 830 + i * 40), (W, 830 + i * 40), FLOOR2, 5)
    line((0, 790), (W, 790), INK, 8)
    # rug
    ellipse(512, 925, 400, 82, (250, 205, 130), INK, 7)
    ellipse(512, 925, 310, 58, (244, 160, 120))
    # ---- garland banner across the top ----
    cols = [RED, TEAL, YELLOW, PINK, PURPLE, GREEN, BLUE]
    for strand, (ybase, sag) in enumerate(((26, 78), (96, 60))):
        prev = None
        pts = []
        for s in range(61):
            t = s / 60
            x = -20 + 1064 * t
            y = ybase + sag * math.sin(t * math.pi)
            pts.append((x, y))
            if prev:
                line(prev, (x, y), INK, 5)
            prev = (x, y)
        n = 11
        for i in range(n):
            t = (i + 0.5) / n
            x = -20 + 1064 * t
            y = ybase + sag * math.sin(t * math.pi)
            slope = sag * math.pi * math.cos(t * math.pi) / 1064
            poly([(x - 34, y - slope * 34), (x + 34, y + slope * 34), (x, y + 66)],
                 cols[(i + strand * 3) % len(cols)], INK, 5)

    # ---- balloons both sides ----
    balloon(105, 300, 72, 92, RED, (180, 700))
    balloon(205, 215, 62, 80, TEAL, (210, 700))
    balloon(88, 480, 58, 74, YELLOW, (185, 715))
    balloon(920, 300, 72, 92, PURPLE, (845, 700))
    balloon(820, 210, 62, 80, PINK, (815, 700))
    balloon(938, 480, 58, 74, GREEN, (840, 715))

    # ---- family hiding: left, peeking from behind a plant ----
    # woman with shush finger (left)
    face(238, 520, 62, SKIN2, (70, 40, 30), "shush")
    party_hat(238, 468, TEAL, tilt=-16, size=0.85)
    # arm up with finger to lips: sleeve + hand + finger
    line((300, 655), (268, 592), TEAL, 38)
    circle(262, 582, 20, SKIN2, INK, 6)
    line((252, 578), (240, 545), SKIN2, 13)   # index finger up to lips
    line((252, 578), (240, 545), INK, 4)

    # kid peeking over sofa back, far left
    face(118, 648, 48, SKIN, (40, 30, 30), "grin")
    party_hat(118, 608, YELLOW, tilt=14, size=0.7)

    # ---- family hiding: right, man behind door edge + girl ----
    face(792, 515, 62, SKIN3, (30, 26, 26), "grin")
    party_hat(792, 463, RED, tilt=18, size=0.85)
    # raised hand frozen mid-wave
    line((738, 640), (706, 545), BLUE, 38)
    circle(702, 532, 21, SKIN3, INK, 6)
    for dx, dy in ((-16, -34), (0, -40), (16, -34)):
        line((702, 522), (702 + dx, 522 + dy), SKIN3, 11)

    face(905, 650, 48, SKIN, (120, 60, 30), "giggle")
    party_hat(905, 610, PINK, tilt=-14, size=0.7)
    # hands over mouth stifling giggle
    circle(888, 688, 17, SKIN, INK, 5)
    circle(922, 688, 17, SKIN, INK, 5)

    # ---- sofa backs hiding the kids' bodies ----
    # left sofa back in front of kid
    rrect(-30, 700, 205, 1024, 40, TEAL, INK, 8)
    rrect(8, 742, 168, 880, 30, (38, 186, 190), INK, 6)
    # right sofa back in front of girl
    rrect(820, 700, 1054, 1024, 40, PURPLE, INK, 8)
    rrect(856, 742, 1016, 880, 30, (160, 120, 250), INK, 6)
    # shirt torsos connected to the heads, tucked behind cake / sofa
    poly([(188, 712), (198, 600), (278, 600), (288, 712)], TEAL, INK, 7)
    poly([(742, 712), (752, 600), (832, 600), (842, 712)], BLUE, INK, 7)
    # redraw shush hand in front of shoulder
    line((300, 655), (268, 592), TEAL, 38)
    circle(262, 582, 20, SKIN2, INK, 6)
    line((250, 580), (242, 548), SKIN2, 13)

    # ---- grandpa's big armchair (centre) ----
    rrect(330, 400, 694, 880, 70, CHAIR, INK, 9)          # back
    rrect(368, 438, 656, 820, 55, CHAIR2, INK, 6)         # inner back
    for bx in (440, 512, 584):                            # tuft buttons
        for by in (520, 620, 720):
            circle(bx, by, 9, CHAIR, INK, 4)
    rrect(300, 640, 420, 900, 48, CHAIR, INK, 9)          # left arm
    rrect(604, 640, 724, 900, 48, CHAIR, INK, 9)          # right arm
    ellipse(360, 655, 60, 34, (205, 84, 98), INK, 6)
    ellipse(664, 655, 60, 34, (205, 84, 98), INK, 6)
    rrect(380, 800, 644, 905, 36, (205, 84, 98), INK, 8)  # seat cushion
    rect(360, 900, 392, 955, (90, 55, 40))
    rect(632, 900, 664, 955, (90, 55, 40))

    # ---- grandpa asleep, slumped, head tilted ----
    # legs: bent knees + slippers sticking out front (seated, not standing)
    poly([(445, 845), (505, 845), (498, 938), (432, 938)], (86, 96, 140), INK, 7)
    poly([(520, 845), (580, 845), (596, 938), (534, 938)], (86, 96, 140), INK, 7)
    ellipse(470, 858, 46, 34, (102, 114, 162), INK, 6)   # knees
    ellipse(556, 858, 46, 34, (102, 114, 162), INK, 6)
    ellipse(452, 952, 54, 24, RED, INK, 7)   # slippers
    ellipse(578, 952, 54, 24, RED, INK, 7)
    ellipse(452, 942, 42, 15, (245, 110, 120))
    ellipse(578, 942, 42, 15, (245, 110, 120))
    # belly / cardigan, sunk low into the seat
    ellipse(512, 715, 132, 142, (62, 140, 110), INK, 8)
    ellipse(512, 742, 94, 106, (84, 168, 132))
    line((512, 605), (512, 850), INK, 6)
    for by in (655, 712, 768, 820):
        circle(512, by, 10, YELLOW, INK, 4)
    # arms draped along the chair arms, hands limp on top
    line((428, 648), (366, 668), (62, 140, 110), 52)
    line((596, 648), (658, 668), (62, 140, 110), 52)
    ellipse(358, 672, 34, 24, SKIN, INK, 6)
    ellipse(666, 672, 34, 24, SKIN, INK, 6)
    # head slumped low and to his left (viewer right), chin near chest
    hx, hy = 548, 492
    circle(hx - 88, hy + 6, 24, SKIN, INK, 6)   # ear
    circle(hx, hy, 92, SKIN, INK, 8)
    # white hair puffs at sides + bald top shine
    circle(hx - 82, hy - 38, 34, WHITE, INK, 6)
    circle(hx + 84, hy - 30, 32, WHITE, INK, 6)
    circle(hx - 70, hy - 72, 26, WHITE, INK, 6)
    ellipse(hx + 18, hy - 58, 34, 18, (255, 224, 196))
    # big white beard
    ellipse(hx + 6, hy + 78, 78, 72, WHITE, INK, 7)
    ellipse(hx + 6, hy + 108, 52, 48, WHITE)
    # nose
    circle(hx + 8, hy + 22, 20, SKIN2, INK, 6)
    # closed eyes: peaceful downward arcs + bushy white brows
    arc(hx - 42, hy - 18, 26, 16, math.pi * 0.12, math.pi * 0.88, INK, 8)
    arc(hx + 52, hy - 14, 26, 16, math.pi * 0.12, math.pi * 0.88, INK, 8)
    arc(hx - 42, hy - 34, 30, 15, math.pi * 1.08, math.pi * 1.92, WHITE, 15)
    arc(hx + 52, hy - 30, 30, 15, math.pi * 1.08, math.pi * 1.92, WHITE, 15)
    # rosy cheeks, small contented mouth peeking in beard
    ellipse(hx - 62, hy + 34, 22, 14, (255, 160, 150))
    ellipse(hx + 74, hy + 38, 22, 14, (255, 160, 150))
    arc(hx + 8, hy + 52, 20, 13, math.pi * 0.15, math.pi * 0.85, INK, 7)
    # glasses slipped down nose
    arc(hx - 42, hy - 2, 34, 34, 0, 2 * math.pi, INK, 5)
    arc(hx + 52, hy + 2, 34, 34, 0, 2 * math.pi, INK, 5)
    line((hx - 8, hy - 2), (hx + 18, hy + 2), INK, 5)
    # tilted party hat on grandpa
    party_hat(hx - 28, hy - 82, RED, tilt=52, size=1.05)

    # ---- big Zzz floating up-right from his head ----
    def zee(x, y, s, c):
        for col, wdt in ((WHITE, int(s * 0.42)), (c, int(s * 0.24))):
            line((x, y), (x + s, y), col, wdt)
            line((x + s, y), (x, y + s), col, wdt)
            line((x, y + s), (x + s, y + s), col, wdt)
    zee(655, 378, 42, PURPLE)
    zee(700, 302, 58, BLUE)
    zee(752, 205, 80, PURPLE)

    # ---- birthday cake on a table, front-left of chair ----
    # table
    rect(150, 905, 330, 928, (120, 76, 52))
    line((150, 905), (330, 905), INK, 6)
    rect(178, 928, 200, 990, (100, 62, 44))
    rect(282, 928, 304, 990, (100, 62, 44))
    # plate + tiers
    ellipse(240, 902, 108, 20, WHITE, INK, 6)
    rrect(152, 818, 328, 900, 16, PINK, INK, 7)
    rrect(176, 748, 304, 824, 14, CREAM, INK, 7)
    # icing drips
    for dx in range(-70, 75, 28):
        ellipse(240 + dx, 752, 15, 20, PINK)
        ellipse(240 + dx, 822, 15, 18, WHITE)
    # cherries
    for dx in (-52, 0, 52):
        circle(240 + dx, 806, 13, RED, INK, 5)
        circle(240 + dx, 736, 11, RED, INK, 5)
    # candles with flames
    for i, dx in enumerate((-58, -20, 20, 58)):
        cx = 240 + dx
        rect(cx - 7, 676, cx + 7, 742, cols[i % len(cols)])
        line((cx - 7, 676), (cx - 7, 742), INK, 4)
        line((cx + 7, 676), (cx + 7, 742), INK, 4)
        ellipse(cx, 656, 11, 19, YELLOW, INK, 5)
        ellipse(cx, 663, 5, 10, (255, 140, 40))

    # ---- gift boxes front-right ----
    rrect(700, 880, 812, 985, 10, TEAL, INK, 7)
    rect(746, 880, 766, 985, YELLOW)
    line((746, 880), (746, 985), INK, 4)
    line((766, 880), (766, 985), INK, 4)
    ellipse(736, 868, 26, 16, YELLOW, INK, 5)
    ellipse(778, 868, 26, 16, YELLOW, INK, 5)
    rrect(812, 915, 900, 990, 10, RED, INK, 7)
    rect(846, 915, 864, 990, WHITE)
    line((846, 915), (846, 990), INK, 4)
    line((864, 915), (864, 990), INK, 4)

    # ---- confetti everywhere ----
    rng = random.Random(20261224)
    for _ in range(170):
        x = rng.uniform(20, 1004)
        y = rng.uniform(120, 820)
        if 320 < x < 710 and 360 < y < 900:
            continue  # keep grandpa/chair clean
        if any((x - fx) ** 2 + (y - fy) ** 2 < 85 ** 2
               for fx, fy in ((238, 520), (792, 515), (118, 648), (905, 650))):
            continue  # keep family faces clean
        c = cols[rng.randrange(len(cols))]
        a = rng.uniform(0, math.pi)
        ln = rng.uniform(12, 24)
        line((x, y), (x + ln * math.cos(a), y + ln * math.sin(a)), c, 7)


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png")


if __name__ == "__main__":
    main()
