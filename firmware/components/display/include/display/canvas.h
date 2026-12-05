// The picture for the e-paper panel, drawn in the coordinates of the board as it hangs on the
// wall and stored the way the panel's controller takes it. Pure, tested on the PC.
//
// The picture is 250 x 122 pixels, x to the right and y down, seen with the USB cable down. The
// panel (GDEY0213B74, SSD1680) has 122 source lines and 250 gate lines; its RAM holds one row of
// 16 bytes per gate line, the first source line in bit 7 of the first byte, 1 for white. The last
// 6 bits of each row are not on the glass.
//
// Which corner of the glass the controller's first RAM bit is, the specification does not say.
// `Orientation::TailRight` describes the panel as it lies on revision 2.0 (tail to the right, towards the
// sensors, docs/hardware/rev-2.0.md) under the assumption that gate line 0 is at the end away
// from the tail and source line 0 on the left when the tail points down, as other drivers for
// this panel treat it. NOT CHECKED ON A PANEL: if the picture stands on its head, change
// kOrientation to Orientation::TailLeft; if it is mirrored, the assumption about the source lines is wrong and
// to_panel() needs the other column order.
#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <span>
#include <string_view>

#include "display/font.h"

namespace display {

inline constexpr int kWidth = 250;
inline constexpr int kHeight = 122;

inline constexpr int kPanelSources = 122;
inline constexpr int kPanelGates = 250;
inline constexpr int kPanelRowBytes = 16;  // 128 bits, 122 of them on the glass
inline constexpr std::size_t kFrameBytes = static_cast<std::size_t>(kPanelRowBytes) * kPanelGates;  // 4000

using Frame = std::array<uint8_t, kFrameBytes>;

enum class Orientation : uint8_t {
    TailRight,  // the panel's tail on the picture's right
    TailLeft,   // turned by 180 degrees
};
inline constexpr Orientation kOrientation = Orientation::TailRight;

struct PanelPixel {
    int source;  // 0..121
    int gate;    // 0..249
};

// Where a pixel of the picture is in the panel's RAM.
constexpr PanelPixel to_panel(int x, int y, Orientation orientation = kOrientation)
{
    return orientation == Orientation::TailRight ? PanelPixel{kPanelSources - 1 - y, x}
                                                  : PanelPixel{y, kPanelGates - 1 - x};
}

class Canvas {
public:
    Canvas() { clear(); }

    // All white.
    void clear() { frame_.fill(0xFF); }

    // Pixels outside the picture are ignored, so shapes and text may run over the edge.
    void set(int x, int y, bool black = true)
    {
        if (x < 0 || x >= kWidth || y < 0 || y >= kHeight) {
            return;
        }
        const PanelPixel p = to_panel(x, y);
        uint8_t &byte = frame_[static_cast<std::size_t>(p.gate) * kPanelRowBytes + p.source / 8];
        const uint8_t mask = static_cast<uint8_t>(0x80 >> (p.source % 8));
        byte = black ? byte & static_cast<uint8_t>(~mask) : byte | mask;
    }
    bool black(int x, int y) const
    {
        if (x < 0 || x >= kWidth || y < 0 || y >= kHeight) {
            return false;
        }
        const PanelPixel p = to_panel(x, y);
        return (frame_[static_cast<std::size_t>(p.gate) * kPanelRowBytes + p.source / 8] & (0x80 >> (p.source % 8))) == 0;
    }

    void fill_rect(int x, int y, int width, int height, bool black = true);

    // Text with its pen at x and its baseline at y; returns where the pen ends. Characters the
    // font does not have are drawn as '?'.
    int draw_text(int x, int baseline, const Font &font, std::string_view text);
    // The same, ending at `right` (the pen's end position); returns where it starts.
    int draw_text_right(int right, int baseline, const Font &font, std::string_view text);

    // The picture as the panel's RAM takes it.
    const Frame &frame() const { return frame_; }

private:
    // Word-aligned: the SPI driver sends it straight from here.
    alignas(4) Frame frame_;
};

}  // namespace display
