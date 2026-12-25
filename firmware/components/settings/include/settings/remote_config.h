// Configuration over MQTT (decided 2026-12-02): the command on <base>/<id>/set/config, the board's
// configuration report on <base>/<id>/config and the command's result on <base>/<id>/config/result.
// Pure, tested on the PC. Uses std::string: like the portal, not in the measurement path.
//
// A command is one flat JSON object with the fields to change, e.g. {"scd41":"periodic","sgp41":false};
// fields left out keep their value. It is applied as a whole or not at all: one wrong field and
// nothing changes. Everything in the portal can be set this way except the Wi-Fi network and the
// broker (network name, password, country, broker address, port, login, base topic): a wrong value
// there cuts the board off, so those stay in the portal. They are in the report, though, and a
// command may carry them unchanged, so the report can be edited and sent back as it is. The same goes
// for dedicated_usb_a, which lets a board draw its full current from a charger that does not offer it.
//
// The display's refresh interval (display_refresh_s) is in the report and taken in a command only
// on a board with a display; the light sensor's settings (veml6031...) only on a board with the light
// sensor, the microphone's (ics43434...) only on a board with the microphone (BoardFeatures, from
// board::parts(): the parts the board was built with, not whether they answer, so that a broken part
// can still be switched off), radar_installed and dedicated_usb_a only on a board with the radar's
// switch, input_limit_ma only on one that reads its input current. Elsewhere a command that carries
// them is refused.
//
// {"forget_panel":true} is not a setting and not in the report: it clears the note that a display panel
// has worked on this unit (settings::save_panel_remembered; "panel_remembered" on <base>/<id>/diag).
// {"retry_loads":true} likewise: after the restart everything is tried again on a USB-A charger that was
// found too weak (board/load_plan.h; "loads_left_out" on diag). Without anything left out it does nothing.
#pragma once

#include <cstdint>
#include <expected>
#include <span>
#include <string>
#include <string_view>
#include <vector>

#include "net/settings.h"
#include "sensors/settings.h"
#include "settings/device.h"
#include "telemetry/mqtt_settings.h"

namespace settings {

// Every settings record the board runs with.
struct AllSettings {
    net::NetSettings net;
    DeviceSettings device;
    telemetry::MqttSettings mqtt;
    sensors::SensorSettings sensors;
};

// --- A flat JSON object ---------------------------------------------------------------------------

struct JsonValue {
    enum class Type : uint8_t { String, Integer, Decimal, Bool, Null };
    Type type = Type::Null;
    std::string text;     // String; Decimal: the number as written, e.g. "-3.5"
    int64_t integer = 0;  // Integer
    bool boolean = false; // Bool
};

struct JsonMember {
    std::string key;
    JsonValue value;
};

inline constexpr std::size_t kMaxConfigBytes = 2048;

// One JSON object whose values are strings, numbers, true, false or null: no nested objects, arrays
// or exponents. A number with a fraction is a Decimal, kept as written (only the microphone's
// calibration offset takes one). Strings may use every JSON escape (\uXXXX becomes UTF-8). A key that
// occurs twice is an error. The error says what is wrong, for the result message.
std::expected<std::vector<JsonMember>, std::string> parse_flat_object(std::string_view text);

// --- The command --------------------------------------------------------------------------------

struct ConfigError {
    std::string field;    // the JSON key; empty for the message as a whole
    std::string message;
};

// What a command does to the settings.
struct ConfigChange {
    AllSettings value;                 // the settings with the command applied (when ok())
    std::vector<std::string> changed;  // the keys whose value differs from before, in the report's order
    std::vector<ConfigError> errors;
    bool net_changed = false;          // which records must be saved
    bool device_changed = false;
    bool mqtt_changed = false;
    bool sensors_changed = false;
    bool forget_panel = false;         // clear the note about the display panel
    bool retry_loads = false;          // board::retry_loads()

    bool ok() const { return errors.empty(); }
};

// What the board carries beyond what every board has: the settings of these parts are offered only
// where they are.
struct BoardFeatures {
    bool display = false;       // takes display_refresh_s (a display driver started)
    bool light_sensor = false;  // takes veml6031, veml6031_interval_s, veml6031_gain, veml6031_integration
    bool microphone = false;    // takes ics43434, ics43434_rate_hz, ics43434_offset_db
    bool input_current = false; // takes input_limit_ma (revision 2.0's input current reading)
    bool panel = false;         // has display lines: takes forget_panel, also after the display was given up
    bool panel_remembered = false;  // there is something to forget
    bool radar = false;         // Rev 2.0 has both the radar switch and the USB power monitor
    bool loads_left_out = false;  // a weak USB-A charger: there is something to try again
};

// Applies a command to the current settings. `device_id` is checked against an "id" in the command
// (a report sent back to the wrong board is refused). `features`: which part-specific settings the
// board takes.
ConfigChange apply_config(std::string_view json, const AllSettings &current, std::string_view device_id,
                          BoardFeatures features = {});

// The configuration report (retained): every field a command can set, and the ones only the portal
// can, without the passwords (only whether one is set).
// {"id":...,"name":...,"status_led":true,"tag_scan":true,"mqtt_config":true,
//  "display_refresh_s":180 (only with a display),"radar_installed":false,"dedicated_usb_a":false (only with the
//  radar's switch),"input_limit_ma":1100 (only with the input current reading),"interval_s":15,"state_message":true,
//  "ha_discovery":false,"ha_prefix":"homeassistant","sntp_server":...,"timezone":...,
//  "wifi_power_save":"min","sht45":true,"scd41":"low_power","scd41_interval_s":15,"sgp41":true,"bmp58x":true,
//  "veml6031":true,"veml6031_interval_s":5,"veml6031_gain":"auto","veml6031_integration":"auto" (only with
//  the light sensor),"ics43434":true,"ics43434_rate_hz":16000,"ics43434_offset_db":0.0 (only with the
//  microphone),
//  "wifi_ssid":...,"wifi_password_set":true,"wifi_country":"CH","mqtt_host":...,"mqtt_port":1883,
//  "mqtt_user":"","mqtt_password_set":false,"base_topic":"climasense"}
std::string config_json(const AllSettings &settings, std::string_view device_id, BoardFeatures features = {});

// The result of a command (not retained). `result`: "applied" (the board restarts with the new
// settings), "unchanged", "refused" (nothing changed; `errors` or `detail` say why) or "failed"
// (storing them failed). {"result":"applied","changed":["scd41"],"restart":true},
// {"result":"refused","errors":[{"field":"scd41","message":"..."}]}, {"result":"refused","detail":"..."}.
std::string config_result_json(std::string_view result, std::span<const std::string> changed,
                               std::span<const ConfigError> errors, std::string_view detail = {});

}  // namespace settings
