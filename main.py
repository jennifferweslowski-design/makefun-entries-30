"""One image: a focused Shiba Inu barista pouring latte art.

Standard library only. Paints a 1024x1024 cafe scene straight into an
RGB buffer and saves it as a PNG at /output/entry.png: a Shiba in a
green apron and a knotted headband leans over the counter, tongue
sticking out in concentration, tipping a steel pitcher so a thin
stream of milk draws a heart in the crema of a big ceramic cup.
"""

import math
import os
import struct
import zlib

SIZE = 1024

BACK = (88, 62, 48)
BACK_TOP = (104, 76, 56)
COUNTER = (146, 104, 66)
COUNTER_EDGE = (116, 80, 46)
SHIBA = (216, 138, 62)
SHIBA_PALE = (244, 224, 192)
SHIBA_DEEP = (178, 104, 44)
APRON = (58, 110, 84)
APRON_STRAP = (44, 88, 66)
BAND = (196, 60, 52)
CUP = (250, 248, 244)
CUP_SHADE = (214, 210, 202)
COFFEE = (122, 76, 44)
CREMA = (196, 142, 92)
MILK = (252, 248, 238)
STEEL = (168, 174, 182)
STEEL_DARK = (128, 134, 142)
NOSE = (46, 36, 32)
INK = (38, 30, 26)
STEAM = (232, 228, 220)


class Painter:
    def __init__(self):
        self.buf = bytearray(SIZE * SIZE * 3)

    def put(self, x, y, rgb):
        if 0 <= x < SIZE and 0 <= y < SIZE:
            i = (y * SIZE + x) * 3
            self.buf[i] = rgb[0]
            self.buf[i + 1] = rgb[1]
            self.buf[i + 2] = rgb[2]

    def box(self, x0, y0, x1, y1, rgb):
        for y in range(max(0, y0), min(SIZE, y1)):
            for x in range(max(0, x0), min(SIZE, x1)):
                self.put(x, y, rgb)

    def disc(self, cx, cy, rx, ry, rgb):
        for y in range(cy - ry, cy + ry + 1):
            if 0 <= y < SIZE:
                t = (y - cy) / ry
                half = int(rx * math.sqrt(max(0.0, 1 - t * t)))
                for x in range(cx - half, cx + half + 1):
                    self.put(x, y, rgb)

    def ring(self, cx, cy, r, width, rgb):
        for y in range(cy - r - width, cy + r + width + 1):
            for x in range(cx - r - width, cx + r + width + 1):
                d = math.hypot(x - cx, y - cy)
                if abs(d - r) <= width:
                    self.put(x, y, rgb)

    def save_png(self, path):
        stride = SIZE * 3
        raw = bytearray()
        for y in range(SIZE):
            raw.append(0)
            raw += self.buf[y * stride:(y + 1) * stride]

        def part(kind, data):
            return (struct.pack(">I", len(data)) + kind + data
                    + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + part(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
               + part(b"IDAT", zlib.compress(bytes(raw), 6))
               + part(b"IEND", b""))
        with open(path, "wb") as fh:
            fh.write(png)
        return len(png)


def paint():
    p = Painter()
    # Cafe wall with a lighter band, then the wooden counter.
    p.box(0, 0, SIZE, 560, BACK_TOP)
    p.box(0, 380, SIZE, 560, (96, 70, 52))
    p.box(0, 700, SIZE, SIZE, COUNTER)
    p.box(0, 700, SIZE, 724, COUNTER_EDGE)
    # A simple menu board behind the barista.
    p.box(660, 90, 950, 300, (66, 52, 40))
    p.box(678, 108, 932, 282, (238, 228, 204))
    for i, w in enumerate((190, 150, 210, 130)):
        p.box(700, 140 + i * 34, 700 + w, 152 + i * 34, (120, 96, 70))
    # Body in apron, leaning in from the left of the cup.
    p.disc(430, 700, 165, 145, SHIBA)
    p.disc(430, 726, 120, 112, APRON)
    p.box(398, 596, 420, 700, APRON_STRAP)
    p.box(440, 596, 462, 700, APRON_STRAP)
    p.box(310, 700, 550, 716, APRON_STRAP)
    # Pointy shiba ears.
    for (ex, flip) in ((352, -1), (508, 1)):
        for dy in range(0, 92):
            half = int(40 * (1 - dy / 92))
            for dx in range(-half, half + 1):
                p.put(ex + dx + flip * dy // 6, 268 - dy, SHIBA)
        for dy in range(20, 70):
            half = int(20 * (1 - dy / 92))
            for dx in range(-half, half + 1):
                p.put(ex + dx + flip * dy // 6, 268 - dy, SHIBA_PALE)
    # Head, cheeks and muzzle.
    p.disc(430, 380, 138, 118, SHIBA)
    p.disc(392, 448, 62, 44, SHIBA_PALE)
    p.disc(468, 448, 62, 44, SHIBA_PALE)
    p.disc(430, 462, 44, 34, SHIBA_PALE)
    p.disc(430, 440, 24, 17, NOSE)
    # Focused eyes: squeezed almost shut, staring down at the cup.
    for ex in (372, 488):
        for dx in range(-24, 25):
            y = 388 + int(7 * (dx / 24) ** 2)
            p.box(ex + dx, y, ex + dx + 2, y + 3, INK)
    # Tongue tip out at the corner of the mouth: total concentration.
    p.disc(472, 486, 13, 17, (230, 126, 138))
    # Headband with a knot.
    p.disc(430, 300, 132, 40, BAND)
    p.disc(548, 268, 17, 26, BAND)
    p.disc(572, 250, 12, 20, BAND)
    # Arm reaching out, front paw gripping a big tilted pitcher.
    for t in range(0, 60):
        p.disc(520 + t * 2, 640 - t // 3, 24, 24, SHIBA)
    p.disc(628, 606, 36, 32, SHIBA_DEEP)
    p.disc(616, 580, 74, 56, STEEL)
    p.disc(616, 540, 74, 22, STEEL_DARK)
    p.disc(580, 566, 16, 26, STEEL_DARK)
    p.ring(686, 578, 30, 8, STEEL_DARK)
    # The milk stream, thin and steady.
    for y in range(606, 668):
        wdt = 3 if y % 8 < 5 else 2
        p.box(636 - wdt, y, 640 + wdt, y + 1, MILK)
    # The big ceramic cup on the counter.
    p.disc(640, 800, 150, 96, CUP_SHADE)
    p.disc(640, 782, 150, 92, CUP)
    p.ring(782, 786, 44, 10, CUP)
    p.disc(640, 742, 128, 52, COFFEE)
    p.disc(640, 742, 116, 44, CREMA)
    # The latte heart, drawn in milk on the crema.
    p.disc(626, 730, 17, 15, MILK)
    p.disc(654, 730, 17, 15, MILK)
    for dy in range(0, 30):
        half = int(20 * (1 - dy / 30))
        for dx in range(-half, half + 1):
            p.put(640 + dx, 738 + dy, MILK)
    # Two curls of steam.
    for base_x in (600, 676):
        for t in range(0, 90):
            x = int(base_x + 16 * math.sin(t / 22.0))
            p.disc(x, 640 - t, 5, 5, STEAM)
    return p


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    n = paint().save_png(os.path.join(out_dir, "entry.png"))
    assert n <= 1_048_576, n
    print("entry.png", n, "bytes")


if __name__ == "__main__":
    main()
