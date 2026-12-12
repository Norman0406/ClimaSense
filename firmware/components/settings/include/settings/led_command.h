// The LED mode (added 2026-12-12; revision 2.0 review, finding 18: green and blue may be dim). In mode
// "status" the status LED shows its pattern, as always; "red", "green", "blue" or "white" hold that
// colour at full current, with no PWM dimming and no colour balance, so that a multimeter across its
// resistor reads the LED's current (firmware/README.md, "Measuring the LED"); "off" keeps it dark. Pure,
// tested on the PC.
//
// The command is the mode's name as plain text on <base>/<id>/set/led, only with configuration over
// MQTT on (DeviceSettings::mqtt_config), and the answer goes to <base>/<id>/led. A mode holds until the
// next command; it is not a setting: nothing is stored, and after a restart the mode is "status".
#pragma once

#include <cstdint>
#include <expected>
#include <string>
#include <string_view>

namespace settings {

enum class LedMode : uint8_t { Status, Off, Red, Green, Blue, White };

// "status", "off", "red", "green", "blue" or "white".
std::string_view to_string(LedMode mode);

// The mode, or why the command is refused. Spaces and line ends round the name are ignored.
// `board_known`: a board whose pin map this firmware has.
std::expected<LedMode, std::string> parse_led_mode(std::string_view text, bool board_known);

// The answer to a command that was carried out: {"result":"applied","mode":"green"}. A refused command is
// answered with config_result_json("refused", {}, {}, why).
std::string led_json(LedMode mode);

}  // namespace settings
