// The portal's HTML pages. Pure, tested on the PC.
//
// Everything that comes from outside (network names from the scan, which anyone nearby can choose,
// and the user's own input) is HTML-escaped. The password is never written into a page.
#pragma once

#include <span>
#include <string>
#include <string_view>

#include "board/cc_diagnostics.h"
#include "net/networks.h"
#include "net/settings.h"
#include "portal/form.h"
#include "settings/device.h"

namespace portal {

std::string html_escape(std::string_view text);

struct PageModel {
    std::string_view device_id;
    std::string_view firmware_version;
    std::string_view build_id;
    board::CcDiagnostics cc{};
    std::string_view previous_cc_withdrawal{};
    std::string_view board_revision;  // left out of the footer if empty
    bool wifi_connected = false;
    const net::NetSettings *net = nullptr;          // values to show (the password is not)
    const settings::DeviceSettings *device = nullptr;
    const telemetry::MqttSettings *mqtt = nullptr;  // the password is not shown either
    const sensors::SensorSettings *sensors = nullptr;
    bool mqtt_connected = false;
    bool display = false;                           // the board has a display: show its section
    bool display_failed = false;                    // it was given up after a fault
    bool panel_remembered = false;                  // a panel has worked here: offer to forget it
    bool light_sensor = false;                      // the board has the light sensor: show its section
    bool microphone = false;                        // the board has the microphone: show its section
    bool setup_only = false;                       // power setup cannot run a firmware trial
    bool radar = false;                             // the board has the radar's switch: show its checkbox
    std::string_view pressure_sensor = "BMP58x";    // the pressure section's heading names it
    bool password_stored = false;                   // a password is stored for the shown network
    bool mqtt_password_stored = false;
    std::span<const net::AccessPoint> networks;
    std::span<const FieldError> errors;
    bool other_network = false;                     // after errors: "other" was chosen (FormResult)
    std::string_view other_ssid;                    // and this name typed for it
    bool input_current = false;                     // the board reads its input current: show its limit
    std::string_view sensor_latch;                  // why the sensor supply is held off (board::explain); empty: it is not
    std::string_view loads_left_out;                // what a weak USB-A charger does not run (board::left_out)
    std::string_view notice;                        // e.g. a storage failure
};

std::string render_settings_page(const PageModel &model);

// The <option>s of the network selector: the networks from the scan in their order (strongest
// first, as net::tidy_networks leaves them), each shown by its name alone, then
// "Other / hidden network...". The current network is selected; one that is not in the list is
// shown as "other" (its name goes in the text field). Also sent alone after a rescan (GET
// /networks), so the page's script can refill the selector without reloading the page.
// `other`: select "other" whatever the current network is.
std::string render_network_options(std::span<const net::AccessPoint> networks, std::string_view current_ssid,
                                   bool other = false);

// Whether `ssid` is one of the scanned networks.
bool network_listed(std::span<const net::AccessPoint> networks, std::string_view ssid);

// After saving: tells the user the device restarts and where to find it.
std::string render_saved_page(std::string_view display_name, std::string_view ssid);

}  // namespace portal
