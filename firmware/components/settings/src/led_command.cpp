#include "settings/led_command.h"

namespace settings {

std::string_view to_string(LedMode mode)
{
    switch (mode) {
    case LedMode::Status: return "status";
    case LedMode::Off:    return "off";
    case LedMode::Red:    return "red";
    case LedMode::Green:  return "green";
    case LedMode::Blue:   return "blue";
    case LedMode::White:  return "white";
    }
    return "status";
}

std::expected<LedMode, std::string> parse_led_mode(std::string_view text, bool board_known)
{
    constexpr std::string_view kSpace = " \t\r\n";
    const auto first = text.find_first_not_of(kSpace);
    text = first == std::string_view::npos ? std::string_view{} : text.substr(first, text.find_last_not_of(kSpace) - first + 1);
    if (!board_known) {
        return std::unexpected("this board's revision is not known to this firmware");
    }
    for (const LedMode m : {LedMode::Status, LedMode::Off, LedMode::Red, LedMode::Green, LedMode::Blue, LedMode::White}) {
        if (text == to_string(m)) {
            return m;
        }
    }
    return std::unexpected(R"(the mode must be "status", "off", "red", "green", "blue" or "white")");
}

std::string led_json(LedMode mode)
{
    return std::string(R"({"result":"applied","mode":")") + std::string(to_string(mode)) + "\"}";
}

}  // namespace settings
