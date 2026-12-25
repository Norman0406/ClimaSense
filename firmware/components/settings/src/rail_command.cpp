#include "settings/rail_command.h"

#include <utility>

#include "board/input_current.h"

namespace settings {

std::expected<RailCommand, std::vector<ConfigError>> parse_rail_command(std::string_view json, RailFeatures features)
{
    std::vector<ConfigError> errors;
    const auto members = parse_flat_object(json);
    if (!members) {
        errors.push_back({{}, members.error()});
        return std::unexpected(std::move(errors));
    }
    RailCommand command;
    const auto boolean = [&errors](const JsonMember &m) -> std::optional<bool> {
        if (m.value.type != JsonValue::Type::Bool) {
            errors.push_back({m.key, "must be true or false"});
            return std::nullopt;
        }
        return m.value.boolean;
    };
    for (const JsonMember &m : *members) {
        if (m.key == "sensors" || m.key == "qwiic" || m.key == "radar") {
            if (!features.rails) {
                errors.push_back({m.key, "this board's revision is not known to this firmware"});
            } else if (m.key == "qwiic" && !features.qwiic) {
                errors.push_back({m.key, "this board has no Qwiic rail"});
            } else if (m.key == "radar" && !features.radar) {
                errors.push_back({m.key, "this board has no radar supply"});
            } else if (features.loads_held && m.value.type == JsonValue::Type::Bool && m.value.boolean) {
                errors.push_back({m.key, "the unit switched itself off before; unplug it for ten seconds or press BOOT"});
            } else if (m.key == "radar" && features.radar_left_out && m.value.type == JsonValue::Type::Bool && m.value.boolean) {
                errors.push_back({m.key, "left out: the USB-A charger is too weak for the radar"});
            } else if (const auto on = boolean(m); on && m.key == "radar" && *on && !features.radar_power) {
                errors.push_back({m.key, "the USB-C source offers " + std::string(features.source) +
                                             "; radar requires radar_installed on and 3 A USB-C or a dedicated USB-A charger"});
            } else if (on && m.key != "qwiic" && *on && !features.sensor_latch.empty()) {
                errors.push_back({m.key, "the supply is held off (" + std::string(features.sensor_latch) +
                                             "); check the board, then release it in the setup portal"});
            } else if (on) {
                (m.key == "sensors" ? command.sensors : m.key == "qwiic" ? command.qwiic : command.radar) = *on;
            }
        } else if (m.key == "gas_silent") {
            if (!features.gas_latch) {
                errors.push_back({m.key, "this board has no supply cut-off for the gas sensor"});
            } else {
                command.gas_silent = boolean(m);
            }
        } else if (m.key == "cut_off" || m.key == "input_limit_ma") {
            if (!features.input_current) {
                errors.push_back({m.key, "this board does not read its input current"});
            } else if (m.key == "cut_off") {
                command.cut_off = boolean(m).value_or(false);
            } else if (m.value.type != JsonValue::Type::Integer || m.value.integer < board::kMinTestInputLimitMa ||
                       m.value.integer > board::kMaxInputLimitMa) {
                errors.push_back({m.key, "must be a whole number of mA between 10 and 1100"});
            } else {
                command.input_limit_ma = static_cast<uint16_t>(m.value.integer);
            }
        } else if (m.key == "radar_wire_test") {
            if (!features.radar) {
                errors.push_back({m.key, "this board has no radar connector"});
            } else if (const auto on = boolean(m); on && *on && !features.no_radar) {
                errors.push_back({m.key, "drives the radar connector, which must be empty: untick Radar installed in the portal and save"});
            } else if (on) {
                command.radar_wire_test = *on;
            }
        } else if (m.key == "display_refresh") {
            if (!features.display) {
                errors.push_back({m.key, "this board has no display"});
            } else if (const auto on = boolean(m)) {
                command.display_refresh = *on;
            }
        } else {
            errors.push_back({m.key, "is not a rail command (sensors, qwiic, radar, radar_wire_test, gas_silent, cut_off, "
                                     "input_limit_ma, display_refresh)"});
        }
    }
    if (!errors.empty()) {
        return std::unexpected(std::move(errors));
    }
    return command;
}

std::string rails_json(bool sensors_on, std::optional<bool> qwiic_on, std::optional<bool> radar_on,
                       bool display_refresh, std::string_view source, std::string_view sensor_latch,
                       std::string_view radar_wire)
{
    std::string out = "{\"result\":\"applied\",\"sensors\":";
    out += sensors_on ? "true" : "false";
    if (qwiic_on) {
        out += ",\"qwiic\":";
        out += *qwiic_on ? "true" : "false";
    }
    if (radar_on) {
        out += ",\"radar\":";
        out += *radar_on ? "true" : "false";
    }
    if (!source.empty()) {
        out += ",\"source\":\"";
        out += source;
        out += "\"";
    }
    if (!sensor_latch.empty()) {
        out += ",\"sensor_supply_latch\":\"";
        out += sensor_latch;
        out += "\"";
    }
    if (!radar_wire.empty()) {
        out += ",\"radar_wire_test\":\"";
        out += radar_wire;
        out += "\"";
    }
    if (display_refresh) {
        out += ",\"display_refresh\":true";
    }
    out += "}";
    return out;
}

}  // namespace settings
