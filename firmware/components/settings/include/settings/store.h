// Loading and saving the settings records. Pure logic on top of KvStore, tested on the PC.
//
// Each field is its own entry, so new fields can be added without migrating anything. A field
// that is stored takes precedence over the build default, even when stored empty (a network
// deliberately cleared in the portal stays cleared). Saving validates first and writes nothing
// if a value is invalid. A stored set that has become invalid is not used: load falls back to
// the defaults and says so.
#pragma once

#include <cstdint>
#include <expected>
#include <optional>
#include <string_view>

#include "net/settings.h"
#include "settings/device.h"
#include "sensors/settings.h"
#include "settings/kv_store.h"
#include "telemetry/mqtt_settings.h"

namespace settings {

// NVS keys: at most 15 characters.
namespace key {
inline constexpr const char *kWifiSsid = "wifi_ssid";
inline constexpr const char *kWifiPassword = "wifi_pass";
inline constexpr const char *kWifiCountry = "wifi_country";
inline constexpr const char *kSntpServer = "sntp_server";
inline constexpr const char *kTimezone = "timezone";
inline constexpr const char *kWifiPowerSave = "wifi_ps";
inline constexpr const char *kDeviceName = "device_name";
inline constexpr const char *kStatusLed = "status_led";
inline constexpr const char *kTagScan = "tag_scan";
inline constexpr const char *kMqttConfig = "mqtt_config";
inline constexpr const char *kDisplayRefresh = "disp_refresh";
inline constexpr const char *kRadarInstalled = "radar_fitted";
inline constexpr const char *kPanelRemembered = "panel_known";  // written by the unit itself
inline constexpr const char *kInputLimit = "input_limit";
inline constexpr const char *kDedicatedUsbA = "dedicated_usb_a";
inline constexpr const char *kMqttHost = "mqtt_host";
inline constexpr const char *kMqttPort = "mqtt_port";
inline constexpr const char *kMqttUser = "mqtt_user";
inline constexpr const char *kMqttPassword = "mqtt_pass";
inline constexpr const char *kMqttBaseTopic = "mqtt_topic";
inline constexpr const char *kHaDiscovery = "ha_discovery";
inline constexpr const char *kHaPrefix = "ha_prefix";
inline constexpr const char *kMqttInterval = "mqtt_interval";
inline constexpr const char *kStateMessage = "state_msg";
inline constexpr const char *kScd41Mode = "scd41_mode";
inline constexpr const char *kScd41Interval = "scd41_interval";
inline constexpr const char *kSht45 = "sht45_on";
inline constexpr const char *kSgp41 = "sgp41_on";
inline constexpr const char *kBmp58x = "bmp58x_on";
inline constexpr const char *kBmp580Legacy = "bmp580_on";  // its key until 2026-12-08: read if kBmp58x is not stored
// Revision 2.0's light sensor and microphone (stored on every board, used where they are).
inline constexpr const char *kVeml6031 = "veml_on";
inline constexpr const char *kVeml6031Interval = "veml_interval";
inline constexpr const char *kVeml6031Gain = "veml_gain";
inline constexpr const char *kVeml6031Integration = "veml_it";
inline constexpr const char *kIcs43434 = "mic_on";
inline constexpr const char *kIcs43434Rate = "mic_rate";
inline constexpr const char *kIcs43434Offset = "mic_offset";
}  // namespace key

template <typename Settings>
struct Loaded {
    Settings value;
    uint8_t stored_fields = 0;   // how many fields came from the store rather than the defaults
    bool rejected = false;       // the stored values were invalid; `value` holds the defaults
    bool store_failed = false;   // reading failed; `value` holds what could be read, or defaults
};

Loaded<net::NetSettings> load_net(KvStore &store, const net::NetSettings &defaults);
// The switches as "1"/"0", the display's refresh interval in seconds as text. A board that saved its
// settings before a field existed gets that field's default.
Loaded<DeviceSettings> load_device(KvStore &store, const DeviceSettings &defaults);
// The port, the interval and the switch are stored as text ("1883", "15", "1"/"0") and parsed
// strictly. A board that saved its settings before the interval existed gets the default.
Loaded<telemetry::MqttSettings> load_mqtt(KvStore &store, const telemetry::MqttSettings &defaults);
// The SCD41's mode as its name ("single_shot", sensors/settings.h), its interval in seconds as text,
// the switches as "1"/"0"; the light sensor's gain and integration time by their names ("auto",
// "x0.5", "50ms"), its interval and the microphone's rate as text, the calibration offset as text in
// dB with one decimal ("-3.5"). A board that saved none, or saved before a field existed, gets the
// defaults (for those fields).
Loaded<sensors::SensorSettings> load_sensors(KvStore &store, const sensors::SensorSettings &defaults);

enum class SaveError : uint8_t { Invalid, StoreFailed };

// Validates, then writes every field and commits. On Invalid nothing is written.
std::optional<SaveError> save_net(KvStore &store, const net::NetSettings &settings);
std::optional<SaveError> save_device(KvStore &store, const DeviceSettings &settings);
std::optional<SaveError> save_mqtt(KvStore &store, const telemetry::MqttSettings &settings);
std::optional<SaveError> save_sensors(KvStore &store, const sensors::SensorSettings &settings);

// Whether a display panel has ever worked on this unit. Not a setting: the unit stores it by itself
// after the first refresh that succeeded, and the portal or MQTT ("forget_panel") only clears it, for a
// panel removed on purpose. Never stored: false. An error if the store cannot be read.
std::expected<bool, KvError> load_panel_remembered(KvStore &store);
std::optional<SaveError> save_panel_remembered(KvStore &store, bool remembered);

// "1".."65535" -> the port; anything else (signs, spaces, leading zeros, 0) -> nothing.
std::optional<uint16_t> parse_port(std::string_view text);

// The same strict rules for the state message's interval in seconds; the range is checked by
// telemetry::validate. "1".."65535" -> the number; anything else -> nothing.
inline std::optional<uint16_t> parse_seconds(std::string_view text) { return parse_port(text); }

}  // namespace settings
