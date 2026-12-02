// Device settings: the name shown for this board, whether the status LED is on, whether the
// board scans for Bluetooth tags, and whether it takes configuration over MQTT. Pure, tested on the PC.
//
// The device ID (the host name, from the MAC address) is fixed and goes into the MQTT topics;
// the name is set in the portal and only travels as information, so renaming never breaks a
// subscription or splits a history (docs/decisions.md).
#pragma once

#include <cstdint>
#include <optional>
#include <string_view>

#include "net/settings.h"

namespace settings {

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
};

enum class DeviceProblem : uint8_t {
    NameNotUtf8,
    NameControlCharacters,
};

constexpr const char *to_string(DeviceProblem problem)
{
    switch (problem) {
    case DeviceProblem::NameNotUtf8:           return "the name is not valid UTF-8 text";
    case DeviceProblem::NameControlCharacters: return "the name may not contain control characters";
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
