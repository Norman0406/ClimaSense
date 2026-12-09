// Board revisions and how the firmware tells them apart (docs/decisions.md, "Board revisions").
// One firmware image runs on every revision; it reads the board ID before it sets up any pin
// whose use differs between revisions. Pure, tested on the PC.
#pragma once

#include <cstdint>
#include <string_view>

namespace board {

enum class Revision : uint8_t {
    Unknown,  // an ID this firmware does not know: only what is the same on every board is used
    R1_0,
    R2_0,
};

// IO2 is the board ID. It is read twice at start, with the chip's internal pull-up and with its
// internal pull-down (about 45 kOhm each):
//   high, then low (it follows the pull)   nothing on IO2              revision 1.0
//   low both times                         pulled to ground (R22)      revision 2.0
//   high both times                        pulled high: a later board  unknown
//   low with the pull-up, high with the pull-down: not a board         unknown
Revision classify_board_id(bool high_with_pull_up, bool high_with_pull_down);

// The parts a revision carries beyond revision 1.0's four sensors, known from the board ID alone
// (like the display's lines: whether a part answers is found out later, by its driver). Revision 2.0
// has the microphone ICS-43434 and the light sensor VEML6031X00 (decided 2026-12-06). The pressure
// sensor is a BMP580 on revision 1.0 and a BMP581 on revision 2.0 (decided 2026-12-07); one driver
// serves both (sensors/bmp58x.h), the name is only shown.
struct BoardParts {
    bool microphone = false;
    bool light_sensor = false;
    std::string_view pressure_sensor = "BMP58x";  // a board this firmware does not know
};

constexpr BoardParts parts(Revision revision)
{
    switch (revision) {
    case Revision::R1_0: return BoardParts{.pressure_sensor = "BMP580"};
    case Revision::R2_0: return BoardParts{.microphone = true, .light_sensor = true, .pressure_sensor = "BMP581"};
    case Revision::Unknown: break;
    }
    return BoardParts{};
}

// "1.0", "2.0" or "unknown".
std::string_view to_string(Revision revision);

// The first firmware that reads the board ID. Every older one drives the pins as revision 1.0's.
inline constexpr std::string_view kFirstRevisionAwareFirmware = "0.9.0";

// The first release with revision 2.0's pin map as the board is built: its pins were re-assigned on
// 2026-12-07 (the lines to the sensor island) and 2026-12-08 (SENS_EN on IO8, IO1 reads CC).
// Releases 0.9.0 to 0.14.0 read the board ID but carry the map from before: on a 2.0 board they
// drive IO11 (the panel's BUSY output) as QWIIC_EN and clock display data onto IO3 (RADAR_EN, the
// LD2412's 5 V switch), IO18 (the radar's serial input), IO4 and IO5 (the microphone's clock and data
// output). If the release
// that brings this map gets another number, change this first.
inline constexpr std::string_view kFirstRevision2Firmware = "0.15.0";

// The oldest release a board takes as an update, even a forced one (ota::set_version_floor):
// nothing on revision 1.0; on revision 2.0 the first release with its map (above); on a board this
// firmware does not know, the first firmware that reads the board ID. Revision 1.0 firmware on a
// 2.0 board drives IO11 (the panel's BUSY output there) and IO18 (the radar's serial input, whose
// module may be unpowered) as outputs.
std::string_view min_firmware(Revision revision);

}  // namespace board
