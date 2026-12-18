#pragma once

#include <array>
#include <span>
#include <cstdint>

#include "display/canvas.h"

namespace display {

// Eight MSB-first data words, each prefixed by D/C=1, fill nine bytes.
// No trailing clock edges. The caller keeps this DMA buffer off the task stack.
static_assert(kFrameBytes % 8 == 0);
using WireFrame = std::array<uint8_t, kFrameBytes / 8 * 9>;

inline void pack_frame(std::span<const uint8_t, kFrameBytes> frame, WireFrame &wire)
{
    for (std::size_t i = 0, j = 0; i < frame.size(); i += 8) {
        uint16_t carry = 0;
        for (unsigned shift = 1; shift <= 8; ++shift) {
            const uint16_t word = 0x100U | frame[i + shift - 1];
            wire[j++] = static_cast<uint8_t>(carry | (word >> shift));
            carry = static_cast<uint16_t>(word << (8 - shift));
        }
        wire[j++] = static_cast<uint8_t>(carry);
    }
}

}  // namespace display
