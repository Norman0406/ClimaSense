#include "settings/rail_command.h"

#include <utility>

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
        if (m.key == "sensors" || m.key == "qwiic") {
            if (!features.rails) {
                errors.push_back({m.key, "this board's revision is not known to this firmware"});
            } else if (const auto on = boolean(m)) {
                (m.key == "sensors" ? command.sensors : command.qwiic) = *on;
            }
        } else if (m.key == "display_refresh") {
            if (!features.display) {
                errors.push_back({m.key, "this board has no display"});
            } else if (const auto on = boolean(m)) {
                command.display_refresh = *on;
            }
        } else {
            errors.push_back({m.key, "is not a rail command (sensors, qwiic, display_refresh)"});
        }
    }
    if (!errors.empty()) {
        return std::unexpected(std::move(errors));
    }
    return command;
}

std::string rails_json(bool sensors_on, bool qwiic_on, bool display_refresh)
{
    std::string out = "{\"result\":\"applied\",\"sensors\":";
    out += sensors_on ? "true" : "false";
    out += ",\"qwiic\":";
    out += qwiic_on ? "true" : "false";
    if (display_refresh) {
        out += ",\"display_refresh\":true";
    }
    out += "}";
    return out;
}

}  // namespace settings
