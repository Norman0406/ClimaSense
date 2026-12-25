// The measuring command for the supply rails (decided 2026-12-08; revision 2.0 review, finding 17: no
// rail can be isolated on the board). It switches the sensor rail, the Qwiic rail (revision 1.0) and
// the radar's 5 V (revision 2.0, the LD2412's switch) on and off and
// starts a full refresh of the display, so that each one's current can be read as a difference on a
// USB meter in the cable (firmware/README.md, "Measuring the rails"). Pure, tested on the PC.
//
// The command comes on <base>/<id>/set/rails, only with configuration over MQTT on
// (DeviceSettings::mqtt_config), and the answer goes to <base>/<id>/rails. It is not a setting: nothing
// is stored, and after a restart the sensor rail is on and the Qwiic rail and the radar's 5 V off, as
// always.
//
// A command is one flat JSON object (parse_flat_object): {"sensors":false}, {"qwiic":true}, {"radar":true},
// {"display_refresh":true}, or several of them at once. A field left out leaves its rail as it is, and
// {} only asks for the rails' state. One wrong field and nothing is done.
//
// Revision 2.0 also takes {"gas_silent":true}, the test of the gas sensor's supply cut-off
// (sensors/gas_watch.h): the gas sensor counts as silent until {"gas_silent":false} or a restart.
// The supply it switches off stays off (board/sensor_latch.h); no command brings it back. And two
// tests of the input switch's cut-off (board/input_current.h): {"cut_off":true} switches the whole
// unit off, {"input_limit_ma":50} sets the limit of its input current until the next restart.
// {"radar_wire_test":true} tests the radar connector's serial lines with a wire instead of a module
// (board/radar_wire.h).
#pragma once

#include <expected>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

#include "settings/remote_config.h"

namespace settings {

struct RailCommand {
    std::optional<bool> sensors;   // the sensor rail +3V3_SENS (SENS_EN)
    std::optional<bool> qwiic;     // the Qwiic rail +3V3_QWIIC (QWIIC_EN, revision 1.0)
    std::optional<bool> radar;     // the LD2412's 5 V (RADAR_EN, revision 2.0)
    std::optional<bool> gas_silent;  // the gas sensor counts as silent (revision 2.0)
    std::optional<uint16_t> input_limit_ma;  // the input current's limit until a restart (revision 2.0)
    bool cut_off = false;          // switch the whole unit off now (revision 2.0)
    bool radar_wire_test = false;  // test J6's serial lines (revision 2.0)
    bool display_refresh = false;  // a full refresh of the panel, 180 s after the last one at the earliest
};

// What the board can do of it.
struct RailFeatures {
    bool rails = false;    // the sensor rail switchable: a board this firmware knows (revision 1.0 and 2.0)
    bool qwiic = false;    // a Qwiic rail (revision 1.0)
    bool radar = false;    // a switched radar supply (revision 2.0)
    bool display = false;  // a working display (display::working())
    // Whether the USB-C source offers enough for the radar (board::radar_power_allowed(): radar reserved, 3 A USB-C
    // or a qualified dedicated USB-A charger), and
    // what it offers, for the refusal's message (board::to_string(SourceCurrent)). "radar":true is
    // refused below it; "radar":false always passes.
    bool radar_power = true;
    bool radar_left_out = false;  // the USB-A charger is too weak for it (board/load_plan.h)
    std::string_view source = {};
    bool gas_latch = false;  // the gas sensor's supply cut-off (revision 2.0)
    bool input_current = false;  // the input current reading and cut-off (revision 2.0)
    // After a cut-off, until the plug has been out: no supply may go on (board::loads_held()).
    bool loads_held = false;
    // Why the sensor rail is held off (board::to_string(SensorLatch)), empty if it is not:
    // "sensors":true and "radar":true are refused then.
    std::string_view sensor_latch = {};
    // "Radar installed" is off: J6 counts as empty, which the wire test needs.
    bool no_radar = false;
};

// The command, or why it is refused: one error per wrong field, as in a configuration command's result.
std::expected<RailCommand, std::vector<ConfigError>> parse_rail_command(std::string_view json, RailFeatures features);

// The answer to a command that was carried out: the rails as they are switched now, and whether a
// refresh of the display was started; the Qwiic rail and the radar's 5 V only on a board that has
// them (nullopt otherwise), and what the USB-C source offers on a board that reads it ("source":
// "none", "default", "1.5A", "3.0A" or "unknown"; left out when empty). {"result":"applied","sensors":false,"qwiic":true} or
// {"result":"applied","sensors":true,"radar":false,"source":"default","display_refresh":true}. A refused command is
// answered with config_result_json("refused", {}, errors). `sensor_latch` adds
// "sensor_supply_latch":"gas_silent" while the sensor rail is held off, `radar_wire` the wire test's
// result ("radar_wire_test":"wired", board::to_string(RadarWire)).
std::string rails_json(bool sensors_on, std::optional<bool> qwiic_on, std::optional<bool> radar_on,
                       bool display_refresh, std::string_view source = {}, std::string_view sensor_latch = {},
                       std::string_view radar_wire = {});

}  // namespace settings
