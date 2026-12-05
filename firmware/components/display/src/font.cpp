#include "display/font.h"

#include <algorithm>

namespace display {

const Glyph *find_glyph(const Font &font, char32_t codepoint)
{
    const auto it = std::ranges::lower_bound(font.glyphs, codepoint, {}, &Glyph::codepoint);
    return it != font.glyphs.end() && it->codepoint == codepoint ? &*it : nullptr;
}

char32_t next_codepoint(std::string_view &text)
{
    constexpr char32_t kReplacement = 0xFFFD;
    const auto byte = [&text](std::size_t i) { return static_cast<uint8_t>(text[i]); };
    const uint8_t first = byte(0);
    std::size_t length = 1;
    char32_t value = first;
    char32_t smallest = 0;  // below this the sequence is overlong
    if (first < 0x80) {
        text.remove_prefix(1);
        return first;
    } else if ((first & 0xE0) == 0xC0) {
        length = 2;
        value = first & 0x1F;
        smallest = 0x80;
    } else if ((first & 0xF0) == 0xE0) {
        length = 3;
        value = first & 0x0F;
        smallest = 0x800;
    } else if ((first & 0xF8) == 0xF0) {
        length = 4;
        value = first & 0x07;
        smallest = 0x10000;
    } else {
        text.remove_prefix(1);
        return kReplacement;
    }
    if (text.size() < length) {
        text.remove_prefix(1);
        return kReplacement;
    }
    for (std::size_t i = 1; i < length; ++i) {
        if ((byte(i) & 0xC0) != 0x80) {
            text.remove_prefix(1);
            return kReplacement;
        }
        value = (value << 6) | (byte(i) & 0x3F);
    }
    if (value < smallest || value > 0x10FFFF || (value >= 0xD800 && value <= 0xDFFF)) {
        text.remove_prefix(1);
        return kReplacement;
    }
    text.remove_prefix(length);
    return value;
}

namespace {

// The letters of U+00C0 to U+00FF without their accents ('?' where there is no such letter).
constexpr char kUnaccented[] = "AAAAAAACEEEEIIII"
                               "DNOOOOO?OUUUUY?s"
                               "aaaaaaaceeeeiiii"
                               "dnooooo?ouuuuy?y";

}  // namespace

const Glyph *glyph_or_fallback(const Font &font, char32_t codepoint)
{
    if (const Glyph *glyph = find_glyph(font, codepoint)) {
        return glyph;
    }
    if (codepoint >= 0xC0 && codepoint <= 0xFF) {
        if (const Glyph *glyph = find_glyph(font, static_cast<char32_t>(kUnaccented[codepoint - 0xC0]))) {
            return glyph;
        }
    }
    return find_glyph(font, U'?');
}

int text_width(const Font &font, std::string_view text)
{
    int width = 0;
    while (!text.empty()) {
        if (const Glyph *glyph = glyph_or_fallback(font, next_codepoint(text))) {
            width += glyph->advance;
        }
    }
    return width;
}

std::string_view fit_text(const Font &font, std::string_view text, int max_width)
{
    std::string_view rest = text;
    int width = 0;
    while (!rest.empty()) {
        std::string_view after = rest;
        const Glyph *glyph = glyph_or_fallback(font, next_codepoint(after));
        const int advance = glyph != nullptr ? glyph->advance : 0;
        if (width + advance > max_width) {
            break;
        }
        width += advance;
        rest = after;
    }
    return text.substr(0, text.size() - rest.size());
}

}  // namespace display
