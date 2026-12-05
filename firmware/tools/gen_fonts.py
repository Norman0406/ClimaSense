#!/usr/bin/env python3
"""Writes the display's bitmap fonts: firmware/components/display/src/fonts.cpp.

    python firmware/tools/gen_fonts.py            write fonts.cpp
    python firmware/tools/gen_fonts.py --check    fail if fonts.cpp is not what this script writes

The typeface is Aileron Regular (https://dotcolon.net/fonts/aileron, released under CC0, so
nothing has to be shipped with the bitmaps). Its file is in the repository, unchanged:
firmware/components/display/vendor/aileron/ (source and hashes in the README there). The script
needs `pip install pillow fonttools` (written with Pillow 12.3.0, which brings FreeType 2.14.3,
and fontTools 4.69.1; another version may round a few pixels differently, which `--check` shows).

The panel has one bit per pixel, so the glyphs are drawn by FreeType in its one-bit mode, with
hinting: every stroke is a whole number of pixels wide and all strokes of a size are equally
heavy. Drawing with grey levels and cutting at a threshold was tried first and gave ragged strokes.
The hinting is FreeType's own, not the file's: see typeface(). The stroke width jumps with the size
(one pixel up to 15 px, two from 16 px), so a size is chosen by looking at the result
(firmware/tools/screen_preview.cpp). Sizes and character sets are in FONTS below; change them here,
never in fonts.cpp.

A character the typeface does not have is left out. Of Latin-1 (U+00A1 to U+00FF) it lacks ten
signs, among them the micro sign and the superscript 2 and 3, and none of the letters. The firmware
draws a character its font lacks as '?', an accented letter without its accent (display/font.h).

A letter with a mark (ä, é, ç) is not taken as FreeType draws it: it is the plain letter's
bitmap with the mark put on, see composed().
"""

import argparse
import functools
import io
import pathlib
import sys
import unicodedata

from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from PIL import ImageFont

DISPLAY = pathlib.Path(__file__).resolve().parent.parent / "components" / "display"
OUT = DISPLAY / "src" / "fonts.cpp"
TYPEFACE = DISPLAY / "vendor" / "aileron" / "Aileron-Regular.otf"

ASCII = [chr(c) for c in range(0x20, 0x7F)]
LATIN1 = [chr(c) for c in range(0xA1, 0x100)]  # for device names: accents and umlauts

# name, size in pixels (the typeface's em), characters, what it is for
FONTS = [
    ("kLarge", 38, list("0123456789.-"), "the three main values: digits, '.' and '-' only"),
    ("kMedium", 24, ASCII + ["°"], "the lower values and headings: ASCII and the degree sign"),
    ("kSmall", 16, ASCII + LATIN1, "labels, names and the status line: ASCII and Latin-1 as far as the typeface has it"),
]


@functools.cache
def typeface():
    """The typeface as a TrueType font without hinting instructions, in memory.

    The file holds PostScript outlines (CFF) with their own hints, which FreeType follows: at 16 px
    the dot of the i then touches its stem and the accented letters come out thinner than the
    plain ones. Outlines without instructions go through FreeType's own hinter instead, which
    makes all strokes of a size equally heavy. So the outlines are converted (cubic to quadratic
    curves, at most one font unit off) and nothing else is changed: fontTools' otf2ttf recipe.
    """
    font = TTFont(str(TYPEFACE))
    assert font.sfntVersion == "OTTO" and "CFF " in font, TYPEFACE
    order = font.getGlyphOrder()
    outlines = font.getGlyphSet()
    font["loca"] = newTable("loca")
    font["glyf"] = glyf = newTable("glyf")
    glyf.glyphOrder = order
    glyf.glyphs = {}
    for name in outlines.keys():
        pen = TTGlyphPen(outlines)
        outlines[name].draw(Cu2QuPen(pen, 1.0, reverse_direction=True))
        glyf.glyphs[name] = pen.glyph()
    del font["CFF "]
    glyf.compile(font)
    hmtx = font["hmtx"]
    for name, glyph in glyf.glyphs.items():
        if hasattr(glyph, "xMin"):
            hmtx[name] = (hmtx[name][0], glyph.xMin)
    font["maxp"] = maxp = newTable("maxp")
    maxp.tableVersion = 0x00010000
    maxp.maxZones = 1
    maxp.maxTwilightPoints = 0
    maxp.maxStorage = 0
    maxp.maxFunctionDefs = 0
    maxp.maxInstructionDefs = 0
    maxp.maxStackElements = 0
    maxp.maxSizeOfInstructions = 0
    maxp.maxComponentElements = 0
    maxp.compile(font)
    post = font["post"]
    post.formatType = 3.0  # no glyph names: nothing here reads them
    font.sfntVersion = "\x00\x01\x00\x00"  # TrueType outlines
    out = io.BytesIO()
    font.save(out)
    return out.getvalue()


ABOVE, BELOW = 230, 202  # Unicode's combining classes of a mark above and one attached below
DIAERESIS = chr(0x308)
DOTLESS_I = chr(0x131)

# Marks drawn here for the sizes at which FreeType gives them two rows or less, where its
# circumflex is a slanted blob like the acute and its tilde a block.
SMALL_MARKS = {
    chr(0x302): (".#.",
                 "#.#"),  # circumflex
    chr(0x303): (".##.#",
                 "#.##."),  # tilde
}


def drawn(font, ch):
    """The black pixels of a character as FreeType draws it, as a set of (x, y): x from the pen
    position, y from the top of the line. None if the typeface does not have the character."""
    mask = font.getmask(ch, mode="1")
    tofu = font.getmask(chr(0xFFFF), mode="1")  # what FreeType draws for a character it lacks
    if (bytes(mask), mask.size) == (bytes(tofu), tofu.size):
        return None
    width, height = mask.size
    left, top, _, _ = font.getbbox(ch)
    data = bytes(mask)
    return frozenset((left + x, top + y) for y in range(height) for x in range(width) if data[y * width + x])


def decomposed(ch):
    """(plain letter, mark, the mark's place) of a letter with one mark above or below, else None."""
    parts = unicodedata.normalize("NFD", ch)
    if len(parts) != 2 or unicodedata.combining(parts[1]) not in (ABOVE, BELOW):
        return None
    place = unicodedata.combining(parts[1])
    letter = DOTLESS_I if parts[0] == "i" and place == ABOVE else parts[0]
    return letter, parts[1], place


def centre2(pixels):
    """Twice the middle column of some pixels."""
    columns = [x for x, _ in pixels]
    return min(columns) + max(columns)


def split_above(pixels):
    """(mark, letter, empty rows between them) of a drawn letter with a mark above it; None if the
    two touch."""
    rows = {y for _, y in pixels}
    gap = next((y for y in range(min(rows), max(rows)) if y not in rows), None)
    if gap is None:
        return None
    mark = frozenset(p for p in pixels if p[1] < gap)
    letter = frozenset(p for p in pixels if p[1] > gap)
    return mark, letter, min(y for _, y in letter) - gap


def two_clean_dots(mark):
    """Whether a mark is two equal dots side by side, at least two rows high."""
    rows = sorted({y for _, y in mark})
    pattern = {tuple(sorted(x for x, y in mark if y == row)) for row in rows}
    if len(rows) < 2 or len(pattern) != 1:
        return False
    columns = next(iter(pattern))
    half = len(columns) // 2
    left, right = columns[:half], columns[half:]
    solid = lambda run: list(run) == list(range(run[0], run[0] + len(run)))
    return len(columns) % 2 == 0 and solid(left) and solid(right) and right[0] > left[-1] + 1


def marks_of(font, characters):
    """The marks to put on letters: {(mark, capital or not): (pixels, empty rows above the letter)}.

    Each is taken from the first letter that FreeType drew well with it: one whose letter part is
    exactly the plain letter. So every grave of a size is the same grave.
    """
    marks = {}
    for ch in sorted(characters):
        parts = decomposed(ch)
        if parts is None or parts[2] != ABOVE:
            continue
        own, plain = drawn(font, ch), drawn(font, parts[0])
        split = split_above(own) if own and plain else None
        if split is not None and split[1] == plain:
            marks.setdefault((parts[1], parts[0].isupper()), (split[0], split[2]))
    return marks


def composed(font, ch, marks):
    """The pixels of a character; a letter with a mark is the plain letter with the mark put on.

    FreeType's hinter treats a letter with a mark as a shape of its own: at 16 px "ü" came out one
    row higher than "u" and with a thinner right stem, "ä" with another bowl than "a", and the two
    dots as one bar of four pixels. Beside the plain letters that shows at once. So the letter is
    the plain letter's own bitmap, unchanged, and only the mark is taken from the drawn character:

    - a mark above (grave, acute, circumflex, tilde, ring): the one from marks_of(), or the
      character's own where no letter came out well with it; as far above the letter as it was
      drawn there, and as far to the side of the letter's middle as in the character's own drawing.
      A circumflex or tilde of two rows or less is the one in SMALL_MARKS instead;
    - the two dots: as above if they are two clean dots (larger sizes); else drawn here, over the
      middle of the letter, one empty row above it: two rows high, as wide as the i's dot (one
      pixel on a letter as narrow as the i), one pixel apart;
    - a cedilla: what the drawn character has below the plain letter's last row.
    A mark that touches its letter cannot be told from it: such a character is left as drawn.
    """
    own = drawn(font, ch)
    parts = decomposed(ch)
    if own is None or parts is None:
        return own
    plain = drawn(font, parts[0])
    if not plain:
        return own
    if parts[2] == BELOW:
        bottom = max(y for _, y in plain)
        own_letter = frozenset(p for p in own if p[1] <= bottom)
        shift = (centre2(plain) - centre2(own_letter)) // 2
        return plain | frozenset((x + shift, y) for x, y in own - own_letter)
    split = split_above(own)
    if split is None:
        return own
    own_mark, own_letter, own_gap = split
    mark, gap = marks.get((parts[1], parts[0].isupper()), (own_mark, own_gap))
    top = min(y for _, y in plain)
    if parts[1] == DIAERESIS and not two_clean_dots(mark):
        columns = [x for x, _ in plain]
        dot = 2 if max(columns) - min(columns) + 1 >= 6 else 1
        start = (centre2(plain) - 2 * dot + 1) // 2
        dots = [start + x for x in range(2 * dot + 1) if x != dot]
        put = frozenset((x, y) for x in dots for y in (top - 3, top - 2))
    else:
        rows = {y for _, y in mark}
        if parts[1] in SMALL_MARKS and len(rows) <= 2:
            picture = SMALL_MARKS[parts[1]]
            mark = frozenset((x, y) for y, row in enumerate(picture) for x, on in enumerate(row) if on == "#")
        middle2 = centre2(plain) + centre2(own_mark) - centre2(own_letter)
        mark_columns = [x for x, _ in mark]
        width = max(mark_columns) - min(mark_columns) + 1
        dx = (middle2 - width + 2) // 2 - min(mark_columns)
        dy = top - gap - 1 - max(y for _, y in mark)
        put = frozenset((x + dx, y + dy) for x, y in mark)
    assert min(y for _, y in put) >= 0, ch
    return plain | put


def glyphs_of(size, characters):
    font = ImageFont.truetype(io.BytesIO(typeface()), size)
    ascent, descent = font.getmetrics()
    marks = marks_of(font, characters)
    out = []
    for ch in characters:
        pixels = composed(font, ch, marks)
        if pixels is None:
            continue  # not in the typeface
        left = min((x for x, _ in pixels), default=0)
        top = min((y for _, y in pixels), default=0)
        width = max((x for x, _ in pixels), default=-1) - left + 1
        height = max((y for _, y in pixels), default=-1) - top + 1
        data = bytearray()
        for y in range(top, top + height):
            for start in range(left, left + width, 8):
                byte = 0
                for bit in range(min(8, left + width - start)):
                    if (start + bit, y) in pixels:
                        byte |= 0x80 >> bit
                data.append(byte)
        out.append({
            "codepoint": ord(ch), "width": width, "height": height, "left": left, "top": top,
            "advance": round(font.getlength(ch)), "data": bytes(data),
        })
    out.sort(key=lambda g: g["codepoint"])
    return ascent, ascent + descent, out


def render():
    lines = [
        "// Generated by firmware/tools/gen_fonts.py: do not edit, change the script and run it again.",
        "// Aileron Regular (CC0; the file is in vendor/aileron/), drawn with one bit per pixel.",
        "// Format: display/font.h.",
        '#include "display/font.h"',
        "",
        "namespace display::font {",
        "",
        "namespace {",
    ]
    tail = []
    for name, size, characters, purpose in FONTS:
        ascent, line_height, glyphs = glyphs_of(size, characters)
        bits = bytearray()
        table = []
        for g in glyphs:
            offset = len(bits)
            bits += g["data"]
            table.append("    {0x%04X, %d, %d, %d, %d, %d, %d}," % (
                g["codepoint"], offset, g["width"], g["height"], g["left"], g["top"], g["advance"]))
        assert len(bits) < 65536, name
        lines.append("")
        lines.append("// %s: %d px, %d glyphs, %d bytes of bitmap; %s." % (name, size, len(glyphs), len(bits), purpose))
        lines.append("constexpr uint8_t %sBits[] = {" % name)
        for start in range(0, len(bits), 20):
            lines.append("    " + " ".join("0x%02X," % b for b in bits[start:start + 20]))
        lines.append("};")
        lines.append("// codepoint, offset, width, height, left, top, advance")
        lines.append("constexpr Glyph %sGlyphs[] = {" % name)
        lines += table
        lines.append("};")
        tail.append("const Font %s{%d, %d, %sGlyphs, %sBits};" % (name, line_height, ascent, name, name))
    lines += ["", "}  // namespace", ""] + tail + ["", "}  // namespace display::font", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare instead of writing")
    args = parser.parse_args()
    text = render()
    if args.check:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print("%s differs from what gen_fonts.py writes" % OUT, file=sys.stderr)
            return 1
        print("fonts.cpp is up to date")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print("wrote %s (%d bytes)" % (OUT, len(text)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
