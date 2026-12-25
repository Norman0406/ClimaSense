// What a unit runs on a USB-A charger that it has recognised by itself (board/usb_charger.h). Nothing
// says how strong such a charger is, so the unit switches its loads on one after the other and watches the
// voltage (board/supply_sag.h). If it sags too far, the next load goes off while the unit keeps running,
// and the record says so for restarts. The next time it gets power it tries everything again: that costs
// no restart, and the charger may be another one.
//
// Some chargers cut out without a sag that could be seen first. For those the losses of power are counted.
// Somebody pulling the plug looks the same, so it takes five without a whole day of running in between
// to leave out the first load, and three for the next. A whole day clears the count, and after it the next
// loss of power tries everything again. It never gives up: the last step keeps the sensors and Wi-Fi, and
// the brake in start_guard.h spaces quick failures out. Pure, tested on the PC.
#pragma once

#include <cstdint>
#include <string_view>

namespace board {

// In the order the loads are dropped. Stored as these numbers: never reuse one.
enum class LoadLevel : uint8_t {
    All = 0,
    NoRadar = 1,    // without the radar's 5 V
    NoDisplay = 2,  // without the display either: its last picture stays
};

struct LoadPlan {
    static constexpr uint32_t kLastedS = 24 * 3600;
    // Losses of power in a row that take the next step: with everything on, and at NoRadar.
    static constexpr uint8_t kFailuresAtAll = 5;
    static constexpr uint8_t kFailuresBelow = 3;
    // The status LED shows a reduced level after this long: a start that fails is soon followed by the next.
    static constexpr uint32_t kReportS = 600;

    LoadLevel level = LoadLevel::All;
    uint8_t failures = 0;   // losses of power without a whole day between them
    bool lasted = false;    // has run for a whole day at this level
    bool measured = false;  // the level comes from the voltage, not from counting

    bool operator==(const LoadPlan &) const = default;
};

constexpr uint8_t encode(const LoadPlan &p)
{
    return static_cast<uint8_t>(static_cast<unsigned>(p.level) | static_cast<unsigned>(p.failures) << 2U |
                                (p.lasted ? 0x20U : 0U) | (p.measured ? 0x40U : 0U));
}

// The record once a start has run for a whole day.
constexpr LoadPlan lasted(const LoadPlan &p) { return {p.level, 0, true, false}; }

// The record once the voltage has shown that only `level` can run.
constexpr LoadPlan sagged(const LoadPlan &p, LoadLevel level) { return {level, p.failures, false, true}; }

// Without a record: the first start is not the end of a failed one.
inline constexpr LoadPlan kNoPlanYet = lasted({});

// The plan for this start. `power_lost`: the chip started because of its supply (or the RESET button,
// which looks the same), not a restart or a crash. `radar`: a radar is installed; without one there is
// no use in the step that drops it.
constexpr LoadPlan next_start(const LoadPlan &p, bool power_lost, bool radar)
{
    if (!power_lost) {
        return p;
    }
    if (p.lasted) {
        return {};
    }
    const LoadLevel from = p.measured ? LoadLevel::All : p.level;
    if (from == LoadLevel::NoDisplay) {
        return p;
    }
    const auto failures = static_cast<uint8_t>(p.failures + 1);
    if (failures >= (from == LoadLevel::All ? LoadPlan::kFailuresAtAll : LoadPlan::kFailuresBelow)) {
        return {from == LoadLevel::All && radar ? LoadLevel::NoRadar : LoadLevel::NoDisplay, 0, false, false};
    }
    return {from, failures, false, false};
}

// Anything that encode() cannot have written: start from scratch.
constexpr LoadPlan decode_load_plan(uint8_t stored)
{
    const LoadPlan p{static_cast<LoadLevel>(stored & 3U), static_cast<uint8_t>((stored >> 2U) & 7U),
                     (stored & 0x20U) != 0, (stored & 0x40U) != 0};
    return (stored & 0x80U) != 0 || p.level > LoadLevel::NoDisplay || p.failures >= LoadPlan::kFailuresAtAll ? kNoPlanYet : p;
}

// What is left out, for the diagnostic message; empty if nothing is.
constexpr std::string_view left_out(LoadLevel level, bool radar)
{
    switch (level) {
    case LoadLevel::All:       return {};
    case LoadLevel::NoRadar:   return radar ? std::string_view("radar") : std::string_view();
    case LoadLevel::NoDisplay: return radar ? std::string_view("radar, display") : std::string_view("display");
    }
    return {};
}

}  // namespace board
