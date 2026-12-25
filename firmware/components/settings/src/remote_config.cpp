#include "settings/remote_config.h"

#include <optional>

#include "telemetry/payload.h"

namespace settings {

namespace {

// --- Parsing ---------------------------------------------------------------------------------------

class Parser {
public:
    explicit Parser(std::string_view text) : text_(text) {}

    std::expected<std::vector<JsonMember>, std::string> object()
    {
        std::vector<JsonMember> members;
        skip_space();
        if (!take('{')) {
            return fail("expected a JSON object, {...}");
        }
        skip_space();
        if (!take('}')) {
            for (;;) {
                skip_space();
                if (peek() != '"') {
                    return fail("expected a field name in quotes");
                }
                auto key = string();
                if (!key) {
                    return std::unexpected(key.error());
                }
                for (const JsonMember &m : members) {
                    if (m.key == *key) {
                        return fail("the field \"" + *key + "\" occurs twice");
                    }
                }
                skip_space();
                if (!take(':')) {
                    return fail("expected ':' after a field name");
                }
                skip_space();
                auto value = this->value();
                if (!value) {
                    return std::unexpected(value.error());
                }
                members.push_back({std::move(*key), std::move(*value)});
                skip_space();
                if (take(',')) {
                    continue;
                }
                if (take('}')) {
                    break;
                }
                return fail("expected ',' or '}'");
            }
        }
        skip_space();
        if (pos_ != text_.size()) {
            return fail("unexpected text after the object");
        }
        return members;
    }

private:
    std::unexpected<std::string> fail(std::string message) const
    {
        return std::unexpected("not valid: " + message + " (at byte " + std::to_string(pos_) + ")");
    }

    char peek() const { return pos_ < text_.size() ? text_[pos_] : '\0'; }

    bool take(char c)
    {
        if (peek() == c && pos_ < text_.size()) {
            ++pos_;
            return true;
        }
        return false;
    }

    bool take_word(std::string_view word)
    {
        if (text_.substr(pos_, word.size()) == word) {
            pos_ += word.size();
            return true;
        }
        return false;
    }

    void skip_space()
    {
        while (pos_ < text_.size() &&
               (text_[pos_] == ' ' || text_[pos_] == '\t' || text_[pos_] == '\n' || text_[pos_] == '\r')) {
            ++pos_;
        }
    }

    std::optional<uint32_t> hex4()
    {
        if (pos_ + 4 > text_.size()) {
            return std::nullopt;
        }
        uint32_t value = 0;
        for (int i = 0; i < 4; ++i) {
            const char c = text_[pos_++];
            value <<= 4;
            if (c >= '0' && c <= '9') {
                value |= static_cast<uint32_t>(c - '0');
            } else if (c >= 'a' && c <= 'f') {
                value |= static_cast<uint32_t>(c - 'a' + 10);
            } else if (c >= 'A' && c <= 'F') {
                value |= static_cast<uint32_t>(c - 'A' + 10);
            } else {
                return std::nullopt;
            }
        }
        return value;
    }

    static void append_utf8(std::string &out, uint32_t cp)
    {
        if (cp < 0x80) {
            out.push_back(static_cast<char>(cp));
        } else if (cp < 0x800) {
            out.push_back(static_cast<char>(0xC0 | (cp >> 6)));
            out.push_back(static_cast<char>(0x80 | (cp & 0x3F)));
        } else if (cp < 0x10000) {
            out.push_back(static_cast<char>(0xE0 | (cp >> 12)));
            out.push_back(static_cast<char>(0x80 | ((cp >> 6) & 0x3F)));
            out.push_back(static_cast<char>(0x80 | (cp & 0x3F)));
        } else {
            out.push_back(static_cast<char>(0xF0 | (cp >> 18)));
            out.push_back(static_cast<char>(0x80 | ((cp >> 12) & 0x3F)));
            out.push_back(static_cast<char>(0x80 | ((cp >> 6) & 0x3F)));
            out.push_back(static_cast<char>(0x80 | (cp & 0x3F)));
        }
    }

    // At the opening quote.
    std::expected<std::string, std::string> string()
    {
        ++pos_;
        std::string out;
        for (;;) {
            if (pos_ >= text_.size()) {
                return fail("a text is not closed with '\"'");
            }
            const char c = text_[pos_++];
            if (c == '"') {
                return out;
            }
            if (static_cast<unsigned char>(c) < 0x20) {
                return fail("a control character inside a text (write it as an escape)");
            }
            if (c != '\\') {
                out.push_back(c);
                continue;
            }
            const char e = peek();
            ++pos_;
            switch (e) {
            case '"':  out.push_back('"'); break;
            case '\\': out.push_back('\\'); break;
            case '/':  out.push_back('/'); break;
            case 'b':  out.push_back('\b'); break;
            case 'f':  out.push_back('\f'); break;
            case 'n':  out.push_back('\n'); break;
            case 'r':  out.push_back('\r'); break;
            case 't':  out.push_back('\t'); break;
            case 'u': {
                auto cp = hex4();
                if (!cp) {
                    return fail("\\u needs four hex digits");
                }
                if (*cp >= 0xDC00 && *cp <= 0xDFFF) {
                    return fail("a \\u escape starts with the second half of a surrogate pair");
                }
                if (*cp >= 0xD800 && *cp <= 0xDBFF) {
                    if (!take('\\') || !take('u')) {
                        return fail("a \\u escape with the first half of a surrogate pair needs the second");
                    }
                    const auto low = hex4();
                    if (!low || *low < 0xDC00 || *low > 0xDFFF) {
                        return fail("a \\u escape with the first half of a surrogate pair needs the second");
                    }
                    cp = 0x10000 + ((*cp - 0xD800) << 10) + (*low - 0xDC00);
                }
                append_utf8(out, *cp);
                break;
            }
            default:
                return fail("unknown escape in a text");
            }
        }
    }

    std::expected<JsonValue, std::string> value()
    {
        JsonValue v;
        const char c = peek();
        if (c == '"') {
            auto text = string();
            if (!text) {
                return std::unexpected(text.error());
            }
            v.type = JsonValue::Type::String;
            v.text = std::move(*text);
            return v;
        }
        if (take_word("true")) {
            v.type = JsonValue::Type::Bool;
            v.boolean = true;
            return v;
        }
        if (take_word("false")) {
            v.type = JsonValue::Type::Bool;
            return v;
        }
        if (take_word("null")) {
            return v;
        }
        if (c == '{' || c == '[') {
            return fail("nested objects and arrays are not supported");
        }
        if (c == '-' || (c >= '0' && c <= '9')) {
            const bool negative = take('-');
            const std::size_t first = pos_;
            while (peek() >= '0' && peek() <= '9') {
                ++pos_;
            }
            const std::size_t digits = pos_ - first;
            if (digits == 0 || (digits > 1 && text_[first] == '0')) {
                return fail("not a valid number");
            }
            if (take('.')) {
                const std::size_t fraction = pos_;
                while (peek() >= '0' && peek() <= '9') {
                    ++pos_;
                }
                if (pos_ == fraction) {
                    return fail("not a valid number");
                }
                if (peek() == 'e' || peek() == 'E') {
                    return fail("numbers with an exponent are not supported");
                }
                v.type = JsonValue::Type::Decimal;
                v.text = std::string(text_.substr(first - (negative ? 1 : 0), pos_ - first + (negative ? 1 : 0)));
                return v;
            }
            if (peek() == 'e' || peek() == 'E') {
                return fail("numbers with an exponent are not supported");
            }
            if (digits > 18) {
                return fail("a number is too large");
            }
            int64_t n = 0;
            for (std::size_t i = first; i < pos_; ++i) {
                n = n * 10 + (text_[i] - '0');
            }
            v.type = JsonValue::Type::Integer;
            v.integer = negative ? -n : n;
            return v;
        }
        return fail("expected a value: text in quotes, a number, true, false or null");
    }

    std::string_view text_;
    std::size_t pos_ = 0;
};

// --- Applying ----------------------------------------------------------------------------------------

constexpr std::string_view kPortalOnly = "can only be changed in the setup portal";

class Applier {
public:
    Applier(ConfigChange &change, const AllSettings &current, std::string_view device_id, BoardFeatures features)
        : r_(change), current_(current), device_id_(device_id), features_(features)
    {
    }

    void member(const JsonMember &m)
    {
        const std::string &k = m.key;
        AllSettings &s = r_.value;
        if (k == "id") {
            if (const auto text = string(m); text && *text != device_id_) {
                error(k, "is " + *text + ", but this board is " + std::string(device_id_));
            }
        } else if (k == "name") {
            text_field(m, s.device.name);
        } else if (k == "status_led") {
            boolean(m, s.device.status_led);
        } else if (k == "tag_scan") {
            boolean(m, s.device.tag_scan);
        } else if (k == "mqtt_config") {
            boolean(m, s.device.mqtt_config);
        } else if (k == "radar_installed") {
            if (!features_.radar) {
                error(k, "this board has no radar connector");
            } else {
                boolean(m, s.device.radar_installed);
            }
        } else if (k == "dedicated_usb_a") {
            if (!features_.radar) {
                error(k, "this board has no USB source monitor");
            } else {
                // It lets the loads on without a supply that offers enough: whoever ticks it has to
                // stand at the charger (finding F260).
                same_bool(m, current_.device.dedicated_usb_a);
            }
        } else if (k == "retry_loads") {
            if (!features_.radar) {
                error(k, "this board has no USB source monitor");
            } else {
                boolean(m, r_.retry_loads);
            }
        } else if (k == "forget_panel") {
            if (!features_.panel) {
                error(k, "this board has no display");
            } else {
                boolean(m, r_.forget_panel);
            }
        } else if (k == "display_refresh_s") {
            if (!features_.display) {
                error(k, "this board has no display");
            } else if (const auto n = integer(m)) {
                if (*n < kMinDisplayRefreshS || *n > kMaxDisplayRefreshS) {
                    error(k, to_string(DeviceProblem::DisplayRefresh));
                } else {
                    s.device.display_refresh_s = static_cast<uint16_t>(*n);
                }
            }
        } else if (k == "input_limit_ma") {
            if (!features_.input_current) {
                error(k, "this board does not read its input current");
            } else if (const auto n = integer(m)) {
                if (*n < board::kMinInputLimitMa || *n > board::kMaxInputLimitMa) {
                    error(k, to_string(DeviceProblem::InputLimit));
                } else {
                    s.device.input_limit_ma = static_cast<uint16_t>(*n);
                }
            }
        } else if (k == "interval_s") {
            if (const auto n = integer(m)) {
                if (*n < telemetry::kMinPublishIntervalS || *n > telemetry::kMaxPublishIntervalS) {
                    error(k, telemetry::to_string(telemetry::MqttProblem::PublishInterval));
                } else {
                    s.mqtt.publish_interval_s = static_cast<uint16_t>(*n);
                }
            }
        } else if (k == "ha_discovery") {
            boolean(m, s.mqtt.ha_discovery);
        } else if (k == "state_message") {
            boolean(m, s.mqtt.state_message);
        } else if (k == "ha_prefix") {
            text_field(m, s.mqtt.ha_prefix);
        } else if (k == "sntp_server") {
            text_field(m, s.net.sntp_server);
        } else if (k == "timezone") {
            text_field(m, s.net.timezone);
        } else if (k == "wifi_power_save") {
            if (const auto text = string(m)) {
                if (const auto mode = net::parse_power_save(*text)) {
                    s.net.power_save = *mode;
                } else {
                    error(k, "must be \"min\", \"max\" or \"off\"");
                }
            }
        } else if (k == "scd41") {
            if (const auto text = string(m)) {
                if (const auto mode = sensors::parse_scd41_mode(*text)) {
                    s.sensors.scd41 = *mode;
                } else {
                    error(k, "must be \"off\", \"single_shot\", \"low_power\" or \"periodic\"");
                }
            }
        } else if (k == "scd41_interval_s") {
            if (const auto n = integer(m)) {
                if (*n < sensors::kMinScd41IntervalS || *n > sensors::kMaxScd41IntervalS) {
                    error(k, sensors::kScd41IntervalProblem);
                } else {
                    s.sensors.scd41_interval_s = static_cast<uint16_t>(*n);
                }
            }
        } else if (k == "sht45") {
            boolean(m, s.sensors.sht45);
        } else if (k == "sgp41") {
            boolean(m, s.sensors.sgp41);
        } else if (k == "bmp58x" || k == "bmp580") {  // bmp580: its name until 2026-12-08
            boolean(m, s.sensors.bmp58x);
        } else if (is_light_key(k) && !features_.light_sensor) {
            error(k, "this board has no light sensor");
        } else if (k == "veml6031") {
            boolean(m, s.sensors.veml6031);
        } else if (k == "veml6031_interval_s") {
            if (const auto n = integer(m)) {
                if (*n < sensors::kMinLightIntervalS || *n > sensors::kMaxLightIntervalS) {
                    error(k, sensors::kLightIntervalProblem);
                } else {
                    s.sensors.veml6031_interval_s = static_cast<uint16_t>(*n);
                }
            }
        } else if (k == "veml6031_gain") {
            if (const auto text = string(m)) {
                if (const auto gain = sensors::parse_light_gain(*text)) {
                    s.sensors.veml6031_gain = *gain;
                } else {
                    error(k, "must be \"auto\", \"x0.5\", \"x0.66\", \"x1\" or \"x2\"");
                }
            }
        } else if (k == "veml6031_integration") {
            if (const auto text = string(m)) {
                if (const auto time = sensors::parse_light_integration(*text)) {
                    s.sensors.veml6031_integration = *time;
                } else {
                    error(k, "must be \"auto\", \"50ms\", \"100ms\", \"200ms\" or \"400ms\"");
                }
            }
        } else if (is_mic_key(k) && !features_.microphone) {
            error(k, "this board has no microphone");
        } else if (k == "ics43434") {
            boolean(m, s.sensors.ics43434);
        } else if (k == "ics43434_rate_hz") {
            if (const auto n = integer(m)) {
                // Checked on the whole number before it is narrowed: 2^32 + 16000 is not 16000.
                if (*n < 0 || *n > 0xFFFF || !sensors::valid_mic_rate(static_cast<uint32_t>(*n))) {
                    error(k, sensors::kMicRateProblem);
                } else {
                    s.sensors.ics43434_rate_hz = static_cast<uint16_t>(*n);
                }
            }
        } else if (k == "ics43434_offset_db") {
            offset(m, s.sensors.ics43434_offset_tenths_db);
        } else if (k == "wifi_ssid") {
            same_text(m, current_.net.ssid.view());
        } else if (k == "wifi_country") {
            same_text(m, current_.net.country.view());
        } else if (k == "mqtt_host") {
            same_text(m, current_.mqtt.host.view());
        } else if (k == "mqtt_user") {
            same_text(m, current_.mqtt.username.view());
        } else if (k == "base_topic") {
            same_text(m, current_.mqtt.base_topic.view());
        } else if (k == "mqtt_port") {
            if (const auto n = integer(m); n && *n != current_.mqtt.port) {
                error(k, kPortalOnly);
            }
        } else if (k == "wifi_password_set") {
            same_bool(m, !current_.net.password.empty());
        } else if (k == "mqtt_password_set") {
            same_bool(m, !current_.mqtt.password.empty());
        } else if (k == "wifi_password" || k == "mqtt_password") {
            error(k, kPortalOnly);
        } else {
            error(k, "is not a setting");
        }
    }

private:
    static bool is_light_key(std::string_view k)
    {
        return k == "veml6031" || k == "veml6031_interval_s" || k == "veml6031_gain" || k == "veml6031_integration";
    }
    static bool is_mic_key(std::string_view k)
    {
        return k == "ics43434" || k == "ics43434_rate_hz" || k == "ics43434_offset_db";
    }

    void error(std::string_view field, std::string_view message)
    {
        r_.errors.push_back({std::string(field), std::string(message)});
    }

    // A number of dB with at most one decimal, -20.0 to 20.0: 2, -3.5, 0.0.
    void offset(const JsonMember &m, int16_t &tenths)
    {
        std::optional<int16_t> parsed;
        if (m.value.type == JsonValue::Type::Integer) {
            if (m.value.integer >= -1000 && m.value.integer <= 1000) {
                parsed = static_cast<int16_t>(m.value.integer * 10);
            }
        } else if (m.value.type == JsonValue::Type::Decimal) {
            parsed = sensors::parse_offset_db(m.value.text);
            if (!parsed) {
                error(m.key, "must have at most one decimal");
                return;
            }
        } else {
            error(m.key, "must be a number");
            return;
        }
        if (!parsed || *parsed < sensors::kMinMicOffsetTenths || *parsed > sensors::kMaxMicOffsetTenths) {
            error(m.key, sensors::kMicOffsetProblem);
            return;
        }
        tenths = *parsed;
    }

    std::optional<std::string> string(const JsonMember &m)
    {
        if (m.value.type != JsonValue::Type::String) {
            error(m.key, "must be text in quotes");
            return std::nullopt;
        }
        return m.value.text;
    }

    std::optional<int64_t> integer(const JsonMember &m)
    {
        if (m.value.type != JsonValue::Type::Integer) {
            error(m.key, "must be a whole number");
            return std::nullopt;
        }
        return m.value.integer;
    }

    void boolean(const JsonMember &m, bool &target)
    {
        if (m.value.type != JsonValue::Type::Bool) {
            error(m.key, "must be true or false");
            return;
        }
        target = m.value.boolean;
    }

    template <std::size_t N>
    void text_field(const JsonMember &m, net::Text<N> &target)
    {
        if (const auto text = string(m); text && !target.set(*text)) {
            error(m.key, "is too long (at most " + std::to_string(N) + " bytes)");
        }
    }

    void same_text(const JsonMember &m, std::string_view current)
    {
        if (const auto text = string(m); text && *text != current) {
            error(m.key, kPortalOnly);
        }
    }

    void same_bool(const JsonMember &m, bool current)
    {
        if (m.value.type != JsonValue::Type::Bool) {
            error(m.key, "must be true or false");
        } else if (m.value.boolean != current) {
            error(m.key, kPortalOnly);
        }
    }

    ConfigChange &r_;
    const AllSettings &current_;
    std::string_view device_id_;
    BoardFeatures features_;
};

std::string_view net_key(net::SettingProblem problem)
{
    switch (problem) {
    case net::SettingProblem::SntpServerEmpty: return "sntp_server";
    case net::SettingProblem::TimezoneEmpty:   return "timezone";
    default:                                   return {};
    }
}

std::string_view mqtt_key(telemetry::MqttProblem problem)
{
    switch (problem) {
    case telemetry::MqttProblem::HaPrefix:        return "ha_prefix";
    case telemetry::MqttProblem::PublishInterval: return "interval_s";
    default:                                      return {};
    }
}

void add_bool(std::string &out, std::string_view key, bool value)
{
    out += ",\"";
    out += key;
    out += value ? "\":true" : "\":false";
}

void add_text(std::string &out, std::string_view key, std::string_view value)
{
    out += ",\"";
    out += key;
    out += "\":\"";
    out += telemetry::json_escape(value);
    out += "\"";
}

void add_number(std::string &out, std::string_view key, unsigned value)
{
    out += ",\"";
    out += key;
    out += "\":";
    out += std::to_string(value);
}

}  // namespace

std::expected<std::vector<JsonMember>, std::string> parse_flat_object(std::string_view text)
{
    if (text.size() > kMaxConfigBytes) {
        return std::unexpected("too long: at most " + std::to_string(kMaxConfigBytes) + " bytes");
    }
    return Parser(text).object();
}

ConfigChange apply_config(std::string_view json, const AllSettings &current, std::string_view device_id,
                          BoardFeatures features)
{
    ConfigChange r;
    r.value = current;
    const auto members = parse_flat_object(json);
    if (!members) {
        r.errors.push_back({{}, members.error()});
        return r;
    }
    Applier applier(r, current, device_id, features);
    for (const JsonMember &m : *members) {
        applier.member(m);
    }
    if (r.ok()) {
        if (const auto problem = net::validate(r.value.net)) {
            r.errors.push_back({std::string(net_key(*problem)), net::to_string(*problem)});
        }
        if (const auto problem = telemetry::validate(r.value.mqtt)) {
            r.errors.push_back({std::string(mqtt_key(*problem)), telemetry::to_string(*problem)});
        }
        if (const auto problem = validate(r.value.device)) {
            r.errors.push_back({*problem == DeviceProblem::DisplayRefresh ? "display_refresh_s"
                                : *problem == DeviceProblem::InputLimit   ? "input_limit_ma"
                                                                          : "name",
                                to_string(*problem)});
        }
        if (radio_conflict(r.value.device, r.value.net)) {
            r.errors.push_back({"wifi_power_save", kRadioConflict});
        }
    }
    if (!r.ok()) {
        r.value = current;
        r.forget_panel = false;
        r.retry_loads = false;
        return r;
    }
    r.forget_panel = r.forget_panel && features.panel_remembered;
    r.retry_loads = r.retry_loads && features.loads_left_out;

    const AllSettings &a = current;
    const AllSettings &b = r.value;
    const auto note = [&r](bool differs, std::string_view key, bool &record) {
        if (differs) {
            r.changed.emplace_back(key);
            record = true;
        }
    };
    note(a.device.name.view() != b.device.name.view(), "name", r.device_changed);
    note(a.device.status_led != b.device.status_led, "status_led", r.device_changed);
    note(a.device.tag_scan != b.device.tag_scan, "tag_scan", r.device_changed);
    note(a.device.mqtt_config != b.device.mqtt_config, "mqtt_config", r.device_changed);
    note(a.device.display_refresh_s != b.device.display_refresh_s, "display_refresh_s", r.device_changed);
    if (r.forget_panel) {
        r.changed.emplace_back("forget_panel");
    }
    if (r.retry_loads) {
        r.changed.emplace_back("retry_loads");
    }
    note(a.device.radar_installed != b.device.radar_installed, "radar_installed", r.device_changed);
    note(a.device.input_limit_ma != b.device.input_limit_ma, "input_limit_ma", r.device_changed);
    note(a.mqtt.publish_interval_s != b.mqtt.publish_interval_s, "interval_s", r.mqtt_changed);
    note(a.mqtt.state_message != b.mqtt.state_message, "state_message", r.mqtt_changed);
    note(a.mqtt.ha_discovery != b.mqtt.ha_discovery, "ha_discovery", r.mqtt_changed);
    note(a.mqtt.ha_prefix.view() != b.mqtt.ha_prefix.view(), "ha_prefix", r.mqtt_changed);
    note(a.net.sntp_server.view() != b.net.sntp_server.view(), "sntp_server", r.net_changed);
    note(a.net.timezone.view() != b.net.timezone.view(), "timezone", r.net_changed);
    note(a.net.power_save != b.net.power_save, "wifi_power_save", r.net_changed);
    note(a.sensors.sht45 != b.sensors.sht45, "sht45", r.sensors_changed);
    note(a.sensors.scd41 != b.sensors.scd41, "scd41", r.sensors_changed);
    note(a.sensors.scd41_interval_s != b.sensors.scd41_interval_s, "scd41_interval_s", r.sensors_changed);
    note(a.sensors.sgp41 != b.sensors.sgp41, "sgp41", r.sensors_changed);
    note(a.sensors.bmp58x != b.sensors.bmp58x, "bmp58x", r.sensors_changed);
    note(a.sensors.veml6031 != b.sensors.veml6031, "veml6031", r.sensors_changed);
    note(a.sensors.veml6031_interval_s != b.sensors.veml6031_interval_s, "veml6031_interval_s", r.sensors_changed);
    note(a.sensors.veml6031_gain != b.sensors.veml6031_gain, "veml6031_gain", r.sensors_changed);
    note(a.sensors.veml6031_integration != b.sensors.veml6031_integration, "veml6031_integration", r.sensors_changed);
    note(a.sensors.ics43434 != b.sensors.ics43434, "ics43434", r.sensors_changed);
    note(a.sensors.ics43434_rate_hz != b.sensors.ics43434_rate_hz, "ics43434_rate_hz", r.sensors_changed);
    note(a.sensors.ics43434_offset_tenths_db != b.sensors.ics43434_offset_tenths_db, "ics43434_offset_db",
         r.sensors_changed);
    return r;
}

std::string config_json(const AllSettings &s, std::string_view device_id, BoardFeatures features)
{
    std::string out;
    out.reserve(640);
    out += "{\"id\":\"";
    out += telemetry::json_escape(device_id);
    out += "\"";
    add_text(out, "name", s.device.name.view());
    add_bool(out, "status_led", s.device.status_led);
    add_bool(out, "tag_scan", s.device.tag_scan);
    add_bool(out, "mqtt_config", s.device.mqtt_config);
    if (features.display) {
        add_number(out, "display_refresh_s", s.device.display_refresh_s);
    }
    if (features.radar) {
        add_bool(out, "radar_installed", s.device.radar_installed);
        add_bool(out, "dedicated_usb_a", s.device.dedicated_usb_a);
    }
    if (features.input_current) {
        add_number(out, "input_limit_ma", s.device.input_limit_ma);
    }
    add_number(out, "interval_s", s.mqtt.publish_interval_s);
    add_bool(out, "state_message", s.mqtt.state_message);
    add_bool(out, "ha_discovery", s.mqtt.ha_discovery);
    add_text(out, "ha_prefix", s.mqtt.ha_prefix.view());
    add_text(out, "sntp_server", s.net.sntp_server.view());
    add_text(out, "timezone", s.net.timezone.view());
    add_text(out, "wifi_power_save", net::power_save_name(s.net.power_save));
    add_bool(out, "sht45", s.sensors.sht45);
    add_text(out, "scd41", sensors::scd41_mode_name(s.sensors.scd41));
    add_number(out, "scd41_interval_s", s.sensors.scd41_interval_s);
    add_bool(out, "sgp41", s.sensors.sgp41);
    add_bool(out, "bmp58x", s.sensors.bmp58x);
    if (features.light_sensor) {
        add_bool(out, "veml6031", s.sensors.veml6031);
        add_number(out, "veml6031_interval_s", s.sensors.veml6031_interval_s);
        add_text(out, "veml6031_gain", sensors::light_gain_name(s.sensors.veml6031_gain));
        add_text(out, "veml6031_integration", sensors::light_integration_name(s.sensors.veml6031_integration));
    }
    if (features.microphone) {
        add_bool(out, "ics43434", s.sensors.ics43434);
        add_number(out, "ics43434_rate_hz", s.sensors.ics43434_rate_hz);
        out += ",\"ics43434_offset_db\":";
        out += sensors::format_offset_db(s.sensors.ics43434_offset_tenths_db).text;
    }
    add_text(out, "wifi_ssid", s.net.ssid.view());
    add_bool(out, "wifi_password_set", !s.net.password.empty());
    add_text(out, "wifi_country", s.net.country.view());
    add_text(out, "mqtt_host", s.mqtt.host.view());
    add_number(out, "mqtt_port", s.mqtt.port);
    add_text(out, "mqtt_user", s.mqtt.username.view());
    add_bool(out, "mqtt_password_set", !s.mqtt.password.empty());
    add_text(out, "base_topic", s.mqtt.base_topic.view());
    out += "}";
    return out;
}

std::string config_result_json(std::string_view result, std::span<const std::string> changed,
                               std::span<const ConfigError> errors, std::string_view detail)
{
    std::string out = "{\"result\":\"";
    out += telemetry::json_escape(result);
    out += "\"";
    if (!changed.empty()) {
        out += ",\"changed\":[";
        for (std::size_t i = 0; i < changed.size(); ++i) {
            out += i == 0 ? "\"" : ",\"";
            out += telemetry::json_escape(changed[i]);
            out += "\"";
        }
        out += "],\"restart\":true";
    }
    if (!errors.empty()) {
        out += ",\"errors\":[";
        for (std::size_t i = 0; i < errors.size(); ++i) {
            out += i == 0 ? "{" : ",{";
            if (!errors[i].field.empty()) {
                out += "\"field\":\"";
                out += telemetry::json_escape(errors[i].field);
                out += "\",";
            }
            out += "\"message\":\"";
            out += telemetry::json_escape(errors[i].message);
            out += "\"}";
        }
        out += "]";
    }
    if (!detail.empty()) {
        out += ",\"detail\":\"";
        out += telemetry::json_escape(detail);
        out += "\"";
    }
    out += "}";
    return out;
}

}  // namespace settings
