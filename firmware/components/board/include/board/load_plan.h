// What a unit runs on a USB-A charger that it has recognised by itself (board/usb_charger.h). Nothing
// says how strong such a charger is, so the unit switches its loads on one after the other and watches the
// voltage (board/supply_sag.h). If it sags too far, one load after the other goes off while the unit keeps
// running. The display stays (decided 2026-12-25): it tells what is wrong. So do temperature, humidity,
// pressure, gas, light, sound and the interval of the messages; without them hardly anything is saved.
//
// Some chargers cut out without a sag that could be seen first. For those the losses of power are counted.
// Somebody pulling the plug looks the same, so it takes several without a whole day of running in between.
// Only this can end the display: if the first refresh of a start, with everything else still off, takes the
// supply down three times in a row, or as the very last step. The status LED is then the only sign.
//
// What a sag has shown is tried again at the next power-on: that costs no restart, and the charger may be
// another one. What the count has shown is tried again after a whole day. It never gives up: the sensors
// and Wi-Fi stay, and the brake in start_guard.h spaces quick failures out. Pure, tested on the PC.
#pragma once

#include <cstdint>
#include <string>
#include <string_view>

namespace board {

// The loads that can go, the first to go in the lowest bit. Stored as these numbers.
using LoadMask = uint8_t;
namespace load {
inline constexpr LoadMask kRadar = 0x01;    // the radar's 5 V
inline constexpr LoadMask kScan = 0x02;     // the Bluetooth tag scan
inline constexpr LoadMask kFastCo2 = 0x04;  // CO2 more often than every 30 s
inline constexpr LoadMask kCo2 = 0x08;      // CO2 altogether
inline constexpr LoadMask kDisplay = 0x10;
inline constexpr LoadMask kAll = 0x1F;
}  // namespace load

struct LoadPlan {
    static constexpr uint32_t kLastedS = 24 * 3600;
    static constexpr uint8_t kFailuresFirst = 5;    // losses in a row that take the first step,
    static constexpr uint8_t kFailuresNext = 3;     // each further one,
    static constexpr uint8_t kRefreshFailures = 3;  // and in the first refresh of a start

    LoadMask counted = 0;   // off because of losses of power
    LoadMask measured = 0;  // off because of a sag
    uint8_t failures = 0;   // losses of power without a whole day between them
    uint8_t refresh_failures = 0;
    bool lasted = false;         // has run like this for a whole day
    bool first_refresh = false;  // the display's first refresh of this start has not ended yet

    constexpr LoadMask off() const { return counted | measured; }
    bool operator==(const LoadPlan &) const = default;
};

constexpr uint32_t encode(const LoadPlan &p)
{
    return static_cast<uint32_t>(p.counted) | static_cast<uint32_t>(p.measured) << 5U |
           static_cast<uint32_t>(p.failures) << 10U | static_cast<uint32_t>(p.refresh_failures) << 13U |
           (p.lasted ? 0x8000U : 0U) | (p.first_refresh ? 0x10000U : 0U);
}

// The record once a start has run for a whole day.
constexpr LoadPlan lasted(LoadPlan p)
{
    p.failures = 0;
    p.refresh_failures = 0;
    p.lasted = true;
    return p;
}

// The record once a sag has taken more loads off.
constexpr LoadPlan sagged(LoadPlan p, LoadMask off)
{
    p.measured = static_cast<LoadMask>(off & ~p.counted);
    p.lasted = false;
    return p;
}

// The record once the first refresh of a start has ended, however it did.
constexpr LoadPlan refreshed(LoadPlan p)
{
    p.first_refresh = false;
    p.refresh_failures = 0;
    return p;
}

// Without a record: the first start is not the end of a failed one.
inline constexpr LoadPlan kNoPlanYet = lasted(LoadPlan{});

// The next step of the count. Coarser than after a sag: every failure costs a restart.
constexpr LoadMask next_counted(LoadMask counted, LoadMask fitted)
{
    constexpr LoadMask kSteps[] = {load::kRadar | load::kScan | load::kFastCo2, load::kCo2, load::kDisplay};
    for (const LoadMask step : kSteps) {
        if ((fitted & step & ~counted) != 0) {
            return static_cast<LoadMask>(counted | (fitted & step));
        }
    }
    return counted;
}

// The plan for this start. `power_lost`: the chip started because of its supply (or the RESET button,
// which looks the same), not a restart or a crash. `fitted`: the loads this unit has and uses.
constexpr LoadPlan next_start(LoadPlan p, bool power_lost, LoadMask fitted)
{
    p.counted &= fitted;
    p.measured &= fitted;
    if (power_lost && p.lasted) {
        p = {};
    } else if (power_lost) {
        p.measured = 0;
        if (p.first_refresh) {
            if (++p.refresh_failures >= LoadPlan::kRefreshFailures) {
                p.counted |= load::kDisplay & fitted;
                p.refresh_failures = 0;
            }
        } else if (next_counted(p.counted, fitted) != p.counted &&
                   ++p.failures >= (p.counted == 0 ? LoadPlan::kFailuresFirst : LoadPlan::kFailuresNext)) {
            p.counted = next_counted(p.counted, fitted);
            p.failures = 0;
        }
    }
    p.first_refresh = (fitted & ~p.off() & load::kDisplay) != 0;
    return p;
}

// Anything that encode() cannot have written: start from scratch.
constexpr LoadPlan decode_load_plan(uint32_t stored)
{
    LoadPlan p;
    p.counted = static_cast<LoadMask>(stored & load::kAll);
    p.measured = static_cast<LoadMask>((stored >> 5U) & load::kAll);
    p.failures = static_cast<uint8_t>((stored >> 10U) & 7U);
    p.refresh_failures = static_cast<uint8_t>((stored >> 13U) & 3U);
    p.lasted = (stored & 0x8000U) != 0;
    p.first_refresh = (stored & 0x10000U) != 0;
    const bool valid = (stored >> 17U) == 0 && p.failures < LoadPlan::kFailuresFirst &&
                       p.refresh_failures < LoadPlan::kRefreshFailures;
    return valid ? p : kNoPlanYet;
}

// What a sag takes off next: the first load in the order above that is on at this moment; 0 if none is.
// Never the display, which is not in `active` either: a refresh that ends in spite of the sag has done its work.
constexpr LoadMask after_sag(LoadMask off, LoadMask active)
{
    const unsigned on = active & ~off & (load::kAll & ~load::kDisplay);
    return static_cast<LoadMask>(on & (~on + 1U));
}

// For the diagnostic message, Home Assistant and the portal. "none": the supply sags, but nothing had to go.
inline std::string left_out_text(LoadMask off, bool weak)
{
    std::string text;
    const auto add = [&text](bool is_off, std::string_view name) {
        if (is_off) {
            text += text.empty() ? "" : ", ";
            text += name;
        }
    };
    add((off & load::kRadar) != 0, "radar");
    add((off & load::kScan) != 0, "tag scan");
    add((off & (load::kFastCo2 | load::kCo2)) == load::kFastCo2, "fast CO2");
    add((off & load::kCo2) != 0, "CO2");
    add((off & load::kDisplay) != 0, "display");
    return text.empty() && weak ? "none" : text;
}

// For the bottom line of the display: what somebody would miss. At its longest it takes the whole line.
inline std::string weak_charger_text(LoadMask off)
{
    std::string text;
    const auto add = [&text](bool is_off, std::string_view name) {
        if (is_off) {
            text += text.empty() ? ": no " : "/";
            text += name;
        }
    };
    add((off & load::kRadar) != 0, "radar");
    add((off & load::kScan) != 0, "tags");
    add((off & load::kCo2) != 0, "CO2");
    return "Weak charger" + text;
}

}  // namespace board
