#include "board/source_current.h"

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
    if (reading == SourceCurrent::Unknown) {
        // A failed conversion revokes the grant immediately, even with the charger override.
        *this = SourceTracker{};
        return settled_;
    }
    if (reading == settled_) {
        count_ = 0;
        candidate_ = SourceCurrent::Unknown;
        return settled_;
    }
    // Two consecutive weak readings must revoke a high grant even when the
    // voltage alternates between "default" and "none" during unplugging.
    if (rank(settled_) > 1 && rank(reading) == 1 && rank(candidate_) == 1) {
        candidate_ = reading;
    }
    if (reading == candidate_) {
        ++count_;
    } else {
        candidate_ = reading;
        count_ = 1;
    }
    const bool raises = rank(reading) > 1 && rank(reading) > rank(settled_);
    if (count_ >= (raises ? kReadingsToRaise : kReadingsToLower)) {
        settled_ = reading;
        candidate_ = SourceCurrent::Unknown;
        count_ = 0;
    }
    return settled_;
}

}  // namespace board
