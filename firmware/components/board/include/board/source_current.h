// What the USB-C source offers, read on its CC lines (revision 2.0 since 2026-12-08: CC1 and CC2 each
// through 100 kOhm to one node with 100 nF, read by IO1, CC_SENSE; docs/hardware/rev-2.0.md,
// "Firmware"). Pure, tested on the PC; the ADC frames of 10 ms are in adc_frame.h.
//
// The nominal ratio is 0.512 with an open unused contact. Cable termination
// and resistor spread also matter. See docs/research/rev-2.0-hardware-bounds.py.
#pragma once

#include <array>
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

// Only accept unambiguous bands of the single-active-CC screen (mV).
// Retain the existing raise thresholds. Both gaps and overrange revoke
// permission, including for a saved dedicated charger.
SourceCurrent classify_cc_mv(int node_mv);
SourceCurrent classify_cc_poll(const std::array<int, 4> &samples);

std::string_view to_string(SourceCurrent current);

// RTC memory can be lost on complete power removal. Never use it to grant power.
enum class PowerHistory : uint32_t {
    Clear = 0, Brownout = 0x42524f57, LostGrant = 0x4c4f5354,
    LostDedicated = 0x44454449, Lockout = 0x4c4f434b,
};

// `software_reset`: any reset of the processor alone, after which RTC memory still holds what this
// firmware wrote and the supply was not interrupted: a restart, but also a crash or a watchdog.
constexpr PowerHistory recovery_state(PowerHistory previous, bool brownout, bool software_reset)
{
    if (brownout && previous == PowerHistory::Brownout) {
        return PowerHistory::Lockout;
    }
    if ((software_reset || brownout) && (previous == PowerHistory::LostGrant ||
                           previous == PowerHistory::LostDedicated || previous == PowerHistory::Lockout)) {
        // A brownout may have interrupted an attempted restore. Don't retry it again.
        return brownout ? PowerHistory::Lockout : previous;
    }
    return PowerHistory::Clear;
}

// Keep a pending restriction through rollback and subsequent software resets. A first brownout does
// not restrict anything, but stays on record through software resets too, so that a restart between
// two brownouts does not hide that there were two (QuietTimer clears it).
constexpr PowerHistory retain_history(PowerHistory previous, PowerHistory recovery, bool brownout, bool software_reset)
{
    const bool pending = brownout || (software_reset && previous == PowerHistory::Brownout);
    return recovery == PowerHistory::Clear && pending ? PowerHistory::Brownout : recovery;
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

std::string_view to_string(PowerMode mode);

// Whether a radar may run on 1.5 A USB-C. Off until the first board with a radar has met the limits in
// docs/firmware/architecture.md, "A radar on 1.5 A USB-C": so far there is only a calculation (up to
// 0.96 A as a ten-second mean, peaks of 1.3 to 1.6 A).
inline constexpr bool kRadarOn1A5 = false;

// The 3.3 V radar shares the sensor enable. A missing declaration must
// reserve power for it, even before any serial communication is possible.
constexpr PowerMode power_mode(SourceCurrent current, bool dedicated, bool host_seen, bool recovery, bool no_radar,
                               bool radar_on_1a5 = kRadarOn1A5)
{
    if (recovery) {
        return PowerMode::Restricted;
    }
    if (current == SourceCurrent::A3_0 || (current == SourceCurrent::A1_5 && (no_radar || radar_on_1a5))) {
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

// A unit that started restricted keeps looking: the first decision comes 200 ms after the start, when
// a charger may still be sending its offers. `stable` has been the same for five seconds
// (RecoveryWindow), as long as the first look for a dedicated charger takes. Nothing has been switched
// on by then, so a grant is the same as one at the start. A lockout ends only without power.
constexpr PowerMode late_mode(PowerHistory history, SourceCurrent stable, bool dedicated, bool host_seen,
                              bool no_radar)
{
    return history == PowerHistory::Clear ? power_mode(stable, dedicated, host_seen, false, no_radar)
                                          : restored_mode(history, stable, dedicated, host_seen, no_radar);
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

// Ten minutes with loads granted and no withdrawal show that the source carries the unit. An older
// withdrawal or brownout then no longer counts, so two harmless events days apart cannot lock it out.
// A lockout does not end this way: it never grants anything.
class QuietTimer {
public:
    static constexpr int64_t kQuietUs = 10LL * 60 * 1'000'000;

    // Once per poll; true once the ten minutes are complete, and again after every further ten.
    bool feed(PowerMode mode, int64_t now_us)
    {
        if (mode != PowerMode::TypeC && mode != PowerMode::DedicatedUsbA) {
            running_ = false;
            return false;
        }
        if (!running_) {
            running_ = true;
            since_us_ = now_us;
        }
        if (now_us - since_us_ < kQuietUs) {
            return false;
        }
        since_us_ = now_us;
        return true;
    }

private:
    bool running_ = false;
    int64_t since_us_ = 0;
};

// One reading every 10 ms. The settled class is the only one the firmware acts on.
//
// A charger with USB Power Delivery sends messages on the CC line (its offers up to 50 times, 100 to
// 200 ms apart). A burst pulls the filtered node down for at most 8.9 ms, so it can spoil one reading,
// or two next to each other if the second falls on the recovering edge, never three. A sink may not
// judge the line during messages anyway: a new value must have been there for tRpValueChange, 10 to
// 20 ms (USB Type-C R2.0, table 4-31, section 4.5.2.3). So a lower class, no class or a failed reading
// revokes the settled one only as the third reading in a row that does not support it. They need not
// be equal to each other: during a real change the node passes through the classes in between.
//
// A real change has to be answered within tSinkAdj, 60 ms (table 4-29). With the largest resistance and
// capacitance (53.1 kOhm, 126.5 nF: 6.72 ms) the node has left the old class at most 22.4 ms after the
// change. The ADC takes a reading every 10 ms by itself, up to 0.4 ms early or late, and the task sees it
// up to 0.4 ms later: 53.2 ms at the third. On the way from
// 3 A to less than 1.5 A the node can stay in the 1.5 A band for three readings. So that this does not
// start a second full count, two more readings are enough directly after a step down to 1.5 A. One
// reading lost on the way still fits with nominal parts (48 ms without), not with all at their limit.
// A flash erase does not fit: it stops this for 70 ms, at worst 500 ms
// (docs/firmware/architecture.md, "Rev 2.0 power fault handling").
//
// A higher class needs five equal readings, also at startup.
inline constexpr uint8_t kReadingsToLower = 3;
inline constexpr uint8_t kReadingsToRaise = 5;

class SourceTracker {
public:
    // Takes one reading's class; returns the class as now settled (Unknown until the first is).
    SourceCurrent feed(SourceCurrent reading);
    SourceCurrent settled() const { return settled_; }

private:
    SourceCurrent settled_ = SourceCurrent::Unknown;
    SourceCurrent last_ = SourceCurrent::Unknown;
    uint8_t equal_ = 0;    // readings in a row of the class `last_`
    uint8_t against_ = 0;  // readings in a row that do not support `settled_`
};

}  // namespace board
