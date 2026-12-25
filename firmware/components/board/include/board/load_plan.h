// What a unit runs on a USB-A charger that it has recognised by itself (board/usb_charger.h). Nothing
// says how strong such a charger is: BC 1.2 lets a device ask for up to 1.5 A, but the voltage may sag
// above 0.5 A. So the unit tries everything, and if the power keeps going it leaves loads out at the next
// start. It never gives up: the last step keeps the sensors and Wi-Fi, and the brake in start_guard.h
// spaces quick failures out. Pure, tested on the PC.
//
// A charger that is only just too weak fails when a display refresh, a CO2 pulse and the radio meet, which
// can take an hour. So a start counts as failed if the power goes at any time in its first day, and only a
// run of a whole day clears the count. Somebody pulling the plug looks the same: it takes three in a row
// to leave the first load out. After a whole day the next loss of power tries everything again, in case
// the unit has moved to a better charger.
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
    static constexpr uint8_t kFailuresAtAll = 3;
    static constexpr uint8_t kFailuresBelow = 2;
    // A reduced level is reported as lasting after this long.
    static constexpr uint32_t kReportS = 600;

    LoadLevel level = LoadLevel::All;
    uint8_t failures = 0;  // at this level, without a whole day between them
    bool lasted = false;   // has run for a whole day at this level

    bool operator==(const LoadPlan &) const = default;
};

constexpr uint8_t encode(const LoadPlan &p)
{
    return static_cast<uint8_t>(static_cast<unsigned>(p.level) | static_cast<unsigned>(p.failures) << 2U |
                                (p.lasted ? 0x10U : 0U));
}

// The record once a start has run for a whole day.
constexpr LoadPlan lasted(const LoadPlan &p) { return {p.level, 0, true}; }

// Without a record: the first start is not the end of a failed one.
inline constexpr LoadPlan kNoPlanYet = lasted({});

// The plan for this start. `power_lost`: the chip started because of its supply (or the RESET button,
// which looks the same), not a restart or a crash. `radar`: a radar is installed; without one there is
// no use in the step that drops it.
constexpr LoadPlan next_start(LoadPlan p, bool power_lost, bool radar)
{
    if (!power_lost) {
        return p;
    }
    if (p.lasted) {
        return {};
    }
    if (p.level == LoadLevel::NoDisplay) {
        return p;
    }
    ++p.failures;
    if (p.failures >= (p.level == LoadLevel::All ? LoadPlan::kFailuresAtAll : LoadPlan::kFailuresBelow)) {
        return {p.level == LoadLevel::All && radar ? LoadLevel::NoRadar : LoadLevel::NoDisplay, 0, false};
    }
    return p;
}

// Anything that encode() cannot have written: start from scratch.
constexpr LoadPlan decode_load_plan(uint8_t stored)
{
    const LoadPlan p{static_cast<LoadLevel>(stored & 3U), static_cast<uint8_t>((stored >> 2U) & 3U), (stored & 0x10U) != 0};
    return (stored & 0xE0U) != 0 || p.level > LoadLevel::NoDisplay || p.failures >= LoadPlan::kFailuresAtAll ? kNoPlanYet : p;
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
