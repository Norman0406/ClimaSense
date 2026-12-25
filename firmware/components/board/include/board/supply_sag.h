// How far the supply sags under the loads on a USB-A charger, read on the CC line (revision 2.0). Pure,
// tested on the PC.
//
// Behind a cable from USB-A to USB-C the pull-up on CC is a resistor of 56 kOhm to the 5 V inside the
// USB-C plug, so the reading of IO1 follows the voltage at the board's socket, with all that the cable
// drops: 5.0 V gives about 213 mV, 4.4 V about 188 mV. Against the reading from before the loads went on,
// the tolerances of the resistors and the ADC's gain cancel out. The ADC's offset does not, nor what the
// radio may add to it: 5 mV would move the point by 0.12 V. To be measured on the first board.
//
// Not covered: a USB-C charger that offers no more than the default and joins its data lines. Its pull-up
// is in the charger, so a drop in the cable is not seen, and with a current source no drop at all. There
// only the count in load_plan.h helps.
//
// The input switch (U15) opens somewhere between 4.09 and 3.84 V. A sag of 12 % is allowed, which a good
// charger stays below with a thin cable (0.3 V at 1 A are 6 %), but the point is not below some 4.25 V, or
// 6 % for a supply that starts very low.
#pragma once

#include <algorithm>
#include <array>
#include <cstdint>
#include <optional>

namespace board {

class SagWatch {
public:
    static constexpr int kWeakPermille = 120;
    static constexpr int kLeastPermille = 60;
    static constexpr int kFloorSumMv = 725;         // four readings at 4.25 V
    static constexpr unsigned kBaselinePolls = 50;  // half a second without loads, or nothing is judged
    static constexpr unsigned kSustainedPolls = 5;  // 50 ms: longer than inrush, shorter than a refresh
    static constexpr int64_t kHoldUs = 1'500'000;   // after a trip: other tasks take the load off within a second

    // Once per poll of 10 ms: the sum of its four readings in mV, nullopt if they were not all plain ones
    // of the default class. `loaded`: the loads may be on from now on; before that the reading without
    // them is learned. True: too weak, take a load off.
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
        const int allowed = std::clamp((baseline - kFloorSumMv) * 1000 / baseline, kLeastPermille, kWeakPermille);
        if (sustained < allowed || now_us < hold_until_us_) {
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

}  // namespace board
