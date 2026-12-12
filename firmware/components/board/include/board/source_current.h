// What the USB-C source offers, read on its CC lines (revision 2.0 since 2026-12-08: CC1 and CC2 each
// through 100 kOhm to one node with 100 nF, read by IO1, CC_SENSE; docs/hardware/rev-2.0.md,
// "Firmware"). Pure, tested on the PC; the ADC and the 10 ms polling are in board.cpp.
//
// The node is 0.512 (0.507 to 0.517) of the voltage on the CC line that faces the source (USB Type-C
// R2.0, table 4-36, the sink's voltage ranges for each Rp). The board's limits follow from it
// (docs/hardware/rev-2.0.md, "Power budget"): only from 1.5 A on may the board draw its whole budget.
#pragma once

#include <cstdint>
#include <string_view>

namespace board {

enum class SourceCurrent : uint8_t {
    Unknown,  // not read (yet), or a board without CC_SENSE (revision 1.0)
    None,     // no pull-up on CC: a supply without CC lines; treated as USB's default
    Default,  // USB's default: 500 mA from a USB 2.0 port (900 mA or 1.5 A from USB 3.2, not told apart)
    A1_5,     // 1.5 A
    A3_0,     // 3.0 A
};

// The node's thresholds, in mV: below 100 no source pull-up, 100 to 338 USB's default, 338 to 630
// 1.5 A, above 630 3.0 A. With the ADC's +-12 mV, the readings of each class keep 5 to 22 mV from them.
// The +-12 mV are those of the ADC's 0 to 1.3 V range (ESP32-C6 datasheet v1.6, table 5-6), which
// board.cpp sets; with the next range's +-23 mV the classes would no longer keep apart.
inline constexpr int kSourceNoneBelowMv = 100;
inline constexpr int kSource1A5FromMv = 338;
inline constexpr int kSource3A0FromMv = 630;

SourceCurrent classify_cc_mv(int node_mv);

std::string_view to_string(SourceCurrent current);

// The LD2412's 5 V (up to 0.3 A at its switch's limit) only from 1.5 A on: on USB's default the board
// keeps within 500 mA (docs/hardware/rev-2.0.md, "Firmware"). Not while the source is unknown.
// `any_source` (the device setting radar_any_source, off by default; Norman, 2026-12-09, risk review):
// also on USB's default and on a supply without CC lines, for a USB-A charger rated 1.2 A or more,
// which the CC lines cannot tell from a PC's port. At the user's risk; still not while unknown.
constexpr bool radar_allowed(SourceCurrent current, bool any_source = false)
{
    if (current == SourceCurrent::A1_5 || current == SourceCurrent::A3_0) {
        return true;
    }
    return any_source && (current == SourceCurrent::Default || current == SourceCurrent::None);
}

// One reading every 10 ms or so. A lower class (or the first one) is taken after two equal readings:
// the source waits tRpValueChange (10 to 20 ms) before the new value counts, and the sink must be
// within it 60 ms after the change (USB Type-C R2.0, tables 4-29 and 4-31, section 4.5.2.3). A higher
// class only after five equal readings, so that a moment's reading cannot raise the limits.
inline constexpr uint8_t kReadingsToLower = 2;
inline constexpr uint8_t kReadingsToRaise = 5;

class SourceTracker {
public:
    // Takes one reading's class; returns the class as now settled (Unknown until the first is).
    SourceCurrent feed(SourceCurrent reading);
    SourceCurrent settled() const { return settled_; }

private:
    SourceCurrent settled_ = SourceCurrent::Unknown;
    SourceCurrent candidate_ = SourceCurrent::Unknown;
    uint8_t count_ = 0;
};

}  // namespace board
