#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Build the Zeddy fonts (TTF, WOFF2, BDF) from glyphs/zx81.txt."""
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "fonts"

VERSION = "1.000"
COPYRIGHT = (
    "Font files Copyright 2026 Code Surfer LLC. Glyph shapes derived from the "
    "Sinclair ZX81 character set (1981); no claim is made to the original designs."
)
LICENSE = (
    "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
    "This license is available with a FAQ at: https://openfontlicense.org"
)
TIMESTAMP = 3880051200  # fixed, seconds since 1904, so that builds are reproducible

PIXEL = 128             # font units per pixel
SIZE = 8                # cell width and height in pixels
EM = PIXEL * SIZE
DESCENT = 1             # rows below the baseline; capitals stand on row 6
ASCENT = SIZE - DESCENT

PUA = 0xE000            # U+E000 + ZX81 character code
TEXT = '"£$:?()><=+-*/;,.0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'  # codes $0B-$3F
GRAPHICS = {
    0x00: 0x0020, 0x01: 0x2598, 0x02: 0x259D, 0x03: 0x2580, 0x04: 0x2596,
    0x05: 0x258C, 0x06: 0x259E, 0x07: 0x259B, 0x08: 0x2592, 0x09: 0x1FB8F,
    0x0A: 0x1FB8E,
    0x80: 0x2588, 0x81: 0x259F, 0x82: 0x2599, 0x83: 0x2584, 0x84: 0x259C,
    0x85: 0x2590, 0x86: 0x259A, 0x87: 0x2597, 0x88: 0x1FB90, 0x89: 0x1FB91,
    0x8A: 0x1FB92,
}


def load_glyphs(path):
    """Return {ZX81 code: [8 row bytes]}, including the inverse characters."""
    glyphs = {}
    for block in path.read_text(encoding="utf-8").strip().split("\n\n"):
        head, *rows = block.splitlines()
        if len(rows) != SIZE or any(len(r) != SIZE or set(r) - set(".#") for r in rows):
            raise ValueError(f"bad glyph: {head}")
        code = int(head[1:3], 16)
        glyphs[code] = [int(r.replace(".", "0").replace("#", "1"), 2) for r in rows]
    if sorted(glyphs) != list(range(64)):
        raise ValueError("expected codes $00-$3F")
    glyphs.update({c | 0x80: [b ^ 0xFF for b in rows] for c, rows in list(glyphs.items())})
    return glyphs


def character_map(lowercase_inverse):
    """Return {Unicode code point: ZX81 code}."""
    cmap = {PUA + c: c for c in (*range(0x00, 0x40), *range(0x80, 0xC0))}
    cmap.update({u: c for c, u in GRAPHICS.items()})
    cmap.update({ord(ch): 0x0B + i for i, ch in enumerate(TEXT)})
    cmap[0x00A0] = 0x00
    cmap[0x201C] = cmap[0x201D] = 0x0B  # curly quotes, as typed by word processors
    for i in range(26):
        cmap[ord("a") + i] = 0x26 + i + (0x80 if lowercase_inverse else 0)
    return dict(sorted(cmap.items()))


def contours(rows):
    """Trace the outline of the set pixels, so that no seams show inside a glyph.

    Edges run with the ink on their right, which makes outer contours clockwise
    as TrueType expects, and holes counter-clockwise.
    """
    def ink(x, y):
        return 0 <= x < SIZE and 0 <= y < SIZE and rows[y] >> (7 - x) & 1

    edges = {}
    for y in range(SIZE):
        for x in range(SIZE):
            if ink(x, y):
                t, b = ASCENT - y, ASCENT - y - 1
                for dx, dy, start, end in (
                    (0, -1, (x, t), (x + 1, t)), (1, 0, (x + 1, t), (x + 1, b)),
                    (0, 1, (x + 1, b), (x, b)), (-1, 0, (x, b), (x, t)),
                ):
                    if not ink(x + dx, y + dy):
                        edges.setdefault(start, []).append(end)
    result = []
    while edges:
        start = min(edges)
        point, direction, path = start, None, []
        while True:
            ends = edges[point]
            # Where two pixels meet only at a corner, turn right to stay on this one.
            end = ends[0]
            if direction and len(ends) > 1:
                right = (direction[1], -direction[0])
                end = next(e for e in ends if (e[0] - point[0], e[1] - point[1]) == right)
            ends.remove(end)
            if not ends:
                del edges[point]
            step = (end[0] - point[0], end[1] - point[1])
            if step != direction:
                path.append(point)
            point, direction = end, step
            if point == start:
                break
        result.append(path)
    return result


def draw(paths):
    pen = TTGlyphPen(None)
    for path in paths:
        pen.moveTo((path[0][0] * PIXEL, path[0][1] * PIXEL))
        for x, y in path[1:]:
            pen.lineTo((x * PIXEL, y * PIXEL))
        pen.closePath()
    return pen.glyph()


def glyph_name(code):
    return f"zx{code:02X}"


def build_ttf(family, glyphs, cmap, path):
    order = [".notdef"] + [glyph_name(c) for c in sorted(glyphs)]
    notdef = [0x00, 0x7E, 0x42, 0x42, 0x42, 0x42, 0x7E, 0x00]
    outlines = {".notdef": draw(contours(notdef))}
    outlines.update({glyph_name(c): draw(contours(r)) for c, r in glyphs.items()})

    fb = FontBuilder(EM, isTTF=True)
    fb.font.recalcTimestamp = False
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap({u: glyph_name(c) for u, c in cmap.items()})
    fb.setupGlyf(outlines)
    glyf = fb.font["glyf"]
    fb.setupHorizontalMetrics({n: (EM, getattr(glyf[n], "xMin", 0)) for n in order})
    fb.setupHorizontalHeader(ascent=ASCENT * PIXEL, descent=-DESCENT * PIXEL, lineGap=0)
    postscript = family.replace(" ", "") + "-Regular"
    fb.setupNameTable({
        "copyright": COPYRIGHT, "familyName": family, "styleName": "Regular",
        "uniqueFontIdentifier": f"{VERSION};{postscript}", "fullName": family,
        "version": f"Version {VERSION}", "psName": postscript,
        "description": "Based on the ZX81 character set.",
        "licenseDescription": LICENSE, "licenseInfoURL": "https://openfontlicense.org",
    })
    fb.setupOS2(
        version=4, fsType=0, fsSelection=0x40 | 0x80, xAvgCharWidth=EM,
        sTypoAscender=ASCENT * PIXEL, sTypoDescender=-DESCENT * PIXEL, sTypoLineGap=0,
        usWinAscent=ASCENT * PIXEL, usWinDescent=DESCENT * PIXEL,
        sxHeight=6 * PIXEL, sCapHeight=6 * PIXEL,
    )
    panose = fb.font["OS/2"].panose
    panose.bFamilyType, panose.bProportion = 2, 9
    fb.font["OS/2"].recalcUnicodeRanges(fb.font)
    fb.font["OS/2"].recalcCodePageRanges(fb.font)
    fb.setupPost(isFixedPitch=1, underlinePosition=-PIXEL // 2, underlineThickness=PIXEL)
    fb.setupHead(unitsPerEm=EM, fontRevision=float(VERSION),
                 created=TIMESTAMP, modified=TIMESTAMP)
    fb.save(path)

    font = TTFont(path, recalcTimestamp=False)
    font.flavor = "woff2"
    font.save(path.with_suffix(".woff2"))


def build_bdf(family, glyphs, cmap, path):
    lines = [
        "STARTFONT 2.1",
        f"FONT -misc-{family}-medium-r-normal--8-80-72-72-c-80-iso10646-1",
        "SIZE 8 72 72", f"FONTBOUNDINGBOX 8 8 0 -{DESCENT}",
        "STARTPROPERTIES 7", f'FAMILY_NAME "{family}"', f'COPYRIGHT "{COPYRIGHT}"',
        f"FONT_ASCENT {ASCENT}", f"FONT_DESCENT {DESCENT}", 'SPACING "C"',
        'CHARSET_REGISTRY "ISO10646"', 'CHARSET_ENCODING "1"', "ENDPROPERTIES",
        f"CHARS {len(cmap)}",
    ]
    for u, c in cmap.items():
        lines += [f"STARTCHAR U+{u:04X}", f"ENCODING {u}", "SWIDTH 1000 0", "DWIDTH 8 0",
                  f"BBX 8 8 0 -{DESCENT}", "BITMAP", *(f"{b:02X}" for b in glyphs[c]), "ENDCHAR"]
    path.write_text("\n".join(lines + ["ENDFONT", ""]), encoding="ascii")


def main():
    OUT.mkdir(exist_ok=True)
    glyphs = load_glyphs(ROOT / "glyphs" / "zx81.txt")
    for family, inverse in (("Zeddy", False), ("Zeddy Inverse", True)):
        cmap = character_map(inverse)
        stem = family.replace(" ", "")
        build_ttf(family, glyphs, cmap, OUT / f"{stem}.ttf")
        build_bdf(family, glyphs, cmap, OUT / f"{stem}.bdf")
        print(f"{family}: {len(glyphs)} glyphs, {len(cmap)} code points")


if __name__ == "__main__":
    main()
