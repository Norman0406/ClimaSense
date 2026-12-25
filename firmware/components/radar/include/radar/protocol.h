// The serial messages of the two radar modules that fit connector J6, both at 115200 baud, 8N1, all
// numbers little endian. Pure, tested on the PC.
//
// LD2412 (Hi-Link, "HLK-LD2412 Serial Communication Protocol V1.05"): reports F4 F3 F2 F1, length,
// type (02 basic, 01 engineering), AA, state, moving distance and energy, still distance and energy,
// (engineering data,) 55 00, F8 F7 F6 F5. Commands and their answers are framed FD FC FB FA, length,
// command word, value, 04 03 02 01; an answer has the command word with 0x0100 set and a status
// (0: done).
//
// LD2410S (Hi-Link, "HLK-LD2410S serial communication protocol V1.00"): by default the short report
// 6E, state, distance, 62; the standard report has the LD2412's frame with a length of 70 and no AA.
// The module's manual V1.2 shows an older standard report of 37 bytes without a type; both are read.
#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <span>

namespace radar {

enum class Module : uint8_t { None, Ld2410s, Ld2412 };

// "none", "ld2410s", "ld2412".
const char *to_string(Module module);

struct Report {
    Module module = Module::None;
    // Whether somebody is there; nullopt while the LD2412 measures its background.
    std::optional<bool> presence;
    // LD2412 only: the LD2410S does not tell moving from still.
    std::optional<bool> moving;
    std::optional<bool> still;
    std::optional<uint8_t> moving_energy;  // 0 to 100
    std::optional<uint8_t> still_energy;
    std::optional<uint16_t> distance_cm;  // of who is there; nullopt without
};

struct Ack {
    uint16_t command = 0;  // the word that was sent
    uint16_t status = 0;   // 0: done
};

struct Frame {
    std::optional<Report> report;  // neither: a well-formed frame of no interest
    std::optional<Ack> ack;
};

// Finds the frames in the byte stream. A frame counts only with its tail in the right place; anything
// else is skipped byte by byte, so that a lost byte costs one report.
class Parser {
public:
    std::optional<Frame> feed(uint8_t byte);

private:
    std::array<uint8_t, 128> buffer_{};
    std::size_t size_ = 0;
};

namespace command {
inline constexpr uint16_t kEnableConfig = 0x00FF;  // value 0x0001; no reports until kEndConfig
inline constexpr uint16_t kEndConfig = 0x00FE;
inline constexpr uint16_t kRestart = 0x00A3;
inline constexpr uint16_t kBluetooth = 0x00A4;  // value 0 off, 1 on; stored, from the module's next start
}  // namespace command

struct CommandFrame {
    std::array<uint8_t, 14> bytes{};
    std::size_t size = 0;

    std::span<const uint8_t> data() const { return {bytes.data(), size}; }
};

// A command for the LD2412, with its 16-bit value if it has one.
CommandFrame command_frame(uint16_t word, std::optional<uint16_t> value = std::nullopt);

}  // namespace radar
