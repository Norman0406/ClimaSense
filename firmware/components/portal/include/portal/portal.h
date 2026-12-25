// The captive portal: setup mode with its own open Wi-Fi network, a DNS responder that points
// every name at the device, and a web page for all settings (docs/decisions.md, "Captive
// portal"). Opens only when no network is configured or on a long press of the BOOT button;
// closes after 10 minutes, on a short press, or by restarting after the settings were saved.
#pragma once

#include <string>

#include "esp_err.h"

#include "net/settings.h"
#include "sensors/settings.h"
#include "settings/device.h"
#include "settings/kv_store.h"
#include "telemetry/mqtt_settings.h"

namespace portal {

inline constexpr uint32_t kOpenMinutes = 10;

struct Context {
    settings::KvStore *store = nullptr;  // where saved settings go; must outlive the portal
    net::NetSettings net;                // the settings in use, shown and edited on the page
    settings::DeviceSettings device;
    telemetry::MqttSettings mqtt;
    sensors::SensorSettings sensors;
    const char *firmware_version = "";
    const char *build_id = "";
    const char *board_revision = "";     // "1.0", "2.0", ... (board/revision.h), in the page's footer
    bool (*mqtt_connected)() = nullptr;  // for the status line; nullptr: shown as not connected
    bool (*display_present)() = nullptr; // whether the board has a display (display::working), asked for
                                         // each page; nullptr: none, the display's section is left out
    bool (*display_failed)() = nullptr;  // whether the display was given up after a fault; nullptr: no
    bool (*panel_remembered)() = nullptr;  // whether the unit remembers a display panel; nullptr: no
    bool light_sensor = false;           // board::parts(): show the light sensor's section
    bool microphone = false;             // board::parts(): show the microphone's section
    bool setup_only = false;             // 1.5 A with "Radar installed", or its setting unreadable
    bool radar = false;                  // a switched radar supply (revision 2.0): show its checkbox
    bool input_current = false;          // the input current reading (revision 2.0): show its limit
    const char *pressure_sensor = "BMP58x";  // board::parts(): the name in the pressure section's heading
};

// Opens setup mode, or, if it is open already, starts its 10 minutes again. Needs Wi-Fi started
// (net::start). Scans for networks first, so the list is ready when the page is opened.
esp_err_t open(const Context &context);

void close();

bool is_open();

// The name of the portal's Wi-Fi network, "ClimaSense-" and the last three bytes of the MAC
// address; for the display, which tells the user what to join.
std::string access_point_name();

}  // namespace portal
