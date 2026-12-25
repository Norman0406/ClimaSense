// Board revisions and how the firmware tells them apart (docs/decisions.md, "Board revisions").
// One firmware image runs on every revision; it reads the board ID before it sets up any pin
// whose use differs between revisions. Pure, tested on the PC.
#pragma once

#include <cstdint>
#include <string_view>

namespace board {

enum class Revision : uint8_t {
    Unknown,  // an ID this firmware does not know: only what is the same on every board is used
    R1_0 = 1,  // persisted in the hardware identity record
    R2_0 = 2,
};

// IO2 is the board ID. It is read twice at start, with the chip's internal pull-up and with its
// internal pull-down (about 45 kOhm each):
//   high, then low (it follows the pull)   nothing on IO2              revision 1.0
//   low both times                         pulled to ground (R22)      revision 2.0
//   high both times                        pulled high: a later board  unknown
//   low with the pull-up, high with the pull-down: not a board         unknown
Revision classify_board_id(bool high_with_pull_up, bool high_with_pull_down);

// A missing ID resistor on 2.0 is electrically identical to a legacy 1.0.
// First installation still needs an unpowered inspection before enrollment.
constexpr bool valid_identity(Revision first, Revision second, uint8_t enrolled)
{
    return first != Revision::Unknown && first == second &&
           (enrolled == 0 || enrolled == static_cast<uint8_t>(first));
}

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

// One bit per revision, for the marker in the image that says which boards it is built for
// (ota::BoardMarker). 0 for an unknown board. Never give a bit a new meaning.
constexpr uint32_t revision_bit(Revision revision)
{
    return revision == Revision::Unknown ? 0 : uint32_t{1} << static_cast<uint8_t>(revision);
}

// The boards this firmware supports. Extend it together with Revision; remove a revision once a
// firmware can no longer run on it.
inline constexpr uint32_t kSupportedBoards = revision_bit(Revision::R1_0) | revision_bit(Revision::R2_0);

// "1.0", "2.0" or "unknown".
std::string_view to_string(Revision revision);

// The first firmware that reads the board ID. Every older one drives the pins as revision 1.0's.
inline constexpr std::string_view kFirstRevisionAwareFirmware = "0.9.0";

// Reserve for the first signed release with Rev 2.0 power admission. Verify the
// actual tag before release. Through 0.19.1 the SDA and BUSY pins are incompatible.
inline constexpr std::string_view kFirstRevision2Firmware = "0.20.0";

// The oldest release a board takes as an update, even a forced one (ota::set_version_floor):
// nothing on revision 1.0; on revision 2.0 the first release with power admission; on a board this
// firmware does not know, the first firmware that reads the board ID. Revision 1.0 firmware on a
// 2.0 board can drive the panel's BUSY output on IO6 and unpowered sensors on IO11,
// as well as the radar input on IO18.
std::string_view min_firmware(Revision revision);

}  // namespace board
