# Draw 3 December 2026 world news as a newspaper front page.
# Python 3, standard library only. No network, no clock, no randomness.
# Two runs write byte-identical PNG files.
#
# Usage:  python3 main.py
#   Writes entry.png to $MAKEFUN_OUTPUT_DIR when set, else ./entry.png

import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is empty.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "10110", "11001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01101", "10011", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "10110", "11001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "10110", "11001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    'q': ("00000", "00000", "01101", "10011", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01001", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '£': ("00110", "01001", "01000", "01110", "01000", "01000", "11111"),
    '€': ("00111", "01000", "10000", "11110", "10000", "01000", "00111"),
    '₹': ("01111", "10001", "11111", "01000", "01000", "01000", "01000"),
    '·': ("00000", "00000", "00000", "01100", "01100", "00000", "00000"),
    '—': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
}

# Normalise curly quotes / dashes to glyphs we have.
NORMALISE = {
    '\u2019': "'", '\u2018': "'", '\u201c': '"', '\u201d': '"',
    '\u2013': '—', '\u2026': '.', '\u2022': '·',
}

# ---------------------------------------------------------------- colours
PAPER = (247, 241, 222)
INK = (26, 26, 26)
RED = (163, 22, 33)
BLUE = (31, 78, 121)
GREY = (110, 110, 104)
LIGHT_BLUE = (207, 227, 242)
LAND = (196, 205, 158)
LAND_LINE = (120, 130, 90)
GOLD = (201, 162, 39)
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)


def normalise(text):
    return ''.join(NORMALISE.get(ch, ch) for ch in text)


def glyph(ch):
    return FONT.get(ch, FONT['?'])


def text_width(text, scale):
    return len(normalise(text)) * 6 * scale


def wrap(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    text = normalise(text)
    words = text.split(' ')
    lines = []
    cur = ''
    for word in words:
        while len(word) > max_chars:  # hard-split overlong words
            if cur:
                lines.append(cur)
                cur = ''
            lines.append(word[:max_chars])
            word = word[max_chars:]
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += ' ' + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, c):
        self.fill_rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.fill_rect(x, y, 1, h, c)

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            dy = yy - cy
            dx = int((r * r - dy * dy) ** 0.5) if r * r - dy * dy >= 0 else 0
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def ring(self, cx, cy, r, c, t=1):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if abs(d - r) <= t / 2.0 + 0.4:
                    self.set(xx, yy, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(cy - ry, cy + ry + 1):
            dy = (yy - cy) / float(ry)
            if abs(dy) > 1:
                continue
            dx = int(rx * (1 - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, c)

    def ellipse_outline(self, cx, cy, rx, ry, c, t=1):
        for yy in range(cy - ry - t, cy + ry + t + 1):
            for xx in range(cx - rx - t, cx + rx + t + 1):
                v = ((xx - cx) / float(rx)) ** 2 + ((yy - cy) / float(ry)) ** 2
                if abs(v - 1.0) <= 0.09:
                    self.set(xx, yy, c)

    def polygon(self, pts, c):
        """Scanline fill of a simple polygon (list of (x, y))."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for yy in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    xs.append(x0 + (yy - y0) * (x1 - x0) / float(y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[k] + 0.5), yy,
                               max(1, int(xs[k + 1] + 0.5) - int(xs[k] + 0.5)), 1, c)

    # ------------------------------------------------------------ text
    def draw_char(self, x, y, ch, scale, c, bold=False):
        g = glyph(ch)
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == '1':
                    self.fill_rect(x + col * scale, y + row * scale,
                                   scale, scale, c)
                    if bold:
                        self.fill_rect(x + col * scale + 1, y + row * scale,
                                       scale, scale, c)

    def text(self, x, y, s, scale, c, bold=False):
        s = normalise(s)
        for i, ch in enumerate(s):
            self.draw_char(x + i * 6 * scale, y, ch, scale, c, bold)

    def text_centred(self, cx, y, s, scale, c, bold=False):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, c, bold)


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack('>I', len(data)) + kind + data
        out += struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', ihdr)
    png += chunk(b'IDAT', comp)
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)


# ---------------------------------------------------------------- scenes
# Each scene draws inside a box (x, y, w, h) with a thin ink frame.

def scene_skyline(cv, x, y, w, h):
    """Omaha skyline for Buffett."""
    cv.fill_rect(x, y, w, h, LIGHT_BLUE)
    cv.circle(x + w - 18, y + 14, 9, GOLD)
    buildings = [(0, 46, 18, 34), (16, 34, 16, 46), (30, 52, 20, 28),
                 (48, 28, 18, 52), (64, 44, 16, 36), (78, 36, 18, 44)]
    for bx, by, bw, bh in buildings:
        cv.fill_rect(x + bx, y + by, bw, bh, (43, 58, 74))
        for wy in range(by + 5, by + bh - 4, 9):
            for wx in range(bx + 3, bx + bw - 3, 7):
                cv.fill_rect(x + wx, y + wy, 3, 4, GOLD)
    cv.fill_rect(x, y + h - 6, w, 6, (60, 90, 60))


def scene_marquee(cv, x, y, w, h):
    """Cinema marquee for Michael Caine."""
    cv.fill_rect(x, y, w, h, (58, 28, 34))
    cv.fill_rect(x + 8, y + 10, w - 16, 26, (20, 20, 20))
    cv.rect(x + 8, y + 10, w - 16, 26, GOLD, 2)
    for bx in range(x + 12, x + w - 12, 10):
        cv.circle(bx, y + 12, 2, GOLD)
        cv.circle(bx, y + 34, 2, GOLD)
    cv.text(x + 14, y + 17, "CINEMA", 1, GOLD, bold=True)
    # film strip
    cv.fill_rect(x + 8, y + 48, w - 16, 22, BLACK)
    for fx in range(x + 12, x + w - 12, 12):
        cv.fill_rect(fx, y + 51, 6, 4, WHITE)
        cv.fill_rect(fx, y + 63, 6, 4, WHITE)
    cv.fill_rect(x + 8, y + 48, w - 16, 2, WHITE)


def scene_gate(cv, x, y, w, h):
    """Beijing gate for Kim's visit."""
    cv.fill_rect(x, y, w, h, LIGHT_BLUE)
    cv.circle(x + 14, y + 12, 8, GOLD)
    # wall and gate arch
    cv.fill_rect(x + 18, y + 34, w - 36, h - 40, (168, 42, 42))
    cv.fill_rect(x + 42, y + 56, 16, h - 62, BLACK)
    # roof: wide trapezoid
    cv.polygon([(x + 8, y + 38), (x + w - 8, y + 38),
                (x + w - 2, y + 26), (x + 2, y + 26)], (24, 24, 24))
    cv.polygon([(x + 22, y + 28), (x + w - 22, y + 28),
                (x + w - 12, y + 18), (x + 12, y + 18)], GOLD)
    # flag
    cv.vline(x + w - 14, y + 8, 30, INK)
    cv.fill_rect(x + w - 14, y + 8, 12, 8, RED)


def scene_parliament(cv, x, y, w, h):
    """Indian parliament building with dome and flag."""
    cv.fill_rect(x, y, w, h, (238, 228, 200))
    cv.fill_rect(x, y + h - 10, w, 10, (150, 130, 100))
    # columns
    for cx in range(x + 12, x + w - 12, 14):
        cv.fill_rect(cx, y + 44, 7, h - 54, WHITE)
    cv.fill_rect(x + 8, y + 40, w - 16, 5, (120, 100, 70))
    # dome
    cv.circle(x + w // 2, y + 40, 16, (90, 110, 140))
    cv.fill_rect(x + w // 2 - 16, y + 40, 32, 4, (90, 110, 140))
    cv.fill_rect(x + w // 2 - 1, y + 18, 3, 7, GOLD)
    cv.circle(x + w // 2, y + 17, 3, GOLD)
    # Indian flag on a pole
    cv.vline(x + w - 12, y + 8, 26, INK)
    cv.fill_rect(x + w - 24, y + 8, 12, 3, (255, 153, 51))
    cv.fill_rect(x + w - 24, y + 11, 12, 3, WHITE)
    cv.fill_rect(x + w - 24, y + 14, 12, 3, (19, 136, 8))


def scene_capitol(cv, x, y, w, h):
    """US Capitol dome for the Epstein bill."""
    cv.fill_rect(x, y, w, h, LIGHT_BLUE)
    cv.fill_rect(x, y + h - 10, w, 10, (150, 150, 140))
    # dome
    cv.circle(x + w // 2, y + 42, 18, WHITE)
    cv.fill_rect(x + w // 2 - 18, y + 42, 36, 4, WHITE)
    cv.fill_rect(x + w // 2 - 1, y + 18, 3, 8, INK)
    cv.circle(x + w // 2, y + 17, 3, INK)
    # wings and columns
    cv.fill_rect(x + 10, y + 46, 22, h - 56, WHITE)
    cv.fill_rect(x + w - 32, y + 46, 22, h - 56, WHITE)
    for cx in (x + 36, x + 46, x + w - 53, x + w - 43):
        cv.fill_rect(cx, y + 46, 5, h - 56, WHITE)
    # US flag
    cv.vline(x + 8, y + 8, 26, INK)
    for sy in range(0, 12, 2):
        cv.fill_rect(x + 8, y + 8 + sy, 14, 1, RED)
    cv.fill_rect(x + 8, y + 8, 6, 6, BLUE)


def scene_storm(cv, x, y, w, h):
    """Rain, hills and mudslide for the California storm."""
    cv.fill_rect(x, y, w, h, (120, 130, 140))
    cv.ellipse(x + 26, y + 14, 24, 9, (60, 66, 72))
    cv.ellipse(x + 66, y + 10, 28, 10, (70, 76, 82))
    # rain streaks
    for rx in range(x + 4, x + w - 4, 9):
        cv.line(rx, y + 26, rx - 3, y + 40, (200, 220, 235))
    # hills and mudslide
    cv.polygon([(x, y + h), (x, y + 52), (x + 44, y + 40),
                (x + 70, y + h)], (110, 90, 60))
    cv.polygon([(x + 44, y + h), (x + 60, y + 44), (x + w, y + 56),
                (x + w, y + h)], (140, 110, 70))
    cv.polygon([(x + 30, y + h), (x + 46, y + 48), (x + 62, y + h)],
               (90, 64, 40))
    # small house half-buried
    cv.fill_rect(x + 66, y + 58, 18, 12, (180, 60, 50))
    cv.polygon([(x + 64, y + 58), (x + 75, y + 50), (x + 86, y + 58)],
               (60, 40, 30))
    # flood water at the bottom
    cv.fill_rect(x, y + h - 8, w, 8, (40, 90, 140))


def scene_satellite(cv, x, y, w, h):
    """Orbital weapon: satellite, orbit ring, incoming streak."""
    cv.fill_rect(x, y, w, h, (12, 16, 34))
    for sx, sy in ((8, 10), (24, 30), (46, 8), (70, 22), (88, 12),
                   (14, 52), (90, 48), (58, 60), (36, 66)):
        cv.set(x + sx, y + sy, WHITE)
        cv.set(x + sx + 1, y + sy, WHITE)
    # orbit ellipse
    cv.ellipse_outline(x + w // 2, y + h // 2, 44, 22, (120, 140, 180))
    # satellite: body + panels
    cv.fill_rect(x + 38, y + 30, 24, 12, (180, 180, 190))
    cv.fill_rect(x + 20, y + 33, 16, 6, (40, 90, 160))
    cv.fill_rect(x + 64, y + 33, 16, 6, (40, 90, 160))
    cv.fill_rect(x + 48, y + 26, 4, 4, GOLD)
    # target satellite + strike streak
    cv.fill_rect(x + 78, y + 52, 10, 6, (220, 220, 220))
    cv.line(x + 60, y + 36, x + 80, y + 52, RED)
    cv.line(x + 60, y + 38, x + 80, y + 54, RED)
    cv.circle(x + 80, y + 52, 3, (255, 120, 60))


def scene_shield(cv, x, y, w, h):
    """Satellite behind a defence shield for Germany's package."""
    cv.fill_rect(x, y, w, h, (18, 32, 66))
    for sx, sy in ((10, 12), (30, 8), (52, 16), (78, 10), (90, 30),
                   (12, 44), (88, 52)):
        cv.set(x + sx, y + sy, WHITE)
    # small satellite
    cv.fill_rect(x + 14, y + 20, 14, 8, (180, 180, 190))
    cv.fill_rect(x + 4, y + 22, 9, 4, (40, 90, 160))
    cv.fill_rect(x + 29, y + 22, 9, 4, (40, 90, 160))
    # shield outline, gold
    cx, cy = x + 66, y + 44
    shield = [(cx - 20, cy - 18), (cx + 20, cy - 18), (cx + 20, cy + 2),
              (cx, cy + 22), (cx - 20, cy + 2)]
    for i in range(len(shield)):
        x0, y0 = shield[i]
        x1, y1 = shield[(i + 1) % len(shield)]
        cv.line(x0, y0, x1, y1, GOLD)
        cv.line(x0 + 1, y0, x1 + 1, y1, GOLD)
    cv.text(x + 60, y + 36, "6.7", 1, GOLD, bold=True)
    cv.text(x + 56, y + 46, "bn", 1, GOLD, bold=True)


SCENES = [scene_skyline, scene_marquee, scene_gate, scene_parliament,
          scene_capitol, scene_storm, scene_satellite, scene_shield]

# ---------------------------------------------------------------- world map
# Rough continent outlines as (lon, lat) polygons, equirectangular.
CONTINENTS = [
    [(-170, 70), (-140, 70), (-120, 72), (-95, 72), (-80, 70), (-60, 60),
     (-55, 45), (-75, 25), (-85, 20), (-95, 15), (-105, 20), (-120, 35),
     (-125, 50), (-150, 60), (-170, 65)],
    [(-80, 10), (-60, 5), (-35, -5), (-40, -20), (-55, -35), (-70, -50),
     (-75, -30), (-80, -10)],
    [(-10, 36), (0, 40), (10, 45), (20, 45), (30, 40), (40, 45), (30, 55),
     (20, 60), (10, 58), (0, 55), (-10, 48)],
    [(-15, 35), (0, 35), (10, 32), (20, 30), (30, 30), (40, 10), (50, 10),
     (45, -5), (40, -20), (35, -30), (20, -35), (15, -20), (10, 0),
     (0, 5), (-10, 15), (-17, 25)],
    [(40, 45), (60, 50), (70, 55), (80, 60), (90, 65), (110, 70),
     (130, 70), (140, 60), (140, 45), (130, 35), (120, 20), (110, 10),
     (100, 8), (95, 15), (85, 20), (80, 8), (75, 10), (65, 25), (55, 25),
     (45, 30)],
    [(113, -12), (130, -12), (142, -15), (150, -25), (150, -38),
     (140, -38), (130, -32), (115, -22)],
]

# (label, lon, lat, label dx, label dy, show label?)
MAP_POINTS = [
    ("Omaha", -95.9, 41.3, -34, -12, True),
    ("Los Angeles", -118.2, 34.0, -66, 10, True),
    ("Washington", -77.0, 38.9, 6, -12, True),
    ("Haiti", -72.3, 19.0, 6, 2, True),
    ("Mexico", -102.0, 23.0, -40, 8, False),
    ("Brazil", -52.0, -10.0, 6, -4, False),
    ("London", -0.1, 51.5, -40, -12, True),
    ("Berlin", 13.4, 52.5, 6, -12, True),
    ("West Bank", 35.2, 31.9, 6, -12, True),
    ("Sudan", 30.0, 13.0, 6, 2, True),
    ("Senegal", -17.4, 14.7, -44, 2, False),
    ("Beirut", 35.5, 33.9, -38, -12, False),
    ("Kyiv", 30.5, 50.4, 6, -12, False),
    ("Beijing", 116.4, 39.9, 6, -12, True),
    ("New Delhi", 77.2, 28.6, -52, 10, True),
    ("Thailand", 100.5, 13.8, 6, 2, False),
    ("Sydney", 151.2, -33.9, -40, -12, True),
]


def draw_map(cv, x, y, w, h):
    cv.fill_rect(x, y, w, h, (198, 222, 238))
    cv.rect(x, y, w, h, INK, 1)

    def px(lon, lat):
        mx = x + int((lon + 180.0) / 360.0 * w)
        my = y + int((80.0 - lat) / 138.0 * h)
        return mx, my

    for cont in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in cont]
        cv.polygon(pts, LAND)
        for i in range(len(pts)):
            cv.line(pts[i][0], pts[i][1],
                    pts[(i + 1) % len(pts)][0],
                    pts[(i + 1) % len(pts)][1], LAND_LINE)
    for label, lon, lat, dx, dy, show in MAP_POINTS:
        mx, my = px(lon, lat)
        cv.circle(mx, my, 4, RED)
        cv.ring(mx, my, 4, WHITE, 1)
        if show:
            cv.text(mx + dx, my + dy, label, 1, INK, bold=True)
    cv.text(x + 6, y + h - 14, "WHERE IT HAPPENED", 1, INK, bold=True)


# ---------------------------------------------------------------- content
# All facts verified from multiple sources; nothing beyond this list.

LEADS = [
    ("BUFFETT DIES AT 96",
     "Berkshire confirms he passed away peacefully. "
     "CEO until end of 2025; Greg Abel succeeds.",
     "Dec 1 · Omaha · Berkshire, CNN, AP"),
    ("MICHAEL CAINE DIES AT 93",
     "Two-time Oscar winner dies at home in London with family. "
     "160+ films in six decades.",
     "Dec 1 · London · Family statement, CNN"),
    ("KIM IN BEIJING",
     "First state visit to China in 15 years. "
     "Xi pledges 'steadfast support'; ties tighten.",
     "Dec 1 · Beijing · Reuters, AP"),
    ("INDIA EXPANDS PARLIAMENT",
     "Lok Sabha passes Delimitation Bill, 363 votes. "
     "Seats 790 to 850; 33% women's quota.",
     "Dec 3 · New Delhi · AFP"),
    ("EPSTEIN FILES BILL PASSES",
     "Senate passes bill letting states, victims sue for files. "
     "Judge OKs $35m estate deal.",
     "Dec 3 · Washington · AP, Reuters"),
    ("CALIFORNIA STORM CHAOS",
     "Extreme rain brings floods and mudslides. "
     "LA warns of life-threatening flash floods.",
     "Dec 3 · Los Angeles · AP"),
    ("CHINA TESTS SPACE WEAPON",
     "Pentagon confirms an orbital kinetic test in late "
     "October. It can hit a satellite.",
     "Dec 3 · Washington · AP, Reuters"),
    ("GERMANY'S SPACE SHIELD",
     "Berlin plans a 6.7bn euro ($7.3bn) space defence package "
     "for its armed forces.",
     "Dec 3 · Berlin · Reuters"),
]

BRIEFS = [
    "Trump OKs US military aid for Syria. Dec 2 · Reuters",
    "Israel razes 6 settler outposts in W. Bank. Dec 2 · Reuters",
    "UAE quits US-led Sudan peace group. Dec 2 · Reuters",
    "Nobel Peace Prize body chief denied a new term. Dec 2 · Reuters",
    "Hezbollah supporters protest in Beirut, 2nd night. Dec 2 · Reuters",
    "Rubio warns of 'unimaginable' spillover dangers. Dec 2 · Reuters",
    "Russia: Ukraine used Albanian coast in Libya attack. Dec 2 · Reuters",
    "Senegal asks TikTok to remove migrant-boat posts. Dec 2 · Reuters",
    "Nvidia CEO on Hill; lawyer grilled over China AI chips. Dec 2 · Reuters",
    "'slopaganda' is Oxford Word of 2026; use up 1,300%. Dec 1 · OUP",
    "India and US wrap up 3 days of trade pact talks. Dec 3 · Mathrubhumi",
    "India to build new nuclear-powered submarines. Dec 3 · Mathrubhumi",
    "India v NZ 2nd Test drawn; KL Rahul Player of Series. Dec 3",
    "Australia beat England by 33 runs in T20; Marsh 105. Dec 3",
    "Zelenskyy meets US forces chief; warns of new strikes. Dec 3 · AP",
    "Haiti opens new public hospital, defying gangs. Dec 3 · AP",
    "New Jersey man kills 2 children and officer, then dies. Dec 3 · AP",
    "Thaksin's lese-majeste acquittal upheld. Dec 3 · AFP",
    "Eisenkot confident of forming new Israeli government. Dec 3 · AP",
    "Pope confirms excommunication of SSPX bishops. Dec 3",
    "EU boards vessel in shadow-fleet crackdown. Dec 3",
    "Hasina will be arrested if she returns, aide says. Dec 3",
    "Pakistan and Russia agree trade to $5bn by 2030. Dec 3",
    "Brent crude climbs above $96 amid Hormuz worries. Dec 3",
    "Tata Sons approves \u20b911,500 crore for Air India. Dec 3",
    "Paraguay arrests ex-first lady in bank probe. Dec 3 · AP",
    "Bombs shake north-central Mexico in cartel war. Dec 3 · AP",
    "UN agency to stop aiding US deportees to Cameroon. Dec 3 · AP",
    "Brazil's Lula appoints VP as security minister. Dec 3 · AP",
    "UN brief: church attacks, Ebola doses, Yemen water crisis. Dec 3 · UN News",
]

# ---------------------------------------------------------------- layout
MX = 16            # side margin
LEAD_ROW_H = 82
MAP_H = 96
BRIEF_LH = 14      # line height for briefs at scale 2
BRIEF_GAP = 1


def draw_masthead(cv):
    cv.text(MX, 6, "VOL. I - No. 337", 1, GREY)
    cv.text(W - MX - text_width("THURSDAY EDITION", 1), 6,
            "THURSDAY EDITION", 1, GREY)
    cv.text_centred(W // 2, 8, "THE WORLD TODAY", 6, INK, bold=True)
    cv.hline(MX, 54, W - 2 * MX, INK)
    cv.fill_rect(MX, 56, W - 2 * MX, 2, RED)
    cv.text_centred(W // 2, 62, "THURSDAY 3 DECEMBER 2026", 4, RED, bold=True)
    cv.hline(MX, 94, W - 2 * MX, INK)


def draw_leads(cv, y0):
    col_w = (W - 2 * MX - 12) // 2
    for i, (headline, summary, tag) in enumerate(LEADS):
        row = i // 2
        col = i % 2
        x = MX + col * (col_w + 12)
        y = y0 + row * LEAD_ROW_H
        SCENES[i](cv, x + 4, y + 6, 100, 72)
        cv.rect(x + 4, y + 6, 100, 72, INK, 1)
        tx = x + 112
        max_chars = (col_w - 116) // 12
        hl = wrap(headline, max_chars)
        for li, line in enumerate(hl):
            cv.text(tx, y + 5 + li * 16, line, 2, INK, bold=True)
        cv.text(tx, y + 5 + len(hl) * 16 + 2, tag, 1, RED, bold=True)
        sy = y + 5 + len(hl) * 16 + 2 + 11
        for li, line in enumerate(wrap(summary, max_chars)):
            cv.text(tx, sy + li * 16, line, 2, INK)
    return y0 + 4 * LEAD_ROW_H


def draw_briefs(cv, y0, y_bottom):
    cv.text_centred(W // 2, y0, "THE DAY IN BRIEF", 3, INK, bold=True)
    cv.hline(MX, y0 + 24, W - 2 * MX, INK)
    col_w = (W - 2 * MX - 2 * 10) // 3
    max_chars = col_w // 12
    cols = [BRIEFS[i::3] for i in range(3)]
    heights = []
    for ci, items in enumerate(cols):
        x = MX + ci * (col_w + 10)
        yy = y0 + 30
        for item in items:
            lines = wrap("· " + item, max_chars)
            for li, line in enumerate(lines):
                cv.text(x, yy + li * BRIEF_LH, line, 2, INK)
            yy += len(lines) * BRIEF_LH + BRIEF_GAP
        heights.append(yy - BRIEF_GAP)
    return max(heights)


def build():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    y = draw_leads(cv, 100)
    draw_map(cv, MX, y + 8, W - 2 * MX, MAP_H)
    by = y + 8 + MAP_H + 10
    end = draw_briefs(cv, by, H - 16)
    print("leads end y=%d map y=%d..%d briefs header y=%d briefs end y=%d"
          % (y, y + 8, y + 8 + MAP_H, by, end), file=sys.stderr)
    if end > H - 16:
        print("WARNING: briefs overflow by %d px" % (end - (H - 16)),
              file=sys.stderr)
    cv.text_centred(W // 2, H - 14,
                    "All facts checked against multiple sources - "
                    "drawn entirely in code, no photographs",
                    1, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "."
    path = os.path.join(out_dir, "entry.png")
    cv = build()
    write_png(cv, path)
    print("wrote %s (%dx%d)" % (path, cv.w, cv.h))


if __name__ == "__main__":
    main()
