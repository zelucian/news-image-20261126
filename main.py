#!/usr/bin/env python3
"""The World in One Day -- Thursday 26 November 2026.

A newspaper-style front page summing up the world's news of Thursday
26 November 2026 in a single 1024x1024 image.

Pure Python standard library only (no Pillow, no third-party packages):
the PNG encoder, the 5x7 bitmap font and every drawing primitive below
are implemented in this file. The render is deterministic -- the same
bytes on every run, because nothing here reads the clock, the network
or any environment-dependent input.

Run:
    python3 main.py
Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""

import binascii
import os
import struct
import zlib

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 rows of 5 cells ('#' = ink, '.' = blank).
# ASCII only: every string drawn by this program uses characters in FONT.
# ---------------------------------------------------------------------------
FONT = {
    "A": ("..#..",
          ".#.#.",
          "#...#",
          "#####",
          "#...#",
          "#...#",
          "#...#"),
    "B": ("####.",
          "#...#",
          "#...#",
          "####.",
          "#...#",
          "#...#",
          "####."),
    "C": (".####",
          "#....",
          "#....",
          "#....",
          "#....",
          "#....",
          ".####"),
    "D": ("####.",
          "#...#",
          "#...#",
          "#...#",
          "#...#",
          "#...#",
          "####."),
    "E": ("#####",
          "#....",
          "#....",
          "####.",
          "#....",
          "#....",
          "#####"),
    "F": ("#####",
          "#....",
          "#....",
          "####.",
          "#....",
          "#....",
          "#...."),
    "G": (".####",
          "#....",
          "#....",
          "#.###",
          "#...#",
          "#...#",
          ".###."),
    "H": ("#...#",
          "#...#",
          "#...#",
          "#####",
          "#...#",
          "#...#",
          "#...#"),
    "I": ("#####",
          "..#..",
          "..#..",
          "..#..",
          "..#..",
          "..#..",
          "#####"),
    "J": ("..###",
          "...#.",
          "...#.",
          "...#.",
          "...#.",
          "#..#.",
          ".##.."),
    "K": ("#...#",
          "#..#.",
          "#.#..",
          "##...",
          "#.#..",
          "#..#.",
          "#...#"),
    "L": ("#....",
          "#....",
          "#....",
          "#....",
          "#....",
          "#....",
          "#####"),
    "M": ("#...#",
          "##.##",
          "#.#.#",
          "#.#.#",
          "#...#",
          "#...#",
          "#...#"),
    "N": ("#...#",
          "##..#",
          "##..#",
          "#.#.#",
          "#..##",
          "#..##",
          "#...#"),
    "O": (".###.",
          "#...#",
          "#...#",
          "#...#",
          "#...#",
          "#...#",
          ".###."),
    "P": ("####.",
          "#...#",
          "#...#",
          "####.",
          "#....",
          "#....",
          "#...."),
    "Q": (".###.",
          "#...#",
          "#...#",
          "#...#",
          "#.#.#",
          "#..#.",
          ".##.#"),
    "R": ("####.",
          "#...#",
          "#...#",
          "####.",
          "#.#..",
          "#..#.",
          "#...#"),
    "S": (".####",
          "#....",
          "#....",
          ".###.",
          "....#",
          "....#",
          "####."),
    "T": ("#####",
          "..#..",
          "..#..",
          "..#..",
          "..#..",
          "..#..",
          "..#.."),
    "U": ("#...#",
          "#...#",
          "#...#",
          "#...#",
          "#...#",
          "#...#",
          ".###."),
    "V": ("#...#",
          "#...#",
          "#...#",
          "#...#",
          "#...#",
          ".#.#.",
          "..#.."),
    "W": ("#...#",
          "#...#",
          "#...#",
          "#.#.#",
          "#.#.#",
          "##.##",
          "#...#"),
    "X": ("#...#",
          "#...#",
          ".#.#.",
          "..#..",
          ".#.#.",
          "#...#",
          "#...#"),
    "Y": ("#...#",
          "#...#",
          ".#.#.",
          "..#..",
          "..#..",
          "..#..",
          "..#.."),
    "Z": ("#####",
          "....#",
          "...#.",
          "..#..",
          ".#...",
          "#....",
          "#####"),
    "0": (".###.",
          "#..##",
          "#.#.#",
          "##..#",
          "#...#",
          "#...#",
          ".###."),
    "1": ("..#..",
          ".##..",
          "..#..",
          "..#..",
          "..#..",
          "..#..",
          ".###."),
    "2": (".###.",
          "#...#",
          "....#",
          "...#.",
          "..#..",
          ".#...",
          "#####"),
    "3": ("####.",
          "....#",
          "....#",
          ".###.",
          "....#",
          "....#",
          "####."),
    "4": ("...#.",
          "..##.",
          ".#.#.",
          "#..#.",
          "#####",
          "...#.",
          "...#."),
    "5": ("#####",
          "#....",
          "####.",
          "....#",
          "....#",
          "#...#",
          ".###."),
    "6": (".###.",
          "#....",
          "#....",
          "####.",
          "#...#",
          "#...#",
          ".###."),
    "7": ("#####",
          "....#",
          "...#.",
          "...#.",
          "..#..",
          "..#..",
          "..#.."),
    "8": (".###.",
          "#...#",
          "#...#",
          ".###.",
          "#...#",
          "#...#",
          ".###."),
    "9": (".###.",
          "#...#",
          "#...#",
          ".####",
          "....#",
          "....#",
          ".###."),
}

FONT.update({
    "a": (".....",
          ".....",
          ".###.",
          "....#",
          ".####",
          "#...#",
          ".###."),
    "b": ("#....",
          "#....",
          "####.",
          "#...#",
          "#...#",
          "#...#",
          "####."),
    "c": (".....",
          ".....",
          ".####",
          "#....",
          "#....",
          "#....",
          ".####"),
    "d": ("....#",
          "....#",
          ".####",
          "#...#",
          "#...#",
          "#...#",
          ".###."),
    "e": (".....",
          ".....",
          ".###.",
          "#...#",
          "#####",
          "#....",
          ".###."),
    "f": ("..##.",
          ".#..#",
          ".#...",
          "####.",
          ".#...",
          ".#...",
          ".#..."),
    "g": (".....",
          ".....",
          ".####",
          "#...#",
          "#...#",
          ".####",
          "....#"),
    "h": ("#....",
          "#....",
          "####.",
          "#...#",
          "#...#",
          "#...#",
          "#...#"),
    "i": ("..#..",
          ".....",
          ".##..",
          "..#..",
          "..#..",
          "..#..",
          ".###."),
    "j": ("...#.",
          ".....",
          "..##.",
          "...#.",
          "...#.",
          "...#.",
          ".##.."),
    "k": ("#....",
          "#....",
          "#..#.",
          "#.#..",
          "##...",
          "#.#..",
          "#..#."),
    "l": (".##..",
          "..#..",
          "..#..",
          "..#..",
          "..#..",
          "..#..",
          ".###."),
    "m": (".....",
          ".....",
          "##.#.",
          "#.#.#",
          "#.#.#",
          "#.#.#",
          "#.#.#"),
    "n": (".....",
          ".....",
          "####.",
          "#...#",
          "#...#",
          "#...#",
          "#...#"),
    "o": (".....",
          ".....",
          ".###.",
          "#...#",
          "#...#",
          "#...#",
          ".###."),
    "p": (".....",
          ".....",
          "####.",
          "#...#",
          "#...#",
          "####.",
          "#...."),
    "q": (".....",
          ".....",
          ".####",
          "#...#",
          "#...#",
          ".###.",
          "....#"),
    "r": (".....",
          ".....",
          "#.##.",
          "##..#",
          "#....",
          "#....",
          "#...."),
    "s": (".....",
          ".....",
          ".####",
          "#....",
          ".###.",
          "....#",
          "####."),
    "t": (".#...",
          ".#...",
          "####.",
          ".#...",
          ".#...",
          ".#...",
          "..##."),
    "u": (".....",
          ".....",
          "#...#",
          "#...#",
          "#...#",
          "#...#",
          ".###."),
    "v": (".....",
          ".....",
          "#...#",
          "#...#",
          "#...#",
          ".#.#.",
          "..#.."),
    "w": (".....",
          ".....",
          "#...#",
          "#.#.#",
          "#.#.#",
          "##.##",
          "#...#"),
    "x": (".....",
          ".....",
          "#...#",
          ".#.#.",
          "..#..",
          ".#.#.",
          "#...#"),
    "y": (".....",
          ".....",
          "#...#",
          "#...#",
          "#...#",
          ".####",
          "....#"),
    "z": (".....",
          ".....",
          "#####",
          "...#.",
          "..#..",
          ".#...",
          "#####"),
    " ": (".....",
          ".....",
          ".....",
          ".....",
          ".....",
          ".....",
          "....."),
    ".": (".....",
          ".....",
          ".....",
          ".....",
          ".....",
          ".##..",
          ".##.."),
    ",": (".....",
          ".....",
          ".....",
          ".....",
          ".....",
          ".##..",
          ".#..."),
    ":": (".....",
          ".##..",
          ".##..",
          ".....",
          ".##..",
          ".##..",
          "....."),
    ";": (".....",
          ".##..",
          ".##..",
          ".....",
          ".##..",
          ".##..",
          ".#..."),
    "!": ("..#..",
          "..#..",
          "..#..",
          "..#..",
          "..#..",
          ".....",
          "..#.."),
    "?": (".###.",
          "#...#",
          "....#",
          "...#.",
          "..#..",
          ".....",
          "..#.."),
    "-": (".....",
          ".....",
          ".....",
          "#####",
          ".....",
          ".....",
          "....."),
    "(": ("...#.",
          "..#..",
          ".#...",
          ".#...",
          ".#...",
          "..#..",
          "...#."),
    ")": (".#...",
          "..#..",
          "...#.",
          "...#.",
          "...#.",
          "..#..",
          ".#..."),
    "/": ("....#",
          "....#",
          "...#.",
          "..#..",
          ".#...",
          "#....",
          "#...."),
    "%": ("##..#",
          "##.#.",
          "...#.",
          "..#..",
          ".#...",
          "#.##.",
          "#..##"),
    "&": (".##..",
          "#..#.",
          "#..#.",
          ".#...",
          "#.#.#",
          "#..#.",
          ".##.#"),
    "+": (".....",
          "..#..",
          "..#..",
          "#####",
          "..#..",
          "..#..",
          "....."),
    "=": (".....",
          ".....",
          "#####",
          ".....",
          "#####",
          ".....",
          "....."),
    "$": ("..#..",
          ".####",
          "#.#..",
          ".###.",
          "..#.#",
          "####.",
          "..#.."),
    "*": (".....",
          ".#.#.",
          "..#..",
          "#####",
          "..#..",
          ".#.#.",
          "....."),
    "#": (".#.#.",
          ".#.#.",
          "#####",
          ".#.#.",
          "#####",
          ".#.#.",
          ".#.#."),
    "@": (".###.",
          "#...#",
          "#.###",
          "#.#.#",
          "#.##.",
          "#....",
          ".###."),
    "_": (".....",
          ".....",
          ".....",
          ".....",
          ".....",
          ".....",
          "#####"),
    "[": (".###.",
          ".#...",
          ".#...",
          ".#...",
          ".#...",
          ".#...",
          ".###."),
    "]": (".###.",
          "...#.",
          "...#.",
          "...#.",
          "...#.",
          "...#.",
          ".###."),
    "<": ("...#.",
          "..#..",
          ".#...",
          "#....",
          ".#...",
          "..#..",
          "...#."),
    ">": (".#...",
          "..#..",
          "...#.",
          "....#",
          "...#.",
          "..#..",
          ".#..."),
    "~": (".....",
          ".....",
          ".##.#",
          "#.#.#",
          ".....",
          ".....",
          "....."),
    "^": ("..#..",
          ".#.#.",
          ".....",
          ".....",
          ".....",
          ".....",
          "....."),
    "|": ("..#..",
          "..#..",
          "..#..",
          "..#..",
          "..#..",
          "..#..",
          "..#.."),
    "\\": ("#....",
          "#....",
          ".#...",
          "..#..",
          "...#.",
          "....#",
          "....#"),
    "`": ("..#..",
          "..#..",
          ".#...",
          ".....",
          ".....",
          ".....",
          "....."),
    "'": ("..#..",
          "..#..",
          ".#...",
          ".....",
          ".....",
          ".....",
          "....."),
    '"': (".#.#.",
          ".#.#.",
          ".#.#.",
          ".....",
          ".....",
          ".....",
          "....."),
    "{": ("...##",
          "..#..",
          "..#..",
          ".##..",
          "..#..",
          "..#..",
          "...##"),
    "}": ("##...",
          "..#..",
          "..#..",
          "..##.",
          "..#..",
          "..#..",
          "##..."),
})

# ---------------------------------------------------------------------------
# PNG encoder (truecolour RGB, filter 0, fixed compression level).
# ---------------------------------------------------------------------------

def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, width, height, rgb):
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)  # filter: None
        raw += rgb[y * stride:(y + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


# ---------------------------------------------------------------------------
# Canvas: an RGB buffer with rect / line / polygon / circle / text drawing.
# ---------------------------------------------------------------------------

class Canvas:
    def __init__(self, width, height, paper):
        self.w = width
        self.h = height
        self.buf = bytearray(paper * (width * height))

    def _idx(self, x, y):
        return (y * self.w + x) * 3

    def set_pixel(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = self._idx(x, y)
            self.buf[i:i + 3] = bytes(color)

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = self._idx(x0, yy)
            self.buf[i:i + len(row)] = row

    def hline(self, x, y, w, color):
        self.fill_rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.fill_rect(x, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set_pixel(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_polygon(self, points, color):
        """Scanline fill. Points are (x, y) integer pairs."""
        if len(points) < 3:
            return
        ys = [p[1] for p in points]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, color)

    def polygon_outline(self, points, color):
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            self.line(x0, y0, x1, y1, color)

    def fill_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def circle_outline(self, cx, cy, r, color):
        for deg in range(0, 360, 2):
            import math
            x = int(cx + r * math.cos(math.radians(deg)))
            y = int(cy + r * math.sin(math.radians(deg)))
            self.set_pixel(x, y, color)

    # -- text ---------------------------------------------------------------
    def text_width(self, text, scale, spacing=None):
        if spacing is None:
            spacing = scale
        if not text:
            return 0
        return len(text) * (5 * scale + spacing) - spacing

    def draw_text(self, text, x, y, scale, color, spacing=None):
        if spacing is None:
            spacing = scale
        cx = x
        for ch in text:
            glyph = FONT.get(ch)
            if glyph is None:
                cx += 5 * scale + spacing
                continue
            for row in range(7):
                line = glyph[row]
                for col in range(5):
                    if line[col] == "#":
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, color)
            cx += 5 * scale + spacing

    def draw_text_centered(self, text, cx, y, scale, color, spacing=None):
        w = self.text_width(text, scale, spacing)
        self.draw_text(text, cx - w // 2, y, scale, color, spacing)


def wrap_text(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

# ---------------------------------------------------------------------------
# Content. Every item below was verified against reporting dated 26 Nov 2026
# (UTC). Items first reported on 26 Nov, or happening that day, are news;
# big stories whose event dates to 25 Nov or earlier live in DATE_CHECK.
# Full sourcing lives in README.md. 49 stories, 7 regions, 41 on 2+ outlets.
# ---------------------------------------------------------------------------

TITLE = "THE WORLD IN ONE DAY"
DATE_LINE = "THURSDAY 26 NOVEMBER 2026"
COUNT_LINE = "49 SOURCED STORIES - 7 REGIONS - 41 ON 2+ OUTLETS - ALL DATED 26 NOV 2026"

HEROES = [
    {
        "kicker": "1 - NORTH AMERICA",
        "headline": "STORM SURGES TOP SANDY LEVELS",
        "deck": "800,000+ lose power; 1,000+ flights axed; 30 towns at major flood stage",
        "source": "NY POST - UPI",
    },
    {
        "kicker": "2 - EUROPE",
        "headline": "HYPERSONIC MISSILES HIT KYIV",
        "deck": "Russia hits Kyiv power plants; mall hit, 7 hurt. Ukraine hits back.",
        "source": "BBC - HAMER INTEL",
    },
    {
        "kicker": "3 - AFRICA",
        "headline": "CAIRO TANKER FIRE KILLS 31",
        "deck": "Driver, 21, detained; toll 31, 21 hurt. Drug tests ordered after crash.",
        "source": "AL JAZEERA - BBC",
    },
]

TIMELINE_LABEL = "UTC TIMELINE - THURSDAY 26 NOV 2026"
TIMELINE = [
    "01:32 Kyiv hypersonic strike | 03:00 Ukraine hits Russian plant",
    "09:08 M5.5 quake S of Sumbawa | 15:26 M5.7 Revillagigedo quake",
    "20:00 Palace 2-1 Sociedad | 21:27 EU splits over budget, Ukraine loan",
]

# The numbered list. Every line is at most 44 chars at the list's scale so
# it fits its column; the program asserts this before drawing.
STORIES = [
    "1. Storm tops Sandy; 800k lose power - UPI",
    "2. Hypersonic missiles hit Kyiv - BBC",
    "3. Cairo tanker fire kills 31 - AL JAZEERA",
    "4. Kuwait drone kills 2 Italians - BBC",
    "5. Gaza strikes kill 9 incl. Hamas men - BBC",
    "6. Houthis hit Jazan refinery, 1 dead - AJ",
    "7. Hernandez de Cos to lead ECB - GUARDIAN",
    "8. EU splits over budget, $49bn loan - AP",
    "9. Ebola in DR Congo passes 12,000 - CBC",
    "10. UK calls up 100,000 veterans - FOX",
    "11. US-backed group buys Lukoil assets - UPI",
    "12. Kim vows more nuclear weapons - NPR",
    "13. Huawei guilty on 10 of 12 counts - BBC",
    "14. FCC clears SpaceX satellite plan - BBC",
    "15. First Pakistani reaches Tiangong - AFP",
    "16. UK net migration at 77,000 - GUARDIAN",
    "17. UK-EU treaties published - BBC",
    "18. Depardieu to stand trial for rape - BBC",
    "19. Spain votes Sunday; right favoured - F24",
    "20. Guinea-Bissau vote delayed to 2028 - AJ",
    "21. Nigeria seizes $220m meth - AFRICANEWS",
    "22. WFP warns Sudan food shortage - ASHARQ",
    "23. Iraq takes control of Kurdistan oil - DW",
    "24. Iran oil revenue to hit zero - OILPRICE",
    "25. Myanmar defies parts of ICJ ruling - BBC",
    "26. China, Cambodia start joint drills - AFP",
    "27. China probes Shanghai party chief - SCMP",
    "28. Bank of Korea hikes rate to 3.25% - CNBC",
    "29. Indonesia gold mine flood kills 13 - BBC",
    "30. Bangkok refinery blast injures 9 - BBC",
    "31. Bangladesh garment wage protest - AJ",
    "32. Hong Kong marks year since fire - BBC",
    "33. India, Bangladesh in Hasina row - HINDU",
    "34. Nepal declares flood missing dead - SCMP",
    "35. Lula picks Trabuco for economy - ASHARQ",
    "36. Venezuela lifts opposition ban - FOLHA",
    "37. Colombia frees 76 hostages - GUARDIAN",
    "38. Colombia marks 10 yrs of FARC deal - AJ",
    "39. Mexico blasts DEA over tip lines - AP",
    "40. Europa Lg: Palace 2-1 Sociedad - BBC",
    "41. Bears beat Lions 39-35 on late TD - SKY",
    "42. Sinner out of Australian Open - GUARDIAN",
    "43. Duran Duran's Andy Taylor dies - BBC",
    "44. Barreto wins Miss Universe - EURONEWS",
    "45. Pig kidney patient off dialysis - CBC",
    "46. Hera images show Dimorphos crater - BBC",
    "47. Record-distant quasar found - PHYS.ORG",
    "48. Euclid finds first comet - SCIENCEDAILY",
    "49. Norse Atlantic suspends flights - BBC",
]

REGIONS = [
    "1 NORTH AMERICA - 5",
    "2 LATIN AMERICA - 6",
    "3 EUROPE - 13",
    "4 MIDDLE EAST - 5",
    "5 AFRICA - 5",
    "6 ASIA-PACIFIC - 13",
    "7 SPACE + SCIENCE - 2",
]

ALSO_TODAY = "ALSO TODAY: Rocker wins Dog Show - Lost Daft Punk mix found - Bowl sells $3.1m"

DATE_CHECK_HEADER = "DATE CHECK - BIG STORIES THAT ARE NOT TODAY'S NEWS"
DATE_CHECK = [
    "US tariff plan for 14 partners, Wed 25 Nov - Nasdaq AI sell-off, Wed 25 Nov",
    "Netanyahu judges: drop bribe charge, Wed 25 Nov - Solomons treaty, Wed 25 Nov",
    "Macy's parade postponed Wed 25 Nov, to Sat 28 Nov - Savasleyka raid 24-25 Nov",
    "Indonesia factory fire kills 26, Wed 25 Nov - Peru quake, Cyclone Akvan, 20 Nov",
]

FOOTER = "DRAWN 27 NOV 2026 - FROM 123 STORIES TRACKED - 49/49 SOURCED, 41 ON 2+ OUTLETS - AJ = AL JAZEERA, F24 = FRANCE 24"

# Simplified continent outlines as (lon, lat) points, equirectangular.
CONTINENTS = {
    "north_america": [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80),
                      (-85, 70), (-80, 73), (-65, 60), (-55, 47), (-70, 42),
                      (-75, 35), (-80, 26), (-85, 30), (-95, 29), (-97, 26),
                      (-105, 22), (-110, 24), (-115, 30), (-125, 40), (-125, 49),
                      (-140, 60), (-155, 58), (-165, 60)],
    "south_america": [(-80, 10), (-75, 11), (-62, 10), (-52, 5), (-50, 0),
                      (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41),
                      (-70, -54), (-73, -37), (-70, -20), (-80, -5)],
    "europe": [(-10, 38), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57),
               (10, 59), (18, 56), (21, 55), (24, 59), (30, 60), (30, 68),
               (38, 66), (40, 60), (38, 55), (32, 50), (28, 45),
               (23, 41), (19, 43), (12, 44), (3, 43), (-2, 38), (-9, 38)],
    "africa": [(-6, 31), (10, 32), (20, 32), (32, 31), (35, 28), (43, 12),
               (48, 11), (51, 10), (46, 0), (40, -10), (35, -20), (32, -29),
               (28, -33), (20, -35), (15, -27), (12, -18), (9, 4), (-8, 4),
               (-13, 8), (-17, 15), (-16, 20), (-10, 30)],
    "asia": [(42, 68), (48, 68), (60, 69), (70, 72), (90, 75), (110, 76),
             (130, 72), (150, 70), (170, 66), (178, 65), (170, 60), (162, 56),
             (158, 52), (142, 50), (140, 40), (135, 35), (127, 33), (120, 30),
             (110, 20), (105, 10), (100, 8), (98, 15), (95, 16), (90, 22),
             (80, 13), (75, 8), (70, 20), (65, 25), (60, 25), (55, 26),
             (50, 29), (48, 30), (44, 29), (40, 35), (42, 40), (42, 50),
             (42, 60)],
    "australia": [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32),
                  (132, -32), (137, -35), (140, -38), (145, -38), (150, -37),
                  (153, -32), (153, -27), (150, -22), (146, -19), (142, -15),
                  (142, -11), (137, -12), (135, -15), (132, -12), (130, -13),
                  (126, -14), (122, -17), (118, -20)],
}

# Region markers: (label, lon, lat). 7 is Space & Science: drawn as a
# satellite badge at the map's top-right corner, not a place on Earth.
REGION_DOTS = [
    ("1", -100, 48),
    ("2", -60, -15),
    ("3", 15, 52),
    ("4", 45, 30),
    ("5", 20, 0),
    ("6", 110, 25),
]

# ---------------------------------------------------------------------------
# Palette and layout.
# ---------------------------------------------------------------------------
PAPER = (247, 242, 231)
INK = (17, 17, 17)
RED = (185, 28, 28)
BLUE = (29, 78, 216)
GRAY = (110, 105, 95)
MAP_FILL = (168, 190, 200)
MAP_LINE = (60, 80, 90)
RULE = (180, 170, 150)

W, H = 1024, 1024
MARGIN = 24


def check_text(text):
    missing = sorted({ch for ch in text if ch not in FONT})
    if missing:
        raise ValueError("characters missing from FONT: %r in %r" % (missing, text))


def render():
    for line in STORIES:
        check_text(line)
        assert len(line) <= 44, "list line too long: %r" % line
    for text in ([TITLE, DATE_LINE, COUNT_LINE, TIMELINE_LABEL, ALSO_TODAY,
                  DATE_CHECK_HEADER, FOOTER] + TIMELINE + DATE_CHECK + REGIONS
                 + [h["kicker"] for h in HEROES] + [h["headline"] for h in HEROES]
                 + [h["deck"] for h in HEROES] + [h["source"] for h in HEROES]):
        check_text(text)

    cv = Canvas(W, H, PAPER)

    # Masthead.
    cv.draw_text_centered(TITLE, W // 2, 16, 6, INK)
    cv.draw_text_centered(DATE_LINE, W // 2, 66, 3, INK)
    cv.draw_text_centered(COUNT_LINE, W // 2, 92, 2, RED)
    cv.fill_rect(MARGIN, 112, W - 2 * MARGIN, 3, INK)
    cv.fill_rect(MARGIN, 117, W - 2 * MARGIN, 1, INK)

    # Three hero stories. Vertical positions flow from the wrapped line
    # counts, so a wrap change can never silently overlap the next block.
    hero_xs = [MARGIN, 352, 680]
    for hero, hx in zip(HEROES, hero_xs):
        cv.draw_text(hero["kicker"], hx, 126, 2, RED)
        lines = wrap_text(hero["headline"], 17)
        assert len(lines) <= 2, "hero headline too long: %r" % hero["headline"]
        y = 146
        for line in lines:
            cv.draw_text(line, hx, y, 3, INK)
            y += 21
        deck_lines = wrap_text(hero["deck"], 26)
        assert len(deck_lines) <= 3, "hero deck too long: %r" % hero["deck"]
        y += 4
        for line in deck_lines:
            cv.draw_text(line, hx, y, 2, INK)
            y += 14
        y += 8
        cv.draw_text(hero["source"], hx, y, 2, GRAY)
        assert y + 14 <= 286, "hero block overflows its band"
    cv.vline(348, 126, 150, RULE)
    cv.vline(676, 126, 150, RULE)
    cv.fill_rect(MARGIN, 286, W - 2 * MARGIN, 1, INK)

    # UTC timeline.
    cv.draw_text(TIMELINE_LABEL, MARGIN, 296, 2, RED)
    y = 314
    for row in TIMELINE:
        cv.draw_text(row, MARGIN, y, 2, INK)
        y += 16
    cv.fill_rect(MARGIN, 366, W - 2 * MARGIN, 1, INK)

    # Numbered list of 49 stories, two columns.
    cv.draw_text("THE DAY IN 49 STORIES", MARGIN, 376, 3, INK)
    right = "49/49 SOURCED - 41 ON 2+ OUTLETS"
    cv.draw_text(right, W - MARGIN - cv.text_width(right, 2), 380, 2, RED)
    cv.fill_rect(MARGIN, 402, W - 2 * MARGIN, 1, INK)
    col1, col2 = STORIES[:25], STORIES[25:]
    for i, line in enumerate(col1):
        cv.draw_text(line, MARGIN, 410 + i * 14, 2, INK, spacing=1)
    for i, line in enumerate(col2):
        cv.draw_text(line, 516, 410 + i * 14, 2, INK, spacing=1)

    # Numbered world map + region legend.
    cv.draw_text("WHERE IT HAPPENED - STORIES BY REGION", MARGIN, 766, 2, RED)
    map_x0, map_y0, map_w, map_h = MARGIN, 784, 616, 124
    lat_top, lat_bottom = 75, -55

    def project(lon, lat):
        x = map_x0 + (lon + 180) * map_w / 360.0
        y = map_y0 + (lat_top - lat) * map_h / (lat_top - lat_bottom)
        return (int(x), int(y))

    # Graticule, so the schematic reads as a map, not blobs.
    for lon in range(-120, 181, 60):
        x0, _ = project(lon, lat_top)
        x1, _ = project(lon, lat_bottom)
        cv.vline(x0, map_y0, map_h, (215, 208, 192))
    for lat in range(-30, 76, 30):
        _, y0 = project(-180, lat)
        cv.hline(map_x0, y0, map_w, (215, 208, 192))
    for label, lon, lat in (("ATLANTIC", -35, 8), ("PACIFIC", -155, -12),
                            ("PACIFIC", 155, -8), ("INDIAN OCEAN", 82, -32)):
        ox, oy = project(lon, lat)
        cv.draw_text(label, ox, oy, 1, GRAY, spacing=1)
    for points in CONTINENTS.values():
        px = [project(lon, lat) for lon, lat in points]
        cv.fill_polygon(px, MAP_FILL)
        cv.polygon_outline(px, MAP_LINE)
    for label, lon, lat in REGION_DOTS:
        cx, cy = project(lon, lat)
        cv.fill_circle(cx, cy, 10, RED)
        cv.circle_outline(cx, cy, 10, INK)
        cv.draw_text(label, cx - 5, cy - 7, 2, (255, 255, 255))
    # 7: Space & Science, a satellite badge over open ocean (South Pacific).
    sx, sy = project(170, -45)
    cv.fill_circle(sx, sy, 10, BLUE)
    cv.circle_outline(sx, sy, 10, INK)
    cv.draw_text("7", sx - 5, sy - 7, 2, (255, 255, 255))
    lx = 680
    cv.draw_text("STORIES BY REGION", lx, 784, 2, INK)
    for i, line in enumerate(REGIONS):
        cv.draw_text(line, lx, 804 + i * 15, 2, INK)

    # Also today strip.
    cv.draw_text(ALSO_TODAY, MARGIN, 914, 2, INK)

    # DATE CHECK box: stories that are true but NOT 26 November news.
    cv.fill_rect(MARGIN, 930, W - 2 * MARGIN, 2, RED)
    cv.fill_rect(MARGIN, 1008, W - 2 * MARGIN, 2, RED)
    cv.fill_rect(MARGIN, 930, 2, 80, RED)
    cv.fill_rect(W - MARGIN - 2, 930, 2, 80, RED)
    cv.draw_text(DATE_CHECK_HEADER, MARGIN + 8, 936, 2, RED)
    for i, line in enumerate(DATE_CHECK):
        cv.draw_text(line, MARGIN + 8, 952 + i * 14, 2, INK)

    # Footer.
    cv.draw_text(FOOTER, MARGIN, 1014, 1, GRAY, spacing=1)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    cv = render()
    size = write_png(path, W, H, bytes(cv.buf))
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, H))


if __name__ == "__main__":
    main()
