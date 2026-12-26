"""Wordless picture: a proud cat beside an overturned flowerpot.

Standard library only; renders a 1024x1024 PNG to /output/entry.png.
No words anywhere: a grey tabby sits tall with its chin up and its
eyes half closed in serene denial, one paw resting on the rim of the
flowerpot lying on its side next to it, soil spilled in a fan across
the floorboards and the flower itself flopped over, still in the pot.
"""

import math
import os
import struct
import zlib

N = 1024

WALL = (214, 199, 172)
SKIRT = (188, 168, 138)
FLOOR = (156, 116, 76)
PLANK = (138, 100, 62)
POT = (178, 96, 58)
POT_DARK = (150, 78, 46)
SOIL = (84, 60, 40)
SOIL_LIGHT = (104, 78, 52)
LEAF = (86, 142, 74)
PETAL = (226, 110, 120)
PETAL_CORE = (246, 196, 84)
CAT = (148, 150, 158)
CAT_LIGHT = (196, 198, 204)
CAT_DARK = (110, 112, 122)
CREAM = (238, 236, 230)
NOSE = (224, 130, 140)
INK = (34, 32, 34)


class Board:
    """A flat RGB framebuffer with ellipse, box and line brushes."""

    def __init__(self):
        self.data = bytearray(N * N * 3)

    def dot(self, x, y, rgb):
        if 0 <= x < N and 0 <= y < N:
            i = (y * N + x) * 3
            self.data[i:i + 3] = bytes(rgb)

    def box(self, x0, y0, x1, y1, rgb):
        for y in range(max(0, y0), min(N, y1)):
            for x in range(max(0, x0), min(N, x1)):
                self.dot(x, y, rgb)

    def oval(self, cx, cy, rx, ry, rgb):
        for y in range(cy - ry, cy + ry + 1):
            if 0 <= y < N:
                t = (y - cy) / ry
                half = int(rx * math.sqrt(max(0.0, 1 - t * t)))
                for x in range(cx - half, cx + half + 1):
                    self.dot(x, y, rgb)

    def stroke(self, x0, y0, x1, y1, width, rgb):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.oval(x, y, width, width, rgb)

    def to_png(self, path):
        raw = bytearray()
        stride = N * 3
        for y in range(N):
            raw.append(0)
            raw += self.data[y * stride:(y + 1) * stride]

        def chunk(kind, payload):
            return (struct.pack(">I", len(payload)) + kind + payload
                    + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF))

        blob = (b"\x89PNG\r\n\x1a\n"
                + chunk(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
                + chunk(b"IEND", b""))
        with open(path, "wb") as fh:
            fh.write(blob)
        return len(blob)


def render():
    b = Board()
    # Room: wall, skirting, floorboards.
    b.box(0, 0, N, 640, WALL)
    b.box(0, 620, N, 652, SKIRT)
    b.box(0, 652, N, N, FLOOR)
    for x in range(40, N, 150):
        b.box(x, 652, x + 5, N, PLANK)
    # The spilled soil: a fan of dark earth from the pot's mouth.
    b.oval(690, 838, 210, 52, SOIL)
    b.oval(660, 824, 150, 38, SOIL_LIGHT)
    for (x, y, r) in [(520, 860, 12), (470, 838, 9), (800, 872, 11),
                      (856, 842, 8), (590, 886, 10), (740, 892, 9),
                      (430, 866, 7), (900, 880, 8)]:
        b.oval(x, y, r, r, SOIL)
    # The flowerpot on its side, mouth facing left toward the cat.
    b.oval(742, 776, 96, 84, POT)
    b.oval(668, 776, 30, 66, POT_DARK)
    b.oval(664, 776, 20, 52, SOIL)
    b.box(742, 700, 770, 852, POT)
    b.oval(770, 776, 26, 76, POT_DARK)
    # The flower, flopped out of the pot, stem bent along the floor.
    b.stroke(664, 790, 540, 842, 6, LEAF)
    b.stroke(600, 822, 566, 786, 5, LEAF)
    b.oval(560, 780, 26, 12, LEAF)
    for (dx, dy) in [(-16, -8), (16, -8), (-18, 8), (18, 8), (0, -18), (0, 16)]:
        b.oval(528 + dx, 856 + dy, 13, 13, PETAL)
    b.oval(528, 856, 10, 10, PETAL_CORE)
    # The cat, sitting tall on the left, tail curled around its paws.
    b.oval(330, 566, 52, 62, CAT)
    b.oval(330, 730, 128, 118, CAT)
    b.oval(330, 762, 82, 84, CREAM)
    # Tail sweeping round the front.
    b.stroke(452, 800, 470, 862, 16, CAT_DARK)
    b.stroke(470, 862, 420, 884, 16, CAT_DARK)
    b.stroke(420, 884, 330, 888, 15, CAT)
    # Front legs, paws together, very proper.
    b.oval(292, 800, 24, 52, CAT)
    b.oval(368, 800, 24, 52, CAT)
    b.oval(292, 850, 30, 15, CAT_LIGHT)
    b.oval(368, 850, 30, 15, CAT_LIGHT)
    # One paw reaching out to rest on the pot rim: caught, unbothered.
    b.stroke(420, 700, 560, 726, 15, CAT)
    b.oval(580, 730, 26, 18, CAT_LIGHT)
    # Ears.
    for (ex, lean) in ((252, -8), (408, 8)):
        for dy in range(0, 84):
            half = int(34 * (1 - dy / 84))
            for dx in range(-half, half + 1):
                b.dot(ex + dx + lean * dy // 84, 372 - dy, CAT)
        for dy in range(16, 58):
            half = int(16 * (1 - dy / 84))
            for dx in range(-half, half + 1):
                b.dot(ex + dx + lean * dy // 84, 372 - dy, NOSE)
    # Head held high.
    b.oval(330, 448, 118, 100, CAT)
    b.oval(330, 486, 62, 42, CREAM)
    # Tabby stripes on the forehead.
    for dx in (-30, 0, 30):
        b.box(330 + dx - 4, 372, 330 + dx + 4, 402, CAT_DARK)
    # Smug half-closed eyes: two calm downward curves.
    for ex in (278, 382):
        for dx in range(-22, 23):
            y = 446 + int(8 * (1 - (dx / 22) ** 2))
            b.box(ex + dx, y, ex + dx + 2, y + 4, INK)
    # Nose and a small, perfectly straight mouth.
    b.oval(330, 478, 13, 9, NOSE)
    b.box(300, 500, 362, 504, INK)
    # Whiskers, immaculate.
    for (x0, y0, x1, y1) in [(268, 486, 196, 472), (268, 498, 198, 500),
                             (392, 486, 464, 472), (392, 498, 462, 500)]:
        b.stroke(x0, y0, x1, y1, 1, CAT_DARK)
    # Evidence: soil specks on the outstretched paw and the white chest.
    for (x, y, r) in [(574, 724, 5), (586, 736, 4), (352, 742, 5),
                      (318, 770, 4), (366, 800, 4)]:
        b.oval(x, y, r, r, SOIL)
    return b


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    n = render().to_png(os.path.join(out_dir, "entry.png"))
    assert n <= 1_048_576, n
    print("entry.png", n, "bytes")


if __name__ == "__main__":
    main()
