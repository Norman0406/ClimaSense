// What the USB-C source offers, read on its CC lines (revision 2.0 since 2026-12-08: CC1 and CC2 each
// through 100 kOhm to one node with 100 nF, read by IO1, CC_SENSE; docs/hardware/rev-2.0.md,
// "Firmware"). Pure, tested on the PC; the ADC and the 10 ms polling are in board.cpp.
//
// The node is 0.512 (0.507 to 0.517) of the voltage on the CC line that faces the source (USB Type-C
// R2.0, table 4-36, the sink's voltage ranges for each Rp). The board's limits follow from it
// (docs/hardware/rev-2.0.md, "Power budget"): 1.5 A supports normal operation only without radar.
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
enum class PowerHistory : uint32_t {
    Clear = 0, Brownout = 0x42524f57, LostGrant = 0x4c4f5354,
    LostDedicated = 0x44454449, Lockout = 0x4c4f434b,
};

constexpr PowerHistory recovery_state(PowerHistory previous, bool brownout, bool software_reset)
{
    if (brownout && previous == PowerHistory::Brownout) {
        return PowerHistory::Lockout;
    }
    if ((software_reset || brownout) && (previous == PowerHistory::LostGrant ||
                           previous == PowerHistory::LostDedicated || previous == PowerHistory::Lockout)) {
        return previous;
    }
    return PowerHistory::Clear;
}

// Keep a pending restriction through rollback and subsequent software resets.
constexpr PowerHistory retain_history(PowerHistory recovery, bool brownout)
{
    return recovery == PowerHistory::Clear && brownout ? PowerHistory::Brownout : recovery;
}

// Require five uninterrupted seconds of the same observed class (the existing
// charger cancellation window). Break continuity after two missed 10 ms polls.
class RecoveryWindow {
public:
    SourceCurrent feed(SourceCurrent sample, int64_t now_us)
    {
        if (sample != last_ || now_us - previous_us_ > 30'000) {
            since_us_ = now_us;
        }
        previous_us_ = now_us;
        last_ = sample;
        return now_us - since_us_ >= 5'000'000 ? sample : SourceCurrent::Unknown;
    }

private:
    SourceCurrent last_ = SourceCurrent::Unknown;
    int64_t previous_us_ = 0;
    int64_t since_us_ = 0;
};

// An A-to-C cable advertises Default. Missing CC never enables the override.
// Only select the override at startup, never on a downgrade from USB-C.
enum class PowerMode : uint8_t { Restricted, SetupOnly, TypeC, DedicatedUsbA };

// The 3.3 V radar shares the sensor enable. A missing declaration must
// reserve power for it, even before any serial communication is possible.
constexpr PowerMode power_mode(SourceCurrent current, bool dedicated, bool host_seen, bool recovery, bool no_radar)
{
    if (recovery) {
        return PowerMode::Restricted;
    }
    if (current == SourceCurrent::A3_0 || (current == SourceCurrent::A1_5 && no_radar)) {
        return PowerMode::TypeC;
    }
    if (current == SourceCurrent::A1_5) {
        return PowerMode::SetupOnly;
    }
    return dedicated && !host_seen && current == SourceCurrent::Default
               ? PowerMode::DedicatedUsbA : PowerMode::Restricted;
}

constexpr PowerHistory on_withdrawal(PowerHistory history, PowerMode previous, bool host_seen)
{
    if (history != PowerHistory::Clear || previous == PowerMode::Restricted) {
        return PowerHistory::Lockout;
    }
    if (previous == PowerMode::DedicatedUsbA) {
        return host_seen ? PowerHistory::Lockout : PowerHistory::LostDedicated;
    }
    return PowerHistory::LostGrant;
}

constexpr PowerMode restored_mode(PowerHistory history, SourceCurrent stable, bool dedicated,
                                  bool host_seen, bool no_radar)
{
    const auto mode = power_mode(stable, dedicated, host_seen, false, no_radar);
    if (history == PowerHistory::LostDedicated && mode == PowerMode::DedicatedUsbA) {
        return mode;
    }
    if (history == PowerHistory::LostGrant && (mode == PowerMode::TypeC || mode == PowerMode::SetupOnly)) {
        return mode;
    }
    return PowerMode::Restricted;
}

constexpr bool still_powered(PowerMode mode, SourceCurrent current, bool host_seen, bool no_radar)
{
    // An upgrade never starts loads mid-session. A downgrade cannot fall back to USB-A.
    if (mode == PowerMode::SetupOnly) {
        return current == SourceCurrent::A1_5 || current == SourceCurrent::A3_0;
    }
    return mode != PowerMode::Restricted &&
           power_mode(current, mode == PowerMode::DedicatedUsbA, host_seen, false, no_radar) == mode;
}

constexpr bool permits_loads(PowerMode mode, SourceCurrent current, bool host_seen, bool no_radar, bool radar)
{
    return mode != PowerMode::SetupOnly && !(radar && no_radar) &&
           still_powered(mode, current, host_seen, no_radar);
}

// Do not publish stale permission between a raw drop and tracker settlement.
// Never turn an unconfirmed change into permission for the USB-A override.
constexpr SourceCurrent qualified_source(SourceCurrent settled, SourceCurrent reading)
{
    if (settled == reading) {
        return settled;
    }
    if (settled == SourceCurrent::A1_5 && reading == SourceCurrent::A3_0) {
        return settled;
    }
    if (settled == SourceCurrent::A3_0 && reading == SourceCurrent::A1_5) {
        return reading;
    }
    return SourceCurrent::Unknown;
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
