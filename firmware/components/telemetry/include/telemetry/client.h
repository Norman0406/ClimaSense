// The MQTT client (espressif/mqtt): connection, online/offline status, Home Assistant discovery,
// and the state messages the app task hands over once per interval.
#pragma once

#include <cstdint>
#include <optional>
#include <string>

#include "esp_err.h"

#include "diagnostics/log_line.h"
#include "telemetry/mqtt_settings.h"

namespace telemetry {

// The state message's interval is a setting (MqttSettings::publish_interval_s, 15 s by default).
// The Bluetooth tag report: its own pace, a 60 s window of sightings.
inline constexpr uint32_t kTagReportIntervalS = 60;

// The build defaults (Kconfig "ClimaSense MQTT"); settings saved in the portal take precedence.
MqttSettings default_settings();

struct Identity {
    std::string device_id;         // the client ID and part of every topic
    std::string name;              // display name, for the messages and Home Assistant
    std::string firmware_version;
    std::string board_revision;    // "1.0", "2.0", ...: Home Assistant's hw_version
    bool light_sensor = false;     // board::parts(): announce the light sensor's values
    bool microphone = false;       // board::parts(): announce the sound levels
    bool radar_connector = false;  // announce the radar's presence, or remove it again
    bool radar_expected = false;   // "Radar installed" is set
    bool supply_faults = false;    // announce the display's and the sensor supply's fault
};

// Starts the client and returns; it connects, and reconnects, in the background once the network
// is up. On every connection it publishes "online" (retained) on the status topic, which the
// broker replaces with "offline" (the last will) if the device disappears; with Home Assistant
// discovery on, it also publishes the discovery messages, and again whenever Home Assistant
// announces a restart. Does nothing when no broker is configured. Call once.
// `subscribe_config`: take configuration commands, the measuring command for the rails and the LED
// test (settings::DeviceSettings::mqtt_config).
esp_err_t start(const MqttSettings &settings, const Identity &identity, bool subscribe_config = false);

bool connected();

// How often an established connection to the broker was lost since start. Attempts that never
// connected are not counted. For the state message.
uint32_t connection_losses();

// Queues a state message (telemetry::state_json; QoS 1, not retained) and returns at once. False if
// not connected: the message is dropped, the next one follows an interval later.
bool publish_state(const std::string &json);

// Queues a diagnostic message (telemetry::diag_json) on <base>/<id>/diag, like publish_state. The app
// task sends it after the state message, every interval, also with the state message switched off.
bool publish_diag(const std::string &json);

// True once the broker has acknowledged the last diagnostic message queued (for the status LED): the
// interval's last message, sent whether the state message is on or not.
bool state_delivered();

// Queues a message with the Bluetooth tags heard (telemetry::ble_json; QoS 0, not retained);
// false if not connected. A lost message costs little: the next one follows within a minute.
bool publish_ble(const std::string &json);

// Queues a presence message (telemetry::presence_json; QoS 1, not retained); false if not connected.
bool publish_presence(const std::string &json);

// The boot report (telemetry::boot_json). Call before start(): it is published (QoS 1, retained)
// on the first connection, and again on later ones until the broker has acknowledged it.
void set_boot_report(std::string json);
bool boot_report_delivered();

// After a new firmware has passed its trial: the boot report without "on_trial", published again
// (retained), so the broker no longer shows the firmware as on trial.
void confirm_boot_report();

// Queues a log message (QoS 0, not retained); false if not connected.
bool publish_log(const std::string &json);

// A log level received on <base>/<id>/set/log_level since the last call, if any.
std::optional<diagnostics::LogLevel> take_log_level_request();

// An update command received on <base>/<id>/set/ota: its payload (parsed by
// ota::parse_update_command), and whether the broker delivered it as a retained message, which it
// does at every (re)connect. An empty message (removing a retained one) is no command.
struct UpdateRequest {
    std::string payload;
    bool retained = false;
};

// The update command received since the last call, if any.
std::optional<UpdateRequest> take_update_request();

// Queues an update status message on <base>/<id>/ota (QoS 1, not retained).
bool publish_update_status(const std::string &json);

// --- Configuration over MQTT (settings/remote_config.h) ---------------------------------------------

// A configuration command received on <base>/<id>/set/config: its payload, and whether the broker
// delivered it as a retained message. Only subscribed when `subscribe_config` was set at start().
struct ConfigRequest {
    std::string payload;
    bool retained = false;
};
std::optional<ConfigRequest> take_config_request();

// The configuration report (settings::config_json). Call before start(): it is published (QoS 1,
// retained) on <base>/<id>/config at every connection.
void set_config_report(std::string json);

// Queues a command's result on <base>/<id>/config/result (QoS 1, not retained); false if not connected.
bool publish_config_result(const std::string &json);

// True once the broker has acknowledged the last result queued (so a restart can wait for it).
bool config_result_delivered();

// --- The measuring command for the rails (settings/rail_command.h) ---------------------------------

// A command received on <base>/<id>/set/rails: its payload, and whether the broker delivered it as a
// retained message. Only subscribed when `subscribe_config` was set at start().
struct RailsRequest {
    std::string payload;
    bool retained = false;
};
std::optional<RailsRequest> take_rails_request();

// Queues the answer on <base>/<id>/rails (QoS 1, not retained); false if not connected.
bool publish_rails(const std::string &json);

// --- The LED mode (settings/led_command.h) ----------------------------------------------------------

// A command received on <base>/<id>/set/led: its payload, and whether the broker delivered it as a
// retained message. Only subscribed when `subscribe_config` was set at start().
struct LedRequest {
    std::string payload;
    bool retained = false;
};
std::optional<LedRequest> take_led_request();

// Queues the answer on <base>/<id>/led (QoS 1, not retained); false if not connected.
bool publish_led(const std::string &json);

}  // namespace telemetry
