// Bitmap fonts for the e-paper panel: one bit per pixel, variable width. Pure, tested on the PC.
// The fonts themselves are in src/fonts.cpp, written by firmware/tools/gen_fonts.py; sizes and
// character sets are set there.
#pragma once

#include <cstddef>
#include <cstdint>
#include <span>
#include <string_view>

namespace display {

struct Glyph {
    uint16_t codepoint;  // Unicode, U+0020 to U+00FF so far
    uint16_t offset;     // into Font::bits: `height` rows of ceil(width / 8) bytes, first pixel in bit 7
    uint8_t width;       // of the bitmap; 0 for a space
    uint8_t height;
    int8_t left;         // from the pen position to the bitmap's first column
    int8_t top;          // from the top of the line to the bitmap's first row
    uint8_t advance;     // how far the pen moves
};

struct Font {
    uint8_t line_height;
    uint8_t ascent;  // from the top of the line down to the baseline
    std::span<const Glyph> glyphs;  // sorted by codepoint
    const uint8_t *bits;
};

// The glyph of a character; nullptr if the font does not have it.
const Glyph *find_glyph(const Font &font, char32_t codepoint);

// The next character of UTF-8 text, taken off the front of `text`. Malformed bytes give U+FFFD,
// one per byte, so that a broken name still shows its sound parts. `text` must not be empty.
char32_t next_codepoint(std::string_view &text);

// The glyph that is drawn for a character: its own; for an accented Latin-1 letter the font lacks,
// the letter without its accent (the small font has them all, so a name keeps its "ü"; the medium
// one has none and would draw "Küche" as "Kuche"); else '?'; nullptr if the font has not even
// that.
const Glyph *glyph_or_fallback(const Font &font, char32_t codepoint);

// Width of a line of text in pixels: the sum of its glyphs' advances.
int text_width(const Font &font, std::string_view text);

// The longest prefix of `text` that is at most `max_width` wide, cut between characters.
std::string_view fit_text(const Font &font, std::string_view text, int max_width);

namespace font {
extern const Font kLarge;   // digits, '.' and '-': the main values
extern const Font kMedium;  // ASCII and the degree sign
extern const Font kSmall;   // ASCII and Latin-1 with all its accented letters: labels, names
}  // namespace font

}  // namespace display
