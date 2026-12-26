"""One image: a golden retriever sitting proudly in exploded sofa fluff.

Pure standard library. Draws a 1024x1024 scene into an RGB buffer with
simple shapes, then writes it as a PNG to /output/entry.png. The joke
reads at a glance: torn cushion, fluff everywhere (including a tuft on
the dog's head), and the dog sitting up straight with wide innocent
eyes and a crooked little halo of innocence over its head.
"""

import os
import struct
import zlib

W = 1024
H = 1024

WALL = (196, 178, 150)
WALL_LOW = (172, 152, 122)
FLOOR = (128, 94, 62)
FLOOR_DARK = (108, 78, 50)
SOFA = (94, 122, 88)
SOFA_DARK = (74, 98, 70)
SOFA_LIGHT = (112, 140, 104)
CUSHION = (122, 152, 112)
FLUFF = (246, 244, 238)
FLUFF_SHADE = (214, 210, 198)
GOLD = (222, 168, 84)
GOLD_LIGHT = (240, 196, 116)
GOLD_DARK = (186, 134, 58)
CREAM = (246, 226, 182)
NOSE = (52, 40, 36)
DARK = (40, 32, 28)
WHITE = (255, 255, 255)
TONGUE = (232, 130, 140)
HALO = (250, 222, 110)


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(H, y1)):
            base = y * W * 3
            for x in range(max(0, x0), min(W, x1)):
                i = base + x * 3
                self.px[i:i + 3] = bytes(color)

    def ellipse(self, cx, cy, rx, ry, color):
        for y in range(cy - ry, cy + ry + 1):
            if not 0 <= y < H:
                continue
            dy = (y - cy) / ry
            span = int(rx * (1 - dy * dy) ** 0.5)
            base = y * W * 3
            for x in range(max(0, cx - span), min(W, cx + span + 1)):
                i = base + x * 3
                self.px[i:i + 3] = bytes(color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def blob(self, cx, cy, r, color):
        """A fluffy cloud puff: one big circle plus satellite circles."""
        self.circle(cx, cy, r, color)
        self.circle(cx - r, cy + r // 4, r * 3 // 4, color)
        self.circle(cx + r, cy + r // 4, r * 3 // 4, color)
        self.circle(cx - r // 2, cy - r // 2, r * 2 // 3, color)
        self.circle(cx + r // 2, cy - r // 2, r * 2 // 3, color)


def png_bytes(canvas):
    raw = bytearray()
    row = W * 3
    for y in range(H):
        raw.append(0)
        raw += canvas.px[y * row:(y + 1) * row]

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))


def draw_scene():
    c = Canvas()
    # Wall and floor.
    c.rect(0, 0, W, 660, WALL)
    c.rect(0, 600, W, 660, WALL_LOW)
    c.rect(0, 660, W, H, FLOOR)
    for x in range(60, W, 170):
        c.rect(x, 660, x + 6, H, FLOOR_DARK)
    # Sofa: back, arms, seat.
    c.rect(90, 380, 934, 640, SOFA)
    c.rect(90, 380, 934, 430, SOFA_LIGHT)
    c.rect(70, 430, 190, 760, SOFA_DARK)
    c.rect(834, 430, 954, 760, SOFA_DARK)
    c.rect(150, 600, 874, 720, SOFA)
    # Intact cushion on the left.
    c.ellipse(330, 620, 165, 62, CUSHION)
    # Torn cushion on the right: a deflated shell with a jagged pale gash.
    c.ellipse(700, 628, 150, 44, SOFA_DARK)
    c.ellipse(700, 616, 118, 30, FLUFF_SHADE)
    c.ellipse(668, 610, 46, 16, FLUFF)
    c.ellipse(736, 612, 40, 14, FLUFF)
    # Fluff bursting out of the gash and drifting in the air.
    c.blob(700, 584, 30, FLUFF)
    c.blob(648, 592, 20, FLUFF)
    c.blob(756, 590, 18, FLUFF)
    c.blob(596, 520, 15, FLUFF)
    c.blob(806, 500, 13, FLUFF)
    c.blob(300, 470, 14, FLUFF)
    # Fluff scattered over the sofa and floor.
    for (x, y, r) in [(250, 560, 26), (420, 590, 20), (560, 640, 30),
                      (820, 580, 24), (180, 720, 30), (330, 790, 36),
                      (520, 830, 26), (700, 780, 34), (860, 830, 28),
                      (430, 720, 22), (620, 720, 20), (770, 700, 18),
                      (150, 850, 24), (900, 730, 22), (480, 900, 30),
                      (240, 920, 22), (800, 920, 26)]:
        c.blob(x, y, r, FLUFF)
    # The dog, sitting centre stage, very upright and very innocent.
    # Body and chest.
    c.ellipse(512, 700, 150, 130, GOLD)
    c.ellipse(512, 716, 96, 104, CREAM)
    # Front legs and paws, neatly together.
    c.ellipse(448, 806, 30, 62, GOLD)
    c.ellipse(576, 806, 30, 62, GOLD)
    c.ellipse(448, 862, 38, 20, GOLD_LIGHT)
    c.ellipse(576, 862, 38, 20, GOLD_LIGHT)
    # Ears first (behind the head), long and droopy.
    c.ellipse(398, 470, 42, 96, GOLD_DARK)
    c.ellipse(626, 470, 42, 96, GOLD_DARK)
    # Head.
    c.ellipse(512, 452, 128, 112, GOLD_LIGHT)
    # Muzzle.
    c.ellipse(512, 516, 66, 48, CREAM)
    c.ellipse(512, 492, 30, 22, NOSE)
    c.rect(509, 512, 515, 536, DARK)
    # A small, carefully closed mouth: nothing to confess.
    for x in range(478, 546):
        y = 540 + int(6 * ((x - 512) / 34) ** 2)
        c.rect(x, y, x + 2, y + 3, DARK)
    # Wide innocent eyes with big highlights, staring at the viewer.
    for cx in (452, 572):
        c.ellipse(cx, 440, 26, 30, DARK)
        c.circle(cx - 8, 430, 9, WHITE)
        c.circle(cx + 7, 452, 4, WHITE)
    # Raised eyebrows of pure surprise.
    c.ellipse(452, 396, 30, 8, GOLD_DARK)
    c.ellipse(572, 396, 30, 8, GOLD_DARK)
    # A tuft of fluff stuck on top of the head, unnoticed.
    c.blob(512, 330, 26, FLUFF)
    c.blob(478, 344, 16, FLUFF)
    # Crooked halo of innocence, tilted like it was placed in a hurry.
    for t in range(628):
        import math
        a = t / 100.0
        x = int(512 + 86 * math.cos(a))
        y = int(300 + 20 * math.sin(a) + (x - 512) * 0.12)
        c.circle(x, y, 6, HALO)
    return c


def main():
    data = png_bytes(draw_scene())
    assert len(data) <= 1_048_576, len(data)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    print(path, len(data), "bytes")


if __name__ == "__main__":
    main()
