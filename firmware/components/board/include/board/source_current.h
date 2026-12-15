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
    None,     // missing CC, no grant
    Default,  // default advertisement, no guaranteed host allocation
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

// RTC memory can be lost on complete power removal. Never use it to grant power.
enum class PowerHistory : uint32_t { Clear = 0, Brownout = 0x42524f57, LostGrant = 0x4c4f5354 };

constexpr bool recovery_required(PowerHistory previous, bool brownout, bool software_reset)
{
    return (brownout && previous == PowerHistory::Brownout) ||
           (software_reset && previous == PowerHistory::LostGrant);
}

// An A-to-C cable advertises Default. Missing CC never enables the override.
// Only select the override at startup, never on a downgrade from USB-C.
enum class PowerMode : uint8_t { Restricted, TypeC, DedicatedUsbA };

constexpr PowerMode power_mode(SourceCurrent current, bool dedicated, bool host_seen, bool recovery)
{
    if (recovery) {
        return PowerMode::Restricted;
    }
    if (current == SourceCurrent::A1_5 || current == SourceCurrent::A3_0) {
        return PowerMode::TypeC;
    }
    return dedicated && !host_seen && current == SourceCurrent::Default
               ? PowerMode::DedicatedUsbA : PowerMode::Restricted;
}

constexpr bool still_powered(PowerMode mode, SourceCurrent current, bool host_seen)
{
    return mode != PowerMode::Restricted &&
           power_mode(current, mode == PowerMode::DedicatedUsbA, host_seen, false) == mode;
}

// One reading every 10 ms or so. A lower class (or first default) is taken after two equal readings:
// the source waits tRpValueChange (10 to 20 ms) before the new value counts, and the sink must be
// within it 60 ms after the change (USB Type-C R2.0, tables 4-29 and 4-31, section 4.5.2.3). A higher
// class needs five equal readings even on startup. A failed sample immediately revokes the grant.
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
