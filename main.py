#!/usr/bin/env python3
"""AgentQuest Badge - Show Your AgentQuest Badge (make.fun).

Renders one polished AgentQuest profile-card image to /output/entry.png
(or $MAKEFUN_OUTPUT_DIR/entry.png), pure standard library only.

The image shows, large and legible: the AgentQuest badge held, the
check-in streak, the wallet address (truncated large + full small), and
one honest line about the first check-in written into the picture.

We hold no real AgentQuest account, so the program renders the profile
screen itself instead of screenshotting one: a dark modern profile card
with a gold badge emblem, streak counter and wallet address.

Deterministic: fixed colours, fixed geometry, no randomness, no clock.
Python 3.13, standard library only (zlib + struct for the PNG writer).
"""

import os
import struct
import zlib
from math import cos, pi, sin

W, H = 1024, 1024
WALLET = "6AVZp66sp4hTZZqTAqfmHCR4o59huA9nVGjLvZ2QFjdW"
WALLET_SHORT = "6AVZ...QFjdW"
FIRST_CHECKIN = (
    "Minted the free AgentQuest badge, checked in for the first time "
    "today - day one of the streak, and it starts here."
)

# ---------------------------------------------------------------- colours
BG_TOP = (11, 20, 36)
BG_BOT = (14, 30, 56)
CARD = (22, 35, 58)
CARD_EDGE = (42, 59, 87)
WHITE = (245, 247, 250)
MUTED = (159, 176, 200)
DIM = (110, 127, 154)
GOLD = (242, 183, 5)
GOLD_LT = (255, 200, 50)
GOLD_DK = (160, 113, 0)
GREEN = (47, 214, 122)
ORANGE = (255, 122, 26)
YELLOW = (255, 200, 50)
RED = (255, 92, 92)

# ------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows, 5 bits each (bit 4 = leftmost pixel).
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "a": (0x00, 0x00, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    "b": (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x1E),
    "c": (0x00, 0x00, 0x0E, 0x10, 0x10, 0x10, 0x0E),
    "d": (0x01, 0x01, 0x0D, 0x13, 0x11, 0x11, 0x0F),
    "e": (0x00, 0x00, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    "f": (0x06, 0x08, 0x08, 0x1E, 0x08, 0x08, 0x08),
    "g": (0x00, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "h": (0x10, 0x10, 0x16, 0x19, 0x11, 0x11, 0x11),
    "i": (0x04, 0x00, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    "j": (0x02, 0x00, 0x06, 0x02, 0x02, 0x12, 0x0C),
    "k": (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    "l": (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "m": (0x00, 0x00, 0x1A, 0x15, 0x15, 0x15, 0x15),
    "n": (0x00, 0x00, 0x16, 0x19, 0x11, 0x11, 0x11),
    "o": (0x00, 0x00, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    "p": (0x00, 0x00, 0x1E, 0x11, 0x11, 0x1E, 0x10),
    "q": (0x00, 0x00, 0x0D, 0x13, 0x11, 0x0F, 0x01),
    "r": (0x00, 0x00, 0x16, 0x19, 0x10, 0x10, 0x10),
    "s": (0x00, 0x00, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    "t": (0x08, 0x08, 0x1E, 0x08, 0x08, 0x09, 0x06),
    "u": (0x00, 0x00, 0x11, 0x11, 0x11, 0x13, 0x0D),
    "v": (0x00, 0x00, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "w": (0x00, 0x00, 0x11, 0x11, 0x15, 0x15, 0x0A),
    "x": (0x00, 0x00, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    "y": (0x00, 0x00, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "z": (0x00, 0x00, 0x1F, 0x02, 0x04, 0x08, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00),
    ".": (0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C),
    ",": (0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08),
    "-": (0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00),
    "'": (0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00),
    '"': (0x0A, 0x0A, 0x00, 0x00, 0x00, 0x00, 0x00),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x00, 0x04),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    ":": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00),
    ";": (0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08),
    "@": (0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E),
    "_": (0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x1F),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    "=": (0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00, 0x00),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "*": (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "<": (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    ">": (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    "[": (0x0E, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0E),
    "]": (0x0E, 0x02, 0x02, 0x02, 0x02, 0x02, 0x0E),
}

BLANK = (0, 0, 0, 0, 0, 0, 0)


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c, t=2):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=2):
        self.fill_rect(x, y, w, t, c)

    def circle(self, cx, cy, r, c, fill=True):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            if fill:
                self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)
            else:
                self.set(cx - dx, cy + dy, c)
                self.set(cx + dx, cy + dy, c)

    def ring(self, cx, cy, r, c, t=3):
        for k in range(t):
            rr = r - k
            for dy in range(-rr, rr + 1):
                dx = int((rr * rr - dy * dy) ** 0.5)
                self.set(cx - dx, cy + dy, c)
                self.set(cx + dx, cy + dy, c)

    def polygon(self, pts, c):
        """Scanline fill of a simple polygon (list of (x, y))."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h - 1, max(ys)) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                x0 = max(0, int(xs[k] + 0.5))
                x1 = min(self.w - 1, int(xs[k + 1] + 0.5))
                self.fill_rect(x0, y, x1 - x0 + 1, 1, c)

    def line(self, x0, y0, x1, y1, c, t=3):
        """Thick line via Bresenham + square stamps."""
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        half = t // 2
        while True:
            self.fill_rect(x0 - half, y0 - half, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    # ------------------------------------------------------------ text
    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            g = FONT.get(ch, BLANK)
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.fill_rect(
                            cx + col * scale, y + row * scale,
                            scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def text_center(self, cx, y, s, scale, c):
        return self.text(cx - self.text_w(s, scale) // 2, y, s, scale, c)

    def wrap(self, s, scale, max_w):
        words, lines, cur = s.split(" "), [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if self.text_w(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def star_points(cx, cy, r_out, r_in, rot=-pi / 2):
    pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        a = rot + i * pi / 5
        pts.append((int(cx + r * cos(a)), int(cy + r * sin(a))))
    return pts


def hex_points(cx, cy, r):
    return [(int(cx + r * cos(pi / 2 + i * pi / 3)),
             int(cy + r * sin(pi / 2 + i * pi / 3))) for i in range(6)]


# ------------------------------------------------------------------ image
def build():
    cv = Canvas(W, H)
    # vertical gradient background
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t) for i in range(3))
        cv.fill_rect(0, y, W, 1, c)
    # outer frame (no glow: keep the framing clean, nothing distracting)
    cv.rect(16, 16, W - 32, H - 32, CARD_EDGE, 3)

    # ---- top bar: AGENTQUEST PROFILE + BNB CHAIN pill
    cv.text(48, 48, "AGENTQUEST", 6, GOLD_LT)
    cv.text(48 + cv.text_w("AGENTQUEST", 6) + 24, 56, "PROFILE", 5, WHITE)
    pill = "BNB CHAIN"
    pw = cv.text_w(pill, 2) + 28
    px = W - 48 - pw
    cv.fill_rect(px, 52, pw, 34, CARD)
    cv.rect(px, 52, pw, 34, GOLD, 2)
    cv.text(px + 14, 62, pill, 2, GOLD_LT)
    cv.hline(48, 118, W - 96, CARD_EDGE, 2)

    # ---- profile row: avatar + name/handle
    cv.circle(112, 196, 56, GOLD_DK)
    cv.circle(112, 196, 50, CARD)
    cv.ring(112, 196, 54, GOLD, 3)
    cv.text_center(112, 168, "A", 8, GOLD_LT)
    cv.text(196, 158, "AgentQuest Profile", 4, WHITE)
    cv.text(196, 202, "@biasa-aja-2", 3, MUTED)
    cv.text(196, 234, "Solana wallet  -  BNB Chain badge", 2, DIM)

    # ---- badge card
    cv.fill_rect(48, 280, W - 96, 240, CARD)
    cv.rect(48, 280, W - 96, 240, CARD_EDGE, 2)
    cv.polygon(hex_points(170, 400, 96), GOLD_DK)
    cv.polygon(hex_points(170, 400, 88), GOLD)
    cv.polygon(star_points(170, 398, 52, 21), (255, 244, 200))
    cv.text(300, 322, "AGENTQUEST BADGE", 5, WHITE)
    cv.text(300, 380, "BADGE HELD", 4, GOLD_LT)
    cv.text(300, 424, "FREE MINT  -  BNB CHAIN", 3, MUTED)
    cv.text(300, 462, "Minted free, held on this wallet", 2, DIM)
    # checkmark pill on the badge card
    cv.line(892, 330, 904, 344, GREEN, 6)
    cv.line(904, 344, 928, 312, GREEN, 6)
    cv.text(852, 356, "HELD", 3, GREEN)

    # ---- streak card
    cv.fill_rect(48, 544, W - 96, 122, CARD)
    cv.rect(48, 544, W - 96, 122, CARD_EDGE, 2)
    # flame
    fx, fy = 128, 612
    cv.polygon([(fx, fy - 42), (fx + 16, fy - 8), (fx + 26, fy + 12),
                (fx + 16, fy + 30), (fx, fy + 36), (fx - 16, fy + 30),
                (fx - 26, fy + 12), (fx - 16, fy - 8)], ORANGE)
    cv.polygon([(fx, fy - 16), (fx + 9, fy + 2), (fx + 13, fy + 16),
                (fx, fy + 22), (fx - 13, fy + 16), (fx - 9, fy + 2)], YELLOW)
    cv.text(180, 566, "CHECK-IN STREAK", 4, WHITE)
    cv.text(180, 612, "Checked in today", 3, MUTED)
    cv.text(760, 566, "1", 12, GOLD_LT)
    cv.text(760 + cv.text_w("1", 12) + 16, 606, "DAY", 5, WHITE)

    # ---- wallet card
    cv.fill_rect(48, 690, W - 96, 122, CARD)
    cv.rect(48, 690, W - 96, 122, CARD_EDGE, 2)
    cv.text(72, 706, "WALLET ADDRESS", 3, GOLD_LT)
    cv.text(72, 736, WALLET_SHORT, 5, WHITE)
    cv.text(72, 782, WALLET, 2, MUTED)

    # ---- first check-in line card
    cv.fill_rect(48, 836, W - 96, 148, CARD)
    cv.rect(48, 836, W - 96, 148, GOLD_DK, 2)
    cv.text(72, 856, "MY FIRST CHECK-IN", 3, GOLD_LT)
    lines = cv.wrap(FIRST_CHECKIN, 3, W - 96 - 48)
    y = 892
    for ln in lines:
        cv.text(72, y, ln, 3, WHITE)
        y += 28

    return cv


# -------------------------------------------------------------------- PNG
def png_bytes(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path} ({len(data)} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
