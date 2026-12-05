#include "display/canvas.h"

#include <algorithm>

namespace display {

void Canvas::fill_rect(int x, int y, int width, int height, bool black)
{
    const int x0 = std::max(x, 0);
    const int y0 = std::max(y, 0);
    const int x1 = std::min(x + width, kWidth);
    const int y1 = std::min(y + height, kHeight);
    for (int py = y0; py < y1; ++py) {
        for (int px = x0; px < x1; ++px) {
            set(px, py, black);
        }
    }
}

int Canvas::draw_text(int x, int baseline, const Font &font, std::string_view text)
{
    const int line_top = baseline - font.ascent;
    while (!text.empty()) {
        const Glyph *glyph = glyph_or_fallback(font, next_codepoint(text));
        if (glyph == nullptr) {
            continue;
        }
        const int row_bytes = (glyph->width + 7) / 8;
        const uint8_t *rows = font.bits + glyph->offset;
        for (int gy = 0; gy < glyph->height; ++gy) {
            for (int gx = 0; gx < glyph->width; ++gx) {
                if ((rows[gy * row_bytes + gx / 8] & (0x80 >> (gx % 8))) != 0) {
                    set(x + glyph->left + gx, line_top + glyph->top + gy);
                }
            }
        }
        x += glyph->advance;
    }
    return x;
}

int Canvas::draw_text_right(int right, int baseline, const Font &font, std::string_view text)
{
    const int x = right - text_width(font, text);
    draw_text(x, baseline, font, text);
    return x;
}

}  // namespace display
