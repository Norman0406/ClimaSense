// Device settings: the name shown for this board, whether the status LED is on, whether the
// board scans for Bluetooth tags, whether it takes configuration over MQTT, how often the
// e-paper display may refresh, and whether a dedicated USB-A charger is installed. Pure, tested on
// the PC.
//
// The device ID (the host name, from the MAC address) is fixed and goes into the MQTT topics;
// the name is set in the portal and only travels as information, so renaming never breaks a
// subscription or splits a history (docs/decisions.md).
#pragma once

#include <cstdint>
#include <optional>
#include <string_view>

#include "board/input_current.h"
#include "net/settings.h"

namespace settings {

// The display's refresh interval in seconds (DeviceSettings::display_refresh_s).
inline constexpr uint16_t kMinDisplayRefreshS = 10;
inline constexpr uint16_t kMaxDisplayRefreshS = 3600;
inline constexpr uint16_t kDefaultDisplayRefreshS = 180;  // the panel maker's minimum (60 up to 0.19.1)

struct DeviceSettings {
    net::Text<32> name;  // UTF-8, up to 32 bytes; empty: the ID is shown instead
    // The status LED (board/status_pattern.h). Off, e.g. in a bedroom: dark except while the
    // setup portal is open and when a short press on the button asks for the status.
    bool status_led = true;
    // The Bluetooth scan for Find Hub tags (ble/scanner.h), whose identifiers go out over MQTT
    // for presence detection. On by default (decided 2026-11-30); it only runs with a broker set.
    // A board that has saved its settings keeps what it saved.
    bool tag_scan = true;
    // Whether the board takes configuration over MQTT (<base>/<id>/set/config, settings/remote_config.h;
    // decided 2026-12-02). On by default; the broker has no login, so anyone on the network can send
    // it. Switched on only in the portal; MQTT can switch it off, not on.
    bool mqtt_config = true;
    // The e-paper display (revision 2.0, display/refresh_policy.h): new values change the panel at
    // most once in this many seconds; a change of screen (setup, update) is shown at once. Short
    // wears the panel faster (it is rated for 1 000 000 refreshes), long shows older values. A board that
    // has saved its settings keeps what it saved. Stored on every board, used and offered in the
    // portal and over MQTT only on one with a display.
    uint16_t display_refresh_s = kDefaultDisplayRefreshS;
    // Opt in only for an installed 5 V / 2 A USB-A charger. Never migrate
    // the old radar-only permission to a whole-device power grant.
    bool dedicated_usb_a = false;
    // Revision 2.0: above this mean input current over ten seconds, in mA as read, the unit switches
    // itself off (board/input_current.h). Stored on every board, used and offered only there.
    uint16_t input_limit_ma = board::kDefaultInputLimitMa;
    // Revision 2.0: a radar module is fitted on J6. Off by default (decided 2026-12-25): the connector
    // gets no 5 V, and 1.5 A USB-C is enough for normal use. To be set before a module is fitted.
    bool radar_installed = false;
};

enum class DeviceProblem : uint8_t {
    NameNotUtf8,
    NameControlCharacters,
    DisplayRefresh,
    InputLimit,
};

constexpr const char *to_string(DeviceProblem problem)
{
    switch (problem) {
    case DeviceProblem::NameNotUtf8:           return "the name is not valid UTF-8 text";
    case DeviceProblem::NameControlCharacters: return "the name may not contain control characters";
    case DeviceProblem::DisplayRefresh:        return "must be a number of seconds between 10 and 3600";
    case DeviceProblem::InputLimit:            return "must be a number of mA between 500 and 1100";
    }
    return "?";
}

std::optional<DeviceProblem> validate(const DeviceSettings &settings);

// Wi-Fi without power save and the Bluetooth scan cannot run together: ESP-IDF needs the Wi-Fi
// modem to sleep while Bluetooth shares the radio. Checked by the portal and the MQTT command.
inline bool radio_conflict(const DeviceSettings &device, const net::NetSettings &net)
{
    return device.tag_scan && net.power_save == net::PowerSave::Off;
}
inline constexpr const char *kRadioConflict =
    "Wi-Fi power save \"off\" needs the Bluetooth tag scan switched off (both share the radio)";

// The name if set, else the ID.
inline std::string_view display_name(const DeviceSettings &settings, std::string_view device_id)
{
    return settings.name.empty() ? device_id : settings.name.view();
}

}  // namespace settings
