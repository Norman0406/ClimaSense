// The portal's settings form: decoding what the browser sends and turning it into checked
// settings. Pure, tested on the PC. Uses std::string: the portal is not in the measurement path.
#pragma once

#include <optional>
#include <string>
#include <string_view>
#include <vector>

#include "net/settings.h"
#include "sensors/settings.h"
#include "settings/device.h"
#include "telemetry/mqtt_settings.h"

namespace portal {

// Field names in the form.
namespace field {
// The network selector: "n:<name>" for a network from the scan, kOtherNetwork for one typed into
// kSsid (a hidden network, or one out of range), empty for "no choice" (keeps the current one).
// The prefix keeps a network that happens to be called "other" apart from the choice.
inline constexpr std::string_view kNetwork = "network";
inline constexpr std::string_view kNetworkPrefix = "n:";
inline constexpr std::string_view kOtherNetwork = "other";
inline constexpr std::string_view kSsid = "ssid";  // the typed name; without kNetwork, used as is
inline constexpr std::string_view kPassword = "password";
inline constexpr std::string_view kOpenNetwork = "open";  // checkbox: the network has no password
inline constexpr std::string_view kName = "name";
inline constexpr std::string_view kStatusLed = "led";  // checkbox
inline constexpr std::string_view kTagScan = "tags";   // checkbox
inline constexpr std::string_view kMqttConfig = "mqtt_cfg";  // checkbox: configuration over MQTT
// Hidden marker sent with the device section: with it, a missing "led" or "tags" means "off".
inline constexpr std::string_view kDeviceSection = "device_form";
// Seconds between two refreshes of the e-paper display; only on the page of a board with a display.
inline constexpr std::string_view kDisplayRefresh = "disp_refresh";
// Radar installed and dedicated USB-A charger (settings::DeviceSettings): only on the page of a board
// with the radar's switch, with its own hidden marker, so that another board's page leaves it as it is.
inline constexpr std::string_view kRadarInstalled = "radar_installed";  // checkbox
inline constexpr std::string_view kDedicatedUsbA = "dedicated_usb_a";   // checkbox
inline constexpr std::string_view kChargerSection = "charger_form";
// The limit of the input current in mA; only on the page of a board that reads it.
inline constexpr std::string_view kInputLimit = "input_limit";
// Only on the page while the sensor supply is held off (board/sensor_latch.h): "1" releases it.
inline constexpr std::string_view kReleaseSensors = "sens_release";
// Only on the page while the unit remembers a display panel: "1" clears that.
inline constexpr std::string_view kForgetPanel = "panel_forget";
inline constexpr std::string_view kRetryLoads = "loads_retry";
inline constexpr std::string_view kCountry = "country";
inline constexpr std::string_view kSntpServer = "sntp";
inline constexpr std::string_view kTimezone = "tz";
inline constexpr std::string_view kPowerSave = "wifi_ps";  // "min", "max", "off"
inline constexpr std::string_view kMqttHost = "mqtt_host";
inline constexpr std::string_view kMqttPort = "mqtt_port";
inline constexpr std::string_view kMqttUser = "mqtt_user";
inline constexpr std::string_view kMqttPassword = "mqtt_pass";
inline constexpr std::string_view kMqttNoPassword = "mqtt_nopass";  // checkbox: no user name or password
inline constexpr std::string_view kMqttTopic = "mqtt_topic";
inline constexpr std::string_view kHaDiscovery = "ha";              // checkbox
inline constexpr std::string_view kHaPrefix = "ha_prefix";
inline constexpr std::string_view kMqttInterval = "mqtt_interval";  // seconds between state messages
inline constexpr std::string_view kStateMessage = "state_msg";      // checkbox: send the state message
// Hidden marker sent with the MQTT section. Browsers leave out unticked checkboxes; with the
// marker present, a missing "ha" or "state_msg" means "off" rather than "keep".
inline constexpr std::string_view kMqttSection = "mqtt_form";
// The sensors: the SCD41's mode ("off", "single_shot", ...) and three checkboxes, with a hidden marker
// as above.
inline constexpr std::string_view kScd41Mode = "scd41";
inline constexpr std::string_view kScd41Interval = "scd41_interval";  // seconds between single shots
inline constexpr std::string_view kSht45 = "sht45";
inline constexpr std::string_view kSgp41 = "sgp41";
inline constexpr std::string_view kBmp58x = "bmp58x";
inline constexpr std::string_view kSensorSection = "sensor_form";
// Revision 2.0's light sensor and microphone: only on the page of a board with them, each with its own
// hidden marker, so that the missing checkbox on another board's page does not switch them off.
inline constexpr std::string_view kLight = "veml";                    // checkbox
inline constexpr std::string_view kLightInterval = "veml_interval";   // seconds between readings
inline constexpr std::string_view kLightGain = "veml_gain";           // "auto", "x0.5", ...
inline constexpr std::string_view kLightIntegration = "veml_it";      // "auto", "50ms", ...
inline constexpr std::string_view kLightSection = "light_form";
inline constexpr std::string_view kMic = "mic";                       // checkbox
inline constexpr std::string_view kMicRate = "mic_rate";              // "16000" or "48000"
inline constexpr std::string_view kMicOffset = "mic_offset";          // dB, one decimal: "-3.5"
inline constexpr std::string_view kMicSection = "mic_form";
// The firmware update from a URL (a form of its own, sent by the page's script).
inline constexpr std::string_view kUpdateUrl = "url";
inline constexpr std::string_view kUpdateForce = "force";  // "1": an older version is allowed
}  // namespace field

inline constexpr std::size_t kMaxFormBytes = 2048;

// Decodes application/x-www-form-urlencoded text: '+' is a space, %XX a byte. Nothing if a
// %-escape is malformed.
std::optional<std::string> url_decode(std::string_view text);

enum class FieldStatus { Missing, Present, Malformed };

struct FormValue {
    FieldStatus status = FieldStatus::Missing;
    std::string value;
};

// The first `key=value` pair with this key in a form body.
FormValue form_value(std::string_view body, std::string_view key);

struct FieldError {
    std::string_view field;  // one of field::k...
    std::string message;
};

struct FormResult {
    net::NetSettings net;
    settings::DeviceSettings device;
    telemetry::MqttSettings mqtt;
    sensors::SensorSettings sensors;
    std::vector<FieldError> errors;
    // "Other / hidden network" was chosen, and the name typed for it (also when it was refused),
    // so a page with errors shows that choice again.
    bool other_network = false;
    std::string other_ssid;
    bool release_sensors = false;  // field::kReleaseSensors: not a setting, done once on saving
    bool forget_panel = false;     // field::kForgetPanel: likewise
    bool retry_loads = false;      // field::kRetryLoads: likewise
    bool ok() const { return errors.empty(); }
};

// Applies a submitted form to the current settings. A field missing from the form keeps its
// current value. The network name comes from the selector (field::kNetwork): a listed network,
// or "other" with the name typed into field::kSsid (an error if that is empty); without the
// selector, field::kSsid alone. The password: empty keeps the stored one, "open network" clears it; a new
// network name with an empty password field (and "open network" not ticked) is an error, so an
// old network's password is never kept for a new one by accident. The country is upper-cased.
// `net` and `device` hold the result even when there are errors, so the page can show the
// user's input again (never the password).
// MQTT: an empty password field keeps the stored password, "no password" clears it; clearing
// the user name clears the password too (MQTT only sends one with the other).
// Sensors: the SCD41's mode from its selector; the SHT45, SGP41 and BMP58x checkboxes count only with the
// section's marker, like the LED. Wi-Fi power save "off" with the Bluetooth scan on is an error
// (settings::radio_conflict). The display's refresh interval is taken like the other intervals; the
// page of a board without a display does not send it, so it keeps its value there. The same for the
// light sensor's and the microphone's fields, whose checkboxes count only with their own markers, and
// for the radar's and the charger's checkboxes (field::kChargerSection).
FormResult apply_form(std::string_view body, const net::NetSettings &current_net,
                      const settings::DeviceSettings &current_device,
                      const telemetry::MqttSettings &current_mqtt = {},
                      const sensors::SensorSettings &current_sensors = {});

// The firmware update from a URL: the address (http:// or https://, no spaces, at most
// kMaxUpdateUrlBytes) and whether an older version may be installed. `error` says what is wrong,
// for the page; empty when the request can go ahead.
inline constexpr std::size_t kMaxUpdateUrlBytes = 512;
struct UrlUpdate {
    std::string url;
    bool force = false;
    std::string error;
    bool ok() const { return error.empty(); }
};
UrlUpdate parse_url_update(std::string_view body);

}  // namespace portal
