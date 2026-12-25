// What a unit runs on a USB-A charger that it has recognised by itself (board/usb_charger.h). Nothing
// says how strong such a charger is: BC 1.2 lets a device ask for up to 1.5 A, but the voltage may sag
// above 0.5 A. So the unit tries everything, and if the supply collapses it leaves loads out at the next
// start. It never gives up: the last step keeps the sensors and Wi-Fi, and the brake in start_guard.h
// spaces the starts out. Pure, tested on the PC.
//
// The record is in flash. A start that is "trying" has not yet run for ten minutes, which covers several
// display refreshes, CO2 pulses and radio peaks. If the power goes before that, the start has failed.
// Somebody pulling the plug looks the same, so everything on is only left after two failures in a row.
// After a run that lasted, the next loss of power counts as moving the unit: it tries everything again,
// and one failure is enough to return to what had worked.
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
    static constexpr uint32_t kProvenS = 600;

    LoadLevel level = LoadLevel::All;
    LoadLevel worked = LoadLevel::All;  // what to return to if trying everything fails
    bool trying = false;
    bool failed_once = false;

    bool operator==(const LoadPlan &) const = default;
};

constexpr uint8_t encode(const LoadPlan &p)
{
    return static_cast<uint8_t>(static_cast<unsigned>(p.level) | static_cast<unsigned>(p.worked) << 2U |
                                (p.trying ? 0x10U : 0U) | (p.failed_once ? 0x20U : 0U));
}

// Anything that encode() cannot have written: start from scratch.
constexpr LoadPlan decode_load_plan(uint8_t stored)
{
    const unsigned level = stored & 3U;
    const unsigned worked = (stored >> 2U) & 3U;
    if (level > 2 || worked > 2 || (stored & 0xC0U) != 0) {
        return {};
    }
    return {static_cast<LoadLevel>(level), static_cast<LoadLevel>(worked), (stored & 0x10U) != 0, (stored & 0x20U) != 0};
}

// The plan for this start. `power_lost`: the chip started because of its supply, not a restart or a
// crash. `radar`: a radar is installed; without one there is no use in the step that drops it.
constexpr LoadPlan next_start(LoadPlan p, bool power_lost, bool radar)
{
    if (!power_lost) {
        p.trying = true;
        return p;
    }
    if (!p.trying) {
        return {LoadLevel::All, p.level, true, false};
    }
    if (p.level < p.worked) {
        p.level = p.worked;
        p.failed_once = false;
    } else if (p.level == LoadLevel::All && !p.failed_once) {
        p.failed_once = true;
    } else {
        p.level = p.level == LoadLevel::All && radar ? LoadLevel::NoRadar : LoadLevel::NoDisplay;
        p.worked = p.level;
        p.failed_once = false;
    }
    return p;
}

// After kProvenS with the loads on.
constexpr LoadPlan proven(const LoadPlan &p) { return {p.level, p.level, false, false}; }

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
