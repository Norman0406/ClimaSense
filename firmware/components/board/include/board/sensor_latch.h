// Why the sensor supply stays switched off across restarts and power cuts (revision 2.0). Pure,
// tested on the PC.
//
// A hard short behind the gas sensor's supply resistor (R14) heats it with 1.4 to 2.3 W, and the
// regulator (U3) restarts by itself after every thermal cut-out, so nothing on the board ends such a
// fault (docs/decisions.md, "Rev 2.0 heat from supply faults on 22 December 2026"). The sensor task
// therefore switches the supply off and records why. The record is kept in flash, outside the
// settings: only the setup portal's checkbox clears it, which needs somebody at the unit.
#pragma once

#include <cstdint>
#include <string_view>

namespace board {

// Stored as this number: never reuse one.
enum class SensorLatch : uint8_t {
    None = 0,
    GasSilent = 1,      // the gas sensor stopped answering, others still do (sensors/gas_watch.h)
    AllSilent = 2,      // no sensor answers: a short on the whole supply, or a dead bus
    Unreadable = 0xFF,  // never stored: the record is there but cannot be read or is not known
};

// The record as read from flash. `readable` is false when reading failed for another reason than
// "never written". A record this firmware cannot interpret keeps the supply off as well: a newer
// firmware may have written it.
constexpr SensorLatch decode_sensor_latch(bool readable, uint8_t stored)
{
    if (!readable) {
        return SensorLatch::Unreadable;
    }
    switch (stored) {
    case static_cast<uint8_t>(SensorLatch::None):
        return SensorLatch::None;
    case static_cast<uint8_t>(SensorLatch::GasSilent):
        return SensorLatch::GasSilent;
    case static_cast<uint8_t>(SensorLatch::AllSilent):
        return SensorLatch::AllSilent;
    default:
        return SensorLatch::Unreadable;
    }
}

// For MQTT; empty while the supply is not held off.
constexpr std::string_view to_string(SensorLatch latch)
{
    switch (latch) {
    case SensorLatch::None:
        return {};
    case SensorLatch::GasSilent:
        return "gas_silent";
    case SensorLatch::AllSilent:
        return "all_silent";
    case SensorLatch::Unreadable:
        break;
    }
    return "unreadable_record";
}

// The same for the setup portal, as the end of "The sensor supply is off because ...".
constexpr std::string_view explain(SensorLatch latch)
{
    switch (latch) {
    case SensorLatch::None:
        return {};
    case SensorLatch::GasSilent:
        return "the gas sensor stopped answering";
    case SensorLatch::AllSilent:
        return "no sensor answers";
    case SensorLatch::Unreadable:
        break;
    }
    return "the record of an earlier fault cannot be read";
}

}  // namespace board
