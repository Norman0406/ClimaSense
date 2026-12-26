// What the e-paper panel shows, and how it is drawn. Pure, tested on the PC; pictures of every
// screen come from firmware/tools/screen_preview.cpp.
//
//   Start    the board's name and firmware, from power-up until the first values
//   Values   temperature, humidity and CO2 large, VOC index, NOx index and pressure below them,
//            the name and a notice (no Wi-Fi, no broker, sensor fault, weak charger) at the bottom
//   Setup    while the setup portal is open: the name of its Wi-Fi network
//   Update   while a firmware update is installed
//
// A Screen holds only what is drawn, already rounded as it is drawn: two Screens that compare
// equal give the same picture, which is how the display decides whether to refresh
// (display/refresh_policy.h).
#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <string_view>

#include "display/canvas.h"
#include "sensors/snapshot.h"

namespace display {

// A short text without heap. set() cuts what does not fit, between characters of UTF-8 text.
template <std::size_t N>
class FixedText {
public:
    FixedText() = default;
    explicit FixedText(std::string_view text) { set(text); }

    void set(std::string_view text)
    {
        std::size_t length = text.size() < N ? text.size() : N;
        // Not in the middle of a character: step back off continuation bytes.
        while (length < text.size() && length > 0 && (static_cast<uint8_t>(text[length]) & 0xC0) == 0x80) {
            --length;
        }
        bytes_ = {};
        for (std::size_t i = 0; i < length; ++i) {
            bytes_[i] = text[i];
        }
        length_ = static_cast<uint8_t>(length);
    }
    std::string_view view() const { return {bytes_.data(), length_}; }
    bool operator==(const FixedText &) const = default;

private:
    std::array<char, N> bytes_{};  // unused bytes stay zero, so == compares texts
    uint8_t length_ = 0;
};

// The values as shown: each in the unit and with the digits the screen has for it. Empty: no
// reading, shown as "--".
struct Values {
    std::optional<int32_t> temperature_dc;  // tenths of a degree Celsius
    std::optional<int32_t> humidity_pct;
    std::optional<int32_t> co2_ppm;
    std::optional<int32_t> voc_index;
    std::optional<int32_t> nox_index;
    std::optional<int32_t> pressure_hpa;
    bool operator==(const Values &) const = default;
};

// Rounds `value` to a multiple of `step`, but stays on `shown` (in steps) while the value is less
// than three quarters of a step away from it: a reading that hovers between two digits does not
// make the panel refresh every minute.
int32_t round_steady(int32_t value, int32_t step, std::optional<int32_t> shown);

// The values of a sensor snapshot as the screen shows them, steadied against `shown`, the values
// on the screen now. A CO2 value above 9999 ppm is shown as 9999.
Values to_values(const sensors::SensorSnapshot &snapshot, const Values &shown);

enum class ScreenKind : uint8_t { Start, Values, Setup, Update };

// The one line of trouble on the values screen, the most important last (as the status LED,
// board/status_pattern.h). NoCutOff: the input current's path failed its test (board::input_path()), not on
// the LED.
enum class Notice : uint8_t { None, NoCutOff, WeakCharger, SensorFault, NoBroker, NoWifi };

struct Screen {
    ScreenKind kind = ScreenKind::Start;
    FixedText<32> name;    // Start, Values: the device's name (or its ID)
    FixedText<40> detail;  // Start: the firmware version; Setup: the portal's Wi-Fi network; Values with
                           // Notice::WeakCharger: its text (board::weak_charger_text)
    Values values;         // Values
    Notice notice = Notice::None;  // Values
    bool operator==(const Screen &) const = default;
};

// The four screens, with the fields a kind does not draw left empty, so that equal pictures are
// equal Screens.
Screen start_screen(std::string_view name, std::string_view firmware_version);
Screen values_screen(std::string_view name, const Values &values, Notice notice, std::string_view detail = {});
Screen setup_screen(std::string_view network_name);
Screen update_screen();

// Clears the canvas and draws the screen.
void render(const Screen &screen, Canvas &canvas);

}  // namespace display
