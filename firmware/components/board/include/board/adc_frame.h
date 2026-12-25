// The ADC's readings of ten milliseconds (revision 2.0). Pure, tested on the PC; board.cpp sets the ADC
// up. The ADC converts by itself and its results go to memory by DMA, so the processor is only woken
// once per frame: a wake per reading would be a steady 1 kHz load next to the microphone.
//
// Pattern of eight conversions: four of the input current (IO2), then four of CC (IO1). At 10 kHz a
// frame of 100 is exactly 10 ms, and four CC readings that belong together lie within 0.3 ms.
#pragma once

#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>
#include <span>

namespace board {

inline constexpr uint32_t kAdcRateHz = 10'000;
inline constexpr std::size_t kAdcFrame = 100;     // conversions
inline constexpr std::size_t kAdcPatternEach = 4;  // conversions in a row per channel

// Raw values, before the calibration.
struct AdcFrame {
    std::array<int, 4> cc{};  // the newest four, oldest first
    unsigned cc_count = 0;    // how many of them there are
    int input_min = 0;
    int input_max = 0;
    uint32_t input_sum = 0;
    uint32_t input_count = 0;

    constexpr int input_mean() const
    {
        return input_count == 0 ? 0 : static_cast<int>((input_sum + input_count / 2) / input_count);
    }
};

// One word per conversion as the ESP32-C6 stores it (adc_digi_output_data_t, type2): the value in bits 0
// to 11, the channel in bits 13 to 16. Words of any other channel are passed over.
constexpr AdcFrame parse_adc_frame(std::span<const uint32_t> words, uint32_t cc_channel, uint32_t input_channel)
{
    AdcFrame f;
    for (const uint32_t word : words) {
        const int raw = static_cast<int>(word & 0xFFFU);
        const uint32_t channel = (word >> 13) & 0xFU;
        if (channel == cc_channel) {
            if (f.cc_count == f.cc.size()) {
                std::shift_left(f.cc.begin(), f.cc.end(), 1);
                --f.cc_count;
            }
            f.cc[f.cc_count++] = raw;
        } else if (channel == input_channel) {
            f.input_min = f.input_count == 0 ? raw : std::min(f.input_min, raw);
            f.input_max = f.input_count == 0 ? raw : std::max(f.input_max, raw);
            f.input_sum += static_cast<uint32_t>(raw);
            ++f.input_count;
        }
    }
    return f;
}

}  // namespace board
