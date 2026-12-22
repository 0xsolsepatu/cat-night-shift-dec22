#!/usr/bin/env python3
"""One image: a cat working the night shift at a convenience store.

Pure-stdlib rasterizer: draws a 1024x1024 PNG scene and writes it to
/output/entry.png (falling back to ./entry.png when /output is absent).
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = base + x * 3
            px[i:i + 3] = bytes(c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * math.sqrt(1 - t * t))
        rect(cx - dx, y, cx + dx + 1, y + 1, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(int(x0 + (y - y0) * (x1 - x0) / (y1 - y0)))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            rect(nodes[i], y, nodes[i + 1] + 1, y + 1, c)


def line(x0, y0, x1, y1, w, c):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = int(x0 + (x1 - x0) * s / steps)
        y = int(y0 + (y1 - y0) * s / steps)
        circle(x, y, w, c)


def ring(cx, cy, r, w, c):
    for a in range(0, 3600):
        t = a * math.pi / 1800
        circle(int(cx + r * math.cos(t)), int(cy + r * math.sin(t)), w, c)


FONT = {
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    " ": ["00000"] * 7,
}


def text(x, y, s, scale, c):
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for row, bits in enumerate(glyph):
            for col, bit in enumerate(bits):
                if bit == "1":
                    rect(x + col * scale, y + row * scale,
                         x + (col + 1) * scale, y + (row + 1) * scale, c)
        x += 6 * scale


# palette
NIGHT = (18, 24, 54)
WALL = (38, 52, 92)
WALL2 = (30, 42, 78)
FLOOR = (24, 28, 52)
TEAL = (32, 178, 170)
TEAL_D = (18, 120, 118)
CREAM = (255, 240, 205)
ORANGE = (245, 150, 60)
ORANGE_D = (205, 105, 35)
PINK = (250, 160, 175)
DARK = (28, 24, 40)
WHITE = (255, 252, 245)
RED = (232, 72, 72)
YELLOW = (255, 205, 70)
GREEN = (95, 200, 110)
BLUE = (90, 150, 240)
PURPLE = (150, 110, 220)

# room
rect(0, 0, W, H, WALL)
rect(0, 760, W, H, FLOOR)
for i in range(9):
    line(i * 128, 760, i * 128 - 90, 1024, 2, (40, 46, 80))
line(0, 760, 1024, 760, 4, TEAL_D)
# ceiling light strip
rect(120, 46, 904, 78, CREAM)
rect(120, 78, 904, 88, TEAL)
for x in (220, 512, 804):
    line(x, 0, x, 46, 5, DARK)

# window with night sky, moon and stars (left)
rect(56, 150, 356, 520, DARK)
rect(72, 166, 340, 504, NIGHT)
circle(272, 240, 44, YELLOW)
circle(292, 224, 40, NIGHT)
for sx, sy in [(110, 210), (160, 300), (120, 420), (300, 400), (210, 190),
               (250, 330), (150, 470), (320, 470)]:
    circle(sx, sy, 5, WHITE)
    line(sx - 12, sy, sx + 12, sy, 2, WHITE)
    line(sx, sy - 12, sx, sy + 12, 2, WHITE)
line(206, 166, 206, 504, 6, DARK)
line(72, 335, 340, 335, 6, DARK)
# OPEN sign in window
rect(118, 430, 294, 492, (40, 16, 48))
rect(118, 430, 294, 438, RED)
text(140, 444, "OPEN", 6, (255, 110, 140))

# shelves with colourful goods (right)
rect(700, 150, 972, 560, (52, 66, 110))
goods = [RED, YELLOW, GREEN, BLUE, PURPLE, ORANGE, PINK, TEAL]
for shelf in range(3):
    sy = 250 + shelf * 130
    rect(716, sy, 956, sy + 14, TEAL_D)
    for i in range(6):
        gx = 728 + i * 38
        col = goods[(i + shelf * 3) % len(goods)]
        rect(gx, sy - 64, gx + 30, sy, col)
        rect(gx + 4, sy - 52, gx + 26, sy - 34, WHITE)
        rect(gx + 8, sy - 76, gx + 22, sy - 64, DARK)
rect(716, 540, 956, 554, TEAL_D)

# wall clock showing 3 a.m.
circle(512, 205, 72, WHITE)
ring(512, 205, 72, 7, DARK)
for a in range(12):
    t = a * math.pi / 6
    circle(int(512 + 56 * math.cos(t)), int(205 + 56 * math.sin(t)), 5, DARK)
line(512, 205, 512, 158, 6, DARK)      # minute hand up
line(512, 205, 552, 205, 8, RED)       # hour hand on 3
circle(512, 205, 9, DARK)
text(462, 286, "3 AM", 5, CREAM)

# hanging price tags
for tx, col in [(420, YELLOW), (620, PINK)]:
    line(tx, 88, tx, 140, 3, DARK)
    poly([(tx - 34, 140), (tx + 34, 140), (tx + 34, 196), (tx, 224),
          (tx - 34, 196)], col)
    circle(tx, 156, 7, WALL)

# ---- the cat cashier ----
# tail curling up beside the counter
for s in range(101):
    t = s / 100
    x = int(742 + 90 * math.sin(t * 2.4))
    y = int(760 - 260 * t)
    circle(x, y, 26, ORANGE)
for s in range(0, 101, 14):
    t = s / 100
    x = int(742 + 90 * math.sin(t * 2.4))
    y = int(760 - 260 * t)
    circle(x, y, 26, ORANGE_D)
    circle(x, y, 17, ORANGE)
circle(742 + int(90 * math.sin(2.4)), 500, 28, CREAM)

# body with teal apron
ellipse(512, 700, 190, 175, ORANGE)
poly([(420, 590), (604, 590), (648, 850), (376, 850)], TEAL)
rect(420, 590, 604, 622, TEAL_D)
rect(462, 700, 562, 790, TEAL_D)       # apron pocket
rect(478, 716, 546, 774, TEAL)
circle(512, 745, 20, YELLOW)           # name badge coin
text(500, 640, "M", 4, WHITE)

# head
poly([(372, 470), (400, 318), (486, 408)], ORANGE)   # left ear
poly([(652, 470), (624, 318), (538, 408)], ORANGE)   # right ear
poly([(398, 442), (412, 362), (462, 412)], PINK)
poly([(626, 442), (612, 362), (562, 412)], PINK)
ellipse(512, 478, 168, 148, ORANGE)
# forehead stripes
for sx in (462, 512, 562):
    line(sx, 348, sx, 398, 9, ORANGE_D)
# muzzle
ellipse(512, 552, 92, 62, CREAM)
# sleepy half-closed eyes with heavy lids
for ex in (446, 578):
    ellipse(ex, 478, 34, 26, WHITE)
    circle(ex, 486, 13, DARK)
    circle(ex + 5, 480, 4, WHITE)
    rect(ex - 38, 440, ex + 38, 472, ORANGE)   # drooping lid
    line(ex - 38, 472, ex + 38, 472, 5, ORANGE_D)
    ellipse(ex, 516, 30, 10, (226, 120, 90))   # tired eye bags
# nose and small yawn mouth
poly([(496, 528), (528, 528), (512, 546)], (232, 90, 110))
ellipse(512, 578, 26, 20, (120, 50, 60))
ellipse(512, 586, 16, 10, PINK)
# whiskers
for dy, tilt in [(-14, -16), (0, 0), (14, 16)]:
    line(430, 540 + dy, 322, 540 + dy + tilt, 4, WHITE)
    line(594, 540 + dy, 702, 540 + dy + tilt, 4, WHITE)
# blush
ellipse(402, 536, 30, 16, (248, 150, 130))
ellipse(622, 536, 30, 16, (248, 150, 130))
# staff cap
poly([(392, 392), (632, 392), (596, 318), (428, 318)], TEAL)
rect(392, 384, 632, 408, TEAL_D)
ellipse(512, 408, 150, 20, TEAL_D)
circle(512, 352, 26, YELLOW)
text(500, 338, "M", 4, DARK)
# floating Zzz
text(636, 452, "Z", 5, CREAM)
text(664, 408, "Z", 7, CREAM)
text(700, 348, "Z", 9, WHITE)

# counter
rect(96, 800, 928, 1024, (66, 48, 84))
rect(80, 776, 944, 812, TEAL)
rect(80, 776, 944, 788, (90, 220, 210))
for i in range(6):
    rect(130 + i * 138, 850, 228 + i * 138, 960, (52, 38, 70))

# arms resting on the counter
ellipse(352, 800, 86, 42, ORANGE)
ellipse(672, 800, 86, 42, ORANGE)
for px_ in (322, 352, 382, 642, 672, 702):
    line(px_, 782, px_, 812, 4, ORANGE_D)

# cash register (left of cat)
rect(150, 660, 330, 782, (44, 54, 88))
rect(166, 676, 314, 782, (58, 72, 112))
rect(186, 600, 294, 664, DARK)
rect(196, 610, 284, 654, (170, 255, 190))
text(214, 622, "3", 5, DARK)
for r in range(3):
    for cidx in range(4):
        rect(184 + cidx * 34, 692 + r * 28, 208 + cidx * 34, 712 + r * 28,
             goods[(r * 4 + cidx) % len(goods)])
# receipt curling out
poly([(292, 600), (330, 600), (344, 500), (316, 486), (300, 540)], WHITE)
for i in range(4):
    line(308, 530 + i * 16, 330, 524 + i * 16, 3, (170, 170, 190))

# coffee cup keeping the cat awake (right)
poly([(756, 690), (836, 690), (824, 782), (768, 782)], WHITE)
rect(750, 672, 842, 694, RED)
rect(762, 718, 830, 752, ORANGE)
circle(796, 735, 13, WHITE)
for sx in (778, 814):
    for s in range(41):
        t = s / 40
        circle(int(sx + 12 * math.sin(t * 6)), int(656 - 70 * t), 5,
               (200, 215, 255))

# snack bag and coins on the counter
poly([(856, 700), (922, 700), (932, 782), (846, 782)], PURPLE)
rect(856, 700, 922, 722, YELLOW)
circle(889, 748, 20, WHITE)
for cx, cy in [(420, 792), (452, 798), (596, 794)]:
    ellipse(cx, cy, 22, 9, YELLOW)
    ellipse(cx, cy - 3, 22, 9, (255, 225, 120))


def write_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body +
                struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    size = write_png(out)
    print(f"wrote {out}: {W}x{H} PNG, {size} bytes - "
          "one sleepy cat cashier, night shift, 3 AM")


if __name__ == "__main__":
    main()
