#include "board/source_current.h"

#include <algorithm>

namespace board {

namespace {

// What each class lets the board draw, for comparing them: no pull-up counts as USB's default.
int rank(SourceCurrent c)
{
    switch (c) {
    case SourceCurrent::Unknown: return 0;
    case SourceCurrent::None:
    case SourceCurrent::Default: return 1;
    case SourceCurrent::A1_5: return 2;
    case SourceCurrent::A3_0: return 3;
    }
    return 0;
}

}  // namespace

SourceCurrent classify_cc_mv(int node_mv)
{
    if (node_mv >= 0 && node_mv < 100) {
        return SourceCurrent::None;
    }
    if (node_mv >= 108 && node_mv <= 328) {
        return SourceCurrent::Default;
    }
    if (node_mv >= 338 && node_mv <= 621) {
        return SourceCurrent::A1_5;
    }
    if (node_mv >= 630 && node_mv <= 1078) {
        return SourceCurrent::A3_0;
    }
    return SourceCurrent::Unknown;
}

SourceCurrent classify_cc_poll(const std::array<int, 4> &samples)
{
    const auto first = classify_cc_mv(samples.front());
    for (int sample : samples) {
        if (classify_cc_mv(sample) != first) {
            return SourceCurrent::Unknown;
        }
    }
    return first;
}

std::string_view to_string(SourceCurrent current)
{
    switch (current) {
    case SourceCurrent::Unknown: return "unknown";
    case SourceCurrent::None: return "none";
    case SourceCurrent::Default: return "default";
    case SourceCurrent::A1_5: return "1.5A";
    case SourceCurrent::A3_0: return "3.0A";
    }
    return "unknown";
}

std::string_view to_string(PowerMode mode)
{
    switch (mode) {
    case PowerMode::Restricted: return "restricted";
    case PowerMode::SetupOnly: return "setup_only";
    case PowerMode::TypeC: return "usb_c";
    case PowerMode::DedicatedUsbA: return "dedicated_usb_a";
    }
    return "unknown";
}

SourceCurrent SourceTracker::feed(SourceCurrent reading)
{
    equal_ = reading == last_ ? static_cast<uint8_t>(std::min<int>(equal_ + 1, kReadingsToRaise)) : 1;
    last_ = reading;
    // More current than the settled 1.5 A supports it. Anything above "default" does not support
    // "default": the dedicated charger mode is granted for that class alone.
    const bool supports = reading == settled_ ||
                          (settled_ == SourceCurrent::A1_5 && reading == SourceCurrent::A3_0);
    against_ = supports ? 0 : static_cast<uint8_t>(std::min<int>(against_ + 1, kReadingsToLower));
    const bool raises = rank(reading) > 1 && rank(reading) > rank(settled_);
    if (raises && equal_ >= kReadingsToRaise) {
        settled_ = reading;
        against_ = 0;
    } else if (against_ >= kReadingsToLower) {
        // The class of the last two if they agree. Otherwise, and for a higher class that has not
        // been seen five times yet, nothing is settled.
        settled_ = equal_ >= 2 && !raises ? reading : SourceCurrent::Unknown;
        // The supply may still be falling: count on, so that the next step needs two more readings.
        against_ = settled_ == SourceCurrent::A1_5 ? 1 : 0;
    }
    return settled_;
}

}  // namespace board
