// How far the supply sags under the loads on a USB-A charger, read on the CC line (revision 2.0). Pure,
// tested on the PC.
//
// Behind a cable from USB-A to USB-C the pull-up on CC is a resistor of 56 kOhm to the 5 V inside the
// cable (USB Type-C specification), so the reading of IO1 follows the 5 V, less what the ground wire
// drops: 5.0 V gives about 213 mV, 4.4 V about 188 mV. The absolute value has the tolerance of three
// resistors and of the ADC. Against the reading from before the loads went on, these cancel out.
//
// The input switch (U15) opens somewhere between 4.09 and 3.84 V. With 12 % allowed, a charger that starts
// at 5 V is found too weak at 4.4 V, and the lowest USB allows, 4.75 V, at 4.18 V. Cables count too: 0.3 V
// over a thin one at 1 A is 6 %, which must pass.
#pragma once

#include <algorithm>
#include <array>
#include <cstdint>
#include <optional>

#include "board/load_plan.h"

namespace board {

class SagWatch {
public:
    static constexpr int kWeakPermille = 120;
    static constexpr unsigned kBaselinePolls = 50;  // half a second without loads, or nothing is judged
    static constexpr unsigned kSustainedPolls = 5;  // 50 ms: longer than inrush, shorter than a refresh
    static constexpr int64_t kHoldUs = 500'000;     // after a load was dropped: let the voltage recover

    // Once per poll of 10 ms: the sum of its four readings in mV, nullopt if they were not all plain ones
    // of the default class. `loaded`: the loads may be on from now on; before that the reading without
    // them is learned. True: too weak, drop the next load.
    bool feed(std::optional<int> sum_mv, bool loaded, int64_t now_us)
    {
        if (!sum_mv || *sum_mv <= 0) {
            count_ = 0;
            if (!loaded) {
                learned_ = 0;
            }
            return false;
        }
        if (!loaded) {
            baseline_x64_ = learned_ == 0 ? *sum_mv * 64 : baseline_x64_ + *sum_mv - baseline_x64_ / 64;
            learned_ = std::min(learned_ + 1, kBaselinePolls);
            return false;
        }
        if (learned_ < kBaselinePolls) {
            return false;
        }
        const int baseline = baseline_x64_ / 64;
        std::shift_left(drops_.begin(), drops_.end(), 1);
        drops_.back() = std::max(0, (baseline - *sum_mv) * 1000 / baseline);
        count_ = std::min(count_ + 1, kSustainedPolls);
        if (count_ < kSustainedPolls) {
            return false;
        }
        const int sustained = *std::min_element(drops_.begin(), drops_.end());
        worst_ = std::max(worst_.value_or(0), sustained);
        if (sustained < kWeakPermille || now_us < hold_until_us_) {
            return false;
        }
        hold_until_us_ = now_us + kHoldUs;
        return true;
    }

    // The deepest sag since the loads went on that lasted 50 ms; nullopt without a baseline.
    std::optional<int> worst_permille() const { return worst_; }

private:
    std::array<int, kSustainedPolls> drops_{};
    unsigned count_ = 0;
    unsigned learned_ = 0;
    int baseline_x64_ = 0;
    std::optional<int> worst_;
    int64_t hold_until_us_ = 0;
};

// What to run after the supply was found too weak. A display refresh that is too much with the radar's 5 V
// off will not get better with it on, so then the display goes at once.
constexpr LoadLevel after_sag(LoadLevel level, bool radar_5v_on)
{
    return level == LoadLevel::All && radar_5v_on ? LoadLevel::NoRadar : LoadLevel::NoDisplay;
}

}  // namespace board
