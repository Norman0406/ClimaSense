#include "portal/form.h"

#include <algorithm>

#include "ota/logic.h"
#include "settings/store.h"

namespace portal {

namespace {

int hex_value(char c)
{
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

std::string_view net_field(net::SettingProblem problem)
{
    switch (problem) {
    case net::SettingProblem::PasswordLength:
    case net::SettingProblem::PasswordCharacters: return field::kPassword;
    case net::SettingProblem::CountryCode:        return field::kCountry;
    case net::SettingProblem::SntpServerEmpty:    return field::kSntpServer;
    case net::SettingProblem::TimezoneEmpty:      return field::kTimezone;
    }
    return field::kSsid;
}

std::string_view mqtt_field(telemetry::MqttProblem problem)
{
    switch (problem) {
    case telemetry::MqttProblem::HostCharacters:      return field::kMqttHost;
    case telemetry::MqttProblem::Port:                return field::kMqttPort;
    case telemetry::MqttProblem::PasswordWithoutUser: return field::kMqttPassword;
    case telemetry::MqttProblem::BaseTopic:           return field::kMqttTopic;
    case telemetry::MqttProblem::HaPrefix:            return field::kHaPrefix;
    case telemetry::MqttProblem::PublishInterval:     return field::kMqttInterval;
    }
    return field::kMqttHost;
}

// Sets a text field from the form; records an error if the value is malformed or too long.
template <std::size_t N>
void take(std::string_view body, std::string_view key, net::Text<N> &target, std::vector<FieldError> &errors)
{
    FormValue v = form_value(body, key);
    if (v.status == FieldStatus::Missing) {
        return;
    }
    if (v.status == FieldStatus::Malformed) {
        errors.push_back({key, "could not be read; please enter it again"});
        return;
    }
    if (!target.set(v.value)) {
        errors.push_back({key, "is too long (at most " + std::to_string(N) + " bytes)"});
    }
}

// The network name: from the selector, or typed in.
void take_network(std::string_view body, FormResult &r)
{
    net::Text<32> &ssid = r.net.ssid;
    std::vector<FieldError> &errors = r.errors;
    const FormValue choice = form_value(body, field::kNetwork);
    if (choice.status == FieldStatus::Missing) {
        take(body, field::kSsid, ssid, errors);  // a form without the selector
        return;
    }
    if (choice.status == FieldStatus::Malformed) {
        errors.push_back({field::kSsid, "could not be read; please choose the network again"});
        return;
    }
    const std::string_view value = choice.value;
    if (value.empty()) {
        return;  // nothing chosen: the current network stays
    }
    if (value == field::kOtherNetwork) {
        const FormValue typed = form_value(body, field::kSsid);
        r.other_network = true;
        r.other_ssid = typed.value;
        if (typed.status == FieldStatus::Malformed) {
            errors.push_back({field::kSsid, "could not be read; please enter it again"});
        } else if (typed.value.empty()) {
            errors.push_back({field::kSsid, "enter the name of the network"});
        } else if (!ssid.set(typed.value)) {
            errors.push_back({field::kSsid, "is too long (at most 32 bytes)"});
        }
        return;
    }
    if (!value.starts_with(field::kNetworkPrefix) || value.size() == field::kNetworkPrefix.size()) {
        errors.push_back({field::kSsid, "could not be read; please choose the network again"});
        return;
    }
    if (!ssid.set(value.substr(field::kNetworkPrefix.size()))) {
        errors.push_back({field::kSsid, "is too long (at most 32 bytes)"});
    }
}

}  // namespace

std::optional<std::string> url_decode(std::string_view text)
{
    std::string out;
    out.reserve(text.size());
    for (std::size_t i = 0; i < text.size(); ++i) {
        const char c = text[i];
        if (c == '+') {
            out.push_back(' ');
        } else if (c == '%') {
            if (i + 2 >= text.size()) {
                return std::nullopt;  // "%" or "%X" at the end: the two hex digits are missing
            }
            const int hi = hex_value(text[i + 1]);
            const int lo = hex_value(text[i + 2]);
            if (hi < 0 || lo < 0) {
                return std::nullopt;
            }
            out.push_back(static_cast<char>((hi << 4) | lo));
            i += 2;
        } else {
            out.push_back(c);
        }
    }
    return out;
}

FormValue form_value(std::string_view body, std::string_view key)
{
    while (!body.empty()) {
        const std::size_t amp = body.find('&');
        const std::string_view pair = body.substr(0, amp);
        body = amp == std::string_view::npos ? std::string_view{} : body.substr(amp + 1);

        const std::size_t eq = pair.find('=');
        const auto decoded_key = url_decode(pair.substr(0, eq));
        if (!decoded_key || *decoded_key != key) {
            continue;
        }
        const std::string_view raw = eq == std::string_view::npos ? std::string_view{} : pair.substr(eq + 1);
        auto value = url_decode(raw);
        if (!value) {
            return {FieldStatus::Malformed, {}};
        }
        return {FieldStatus::Present, std::move(*value)};
    }
    return {};
}

FormResult apply_form(std::string_view body, const net::NetSettings &current_net,
                      const settings::DeviceSettings &current_device,
                      const telemetry::MqttSettings &current_mqtt,
                      const sensors::SensorSettings &current_sensors)
{
    FormResult r{current_net, current_device, current_mqtt, current_sensors, {}, false, {}, false};

    take_network(body, r);
    take(body, field::kName, r.device.name, r.errors);
    if (form_value(body, field::kDeviceSection).status == FieldStatus::Present) {
        r.device.status_led = form_value(body, field::kStatusLed).status == FieldStatus::Present;
        r.device.tag_scan = form_value(body, field::kTagScan).status == FieldStatus::Present;
        r.device.mqtt_config = form_value(body, field::kMqttConfig).status == FieldStatus::Present;
    }
    if (form_value(body, field::kChargerSection).status == FieldStatus::Present) {
        r.device.radar_installed = form_value(body, field::kRadarInstalled).status == FieldStatus::Present;
        r.device.dedicated_usb_a = form_value(body, field::kDedicatedUsbA).status == FieldStatus::Present;
    }
    if (const FormValue limit = form_value(body, field::kInputLimit); limit.status != FieldStatus::Missing) {
        const auto parsed = limit.status == FieldStatus::Present ? settings::parse_port(limit.value) : std::nullopt;
        if (parsed && *parsed >= board::kMinInputLimitMa && *parsed <= board::kMaxInputLimitMa) {
            r.device.input_limit_ma = *parsed;
        } else {
            r.errors.push_back({field::kInputLimit, settings::to_string(settings::DeviceProblem::InputLimit)});
        }
    }
    r.release_sensors = form_value(body, field::kReleaseSensors).value == "1";
    r.forget_panel = form_value(body, field::kForgetPanel).value == "1";
    r.retry_loads = form_value(body, field::kRetryLoads).value == "1";
    FormValue refresh = form_value(body, field::kDisplayRefresh);
    if (refresh.status == FieldStatus::Malformed) {
        r.errors.push_back({field::kDisplayRefresh, "could not be read; please enter it again"});
    } else if (refresh.status == FieldStatus::Present) {
        const auto parsed = settings::parse_seconds(refresh.value);
        if (parsed && *parsed >= settings::kMinDisplayRefreshS && *parsed <= settings::kMaxDisplayRefreshS) {
            r.device.display_refresh_s = *parsed;
        } else {
            r.errors.push_back({field::kDisplayRefresh, "must be a number of seconds between " +
                                                            std::to_string(settings::kMinDisplayRefreshS) + " and " +
                                                            std::to_string(settings::kMaxDisplayRefreshS)});
        }
    }
    if (const FormValue ps = form_value(body, field::kPowerSave); ps.status != FieldStatus::Missing) {
        const auto mode = ps.status == FieldStatus::Present ? net::parse_power_save(ps.value) : std::nullopt;
        if (mode) {
            r.net.power_save = *mode;
        } else {
            r.errors.push_back({field::kPowerSave, "could not be read; please choose it again"});
        }
    }
    if (const FormValue mode = form_value(body, field::kScd41Mode); mode.status != FieldStatus::Missing) {
        const auto parsed = mode.status == FieldStatus::Present ? sensors::parse_scd41_mode(mode.value) : std::nullopt;
        if (parsed) {
            r.sensors.scd41 = *parsed;
        } else {
            r.errors.push_back({field::kScd41Mode, "could not be read; please choose it again"});
        }
    }
    FormValue co2_interval = form_value(body, field::kScd41Interval);
    if (co2_interval.status == FieldStatus::Malformed) {
        r.errors.push_back({field::kScd41Interval, "could not be read; please enter it again"});
    } else if (co2_interval.status == FieldStatus::Present) {
        const auto parsed = settings::parse_seconds(co2_interval.value);
        if (parsed && *parsed >= sensors::kMinScd41IntervalS && *parsed <= sensors::kMaxScd41IntervalS) {
            r.sensors.scd41_interval_s = *parsed;
        } else {
            r.errors.push_back({field::kScd41Interval, "must be a number of seconds between " +
                                                           std::to_string(sensors::kMinScd41IntervalS) + " and " +
                                                           std::to_string(sensors::kMaxScd41IntervalS)});
        }
    }
    if (form_value(body, field::kSensorSection).status == FieldStatus::Present) {
        r.sensors.sht45 = form_value(body, field::kSht45).status == FieldStatus::Present;
        r.sensors.sgp41 = form_value(body, field::kSgp41).status == FieldStatus::Present;
        r.sensors.bmp58x = form_value(body, field::kBmp58x).status == FieldStatus::Present;
    }

    // Light sensor (revision 2.0).
    if (form_value(body, field::kLightSection).status == FieldStatus::Present) {
        r.sensors.veml6031 = form_value(body, field::kLight).status == FieldStatus::Present;
    }
    FormValue light_interval = form_value(body, field::kLightInterval);
    if (light_interval.status == FieldStatus::Malformed) {
        r.errors.push_back({field::kLightInterval, "could not be read; please enter it again"});
    } else if (light_interval.status == FieldStatus::Present) {
        const auto parsed = settings::parse_seconds(light_interval.value);
        if (parsed && *parsed >= sensors::kMinLightIntervalS && *parsed <= sensors::kMaxLightIntervalS) {
            r.sensors.veml6031_interval_s = *parsed;
        } else {
            r.errors.push_back({field::kLightInterval, "must be a number of seconds between " +
                                                           std::to_string(sensors::kMinLightIntervalS) + " and " +
                                                           std::to_string(sensors::kMaxLightIntervalS)});
        }
    }
    if (const FormValue gain = form_value(body, field::kLightGain); gain.status != FieldStatus::Missing) {
        const auto parsed = gain.status == FieldStatus::Present ? sensors::parse_light_gain(gain.value) : std::nullopt;
        if (parsed) {
            r.sensors.veml6031_gain = *parsed;
        } else {
            r.errors.push_back({field::kLightGain, "could not be read; please choose it again"});
        }
    }
    if (const FormValue time = form_value(body, field::kLightIntegration); time.status != FieldStatus::Missing) {
        const auto parsed =
            time.status == FieldStatus::Present ? sensors::parse_light_integration(time.value) : std::nullopt;
        if (parsed) {
            r.sensors.veml6031_integration = *parsed;
        } else {
            r.errors.push_back({field::kLightIntegration, "could not be read; please choose it again"});
        }
    }

    // Microphone (revision 2.0).
    if (form_value(body, field::kMicSection).status == FieldStatus::Present) {
        r.sensors.ics43434 = form_value(body, field::kMic).status == FieldStatus::Present;
    }
    if (const FormValue rate = form_value(body, field::kMicRate); rate.status != FieldStatus::Missing) {
        const auto parsed = rate.status == FieldStatus::Present ? settings::parse_port(rate.value) : std::nullopt;
        if (parsed && sensors::valid_mic_rate(*parsed)) {
            r.sensors.ics43434_rate_hz = *parsed;
        } else {
            r.errors.push_back({field::kMicRate, "could not be read; please choose it again"});
        }
    }
    FormValue offset = form_value(body, field::kMicOffset);
    if (offset.status == FieldStatus::Malformed) {
        r.errors.push_back({field::kMicOffset, "could not be read; please enter it again"});
    } else if (offset.status == FieldStatus::Present) {
        // A decimal comma is taken as well: "-3,5".
        std::string text = offset.value;
        for (char &c : text) {
            c = c == ',' ? '.' : c;
        }
        const auto parsed = sensors::parse_offset_db(text);
        if (parsed && *parsed >= sensors::kMinMicOffsetTenths && *parsed <= sensors::kMaxMicOffsetTenths) {
            r.sensors.ics43434_offset_tenths_db = *parsed;
        } else {
            r.errors.push_back({field::kMicOffset, "must be a number of dB between -20.0 and 20.0, with at most "
                                                   "one decimal"});
        }
    }
    take(body, field::kSntpServer, r.net.sntp_server, r.errors);
    take(body, field::kTimezone, r.net.timezone, r.errors);

    // Country: accepted in any case, stored in upper case.
    FormValue country = form_value(body, field::kCountry);
    if (country.status == FieldStatus::Malformed) {
        r.errors.push_back({field::kCountry, "could not be read; please enter it again"});
    } else if (country.status == FieldStatus::Present) {
        std::transform(country.value.begin(), country.value.end(), country.value.begin(),
                       [](char c) { return (c >= 'a' && c <= 'z') ? static_cast<char>(c - 'a' + 'A') : c; });
        if (!r.net.country.set(country.value)) {
            r.errors.push_back({field::kCountry, "must be two capital letters, e.g. CH"});
        }
    }

    // Password.
    const bool open_network = form_value(body, field::kOpenNetwork).status == FieldStatus::Present;
    FormValue password = form_value(body, field::kPassword);
    const bool ssid_changed = r.net.ssid.view() != current_net.ssid.view();
    if (password.status == FieldStatus::Malformed) {
        r.errors.push_back({field::kPassword, "could not be read; please enter it again"});
    } else if (open_network && !password.value.empty()) {
        r.errors.push_back({field::kPassword, "either enter a password or tick \"open network\", not both"});
    } else if (open_network) {
        r.net.password.set("");
    } else if (!password.value.empty()) {
        if (!r.net.password.set(password.value)) {
            r.errors.push_back({field::kPassword, "is too long (at most 64 characters)"});
        }
    } else if (ssid_changed && !r.net.ssid.empty()) {
        r.errors.push_back({field::kPassword, "enter the password of the new network, or tick \"open network\""});
    }  // else: empty, same network: the stored password stays

    // MQTT
    take(body, field::kMqttHost, r.mqtt.host, r.errors);
    take(body, field::kMqttUser, r.mqtt.username, r.errors);
    take(body, field::kMqttTopic, r.mqtt.base_topic, r.errors);
    take(body, field::kHaPrefix, r.mqtt.ha_prefix, r.errors);
    FormValue port = form_value(body, field::kMqttPort);
    if (port.status == FieldStatus::Malformed) {
        r.errors.push_back({field::kMqttPort, "could not be read; please enter it again"});
    } else if (port.status == FieldStatus::Present) {
        if (const auto parsed = settings::parse_port(port.value)) {
            r.mqtt.port = *parsed;
        } else {
            r.errors.push_back({field::kMqttPort, "must be a number between 1 and 65535"});
        }
    }
    FormValue interval = form_value(body, field::kMqttInterval);
    if (interval.status == FieldStatus::Malformed) {
        r.errors.push_back({field::kMqttInterval, "could not be read; please enter it again"});
    } else if (interval.status == FieldStatus::Present) {
        const auto parsed = settings::parse_seconds(interval.value);
        if (parsed && *parsed >= telemetry::kMinPublishIntervalS && *parsed <= telemetry::kMaxPublishIntervalS) {
            r.mqtt.publish_interval_s = *parsed;
        } else {
            r.errors.push_back({field::kMqttInterval, "must be a number of seconds between " +
                                                          std::to_string(telemetry::kMinPublishIntervalS) + " and " +
                                                          std::to_string(telemetry::kMaxPublishIntervalS)});
        }
    }
    const bool mqtt_no_password = form_value(body, field::kMqttNoPassword).status == FieldStatus::Present;
    FormValue mqtt_password = form_value(body, field::kMqttPassword);
    if (mqtt_password.status == FieldStatus::Malformed) {
        r.errors.push_back({field::kMqttPassword, "could not be read; please enter it again"});
    } else if (mqtt_no_password && !mqtt_password.value.empty()) {
        r.errors.push_back({field::kMqttPassword, "either enter a password or tick \"no user name or password\", not both"});
    } else if (mqtt_no_password || r.mqtt.username.empty()) {
        // The checkbox means an anonymous broker: no user name either. The page's script disables
        // both fields when it is ticked, so they are not sent; without the script the user name may
        // still be in the form, and is dropped here.
        if (mqtt_no_password) {
            r.mqtt.username.set("");
        }
        r.mqtt.password.set("");
    } else if (!mqtt_password.value.empty() && !r.mqtt.password.set(mqtt_password.value)) {
        r.errors.push_back({field::kMqttPassword, "is too long (at most 63 bytes)"});
    }  // else: empty: the stored password stays
    if (form_value(body, field::kMqttSection).status == FieldStatus::Present) {
        r.mqtt.ha_discovery = form_value(body, field::kHaDiscovery).status == FieldStatus::Present;
        r.mqtt.state_message = form_value(body, field::kStateMessage).status == FieldStatus::Present;
    }

    if (r.errors.empty()) {
        if (const auto problem = telemetry::validate(r.mqtt)) {
            r.errors.push_back({mqtt_field(*problem), telemetry::to_string(*problem)});
        }
        if (const auto problem = net::validate(r.net)) {
            r.errors.push_back({net_field(*problem), net::to_string(*problem)});
        }
        if (const auto problem = settings::validate(r.device)) {
            r.errors.push_back({*problem == settings::DeviceProblem::DisplayRefresh ? field::kDisplayRefresh
                                : *problem == settings::DeviceProblem::InputLimit   ? field::kInputLimit
                                                                                    : field::kName,
                                settings::to_string(*problem)});
        }
        if (settings::radio_conflict(r.device, r.net)) {
            r.errors.push_back({field::kPowerSave, settings::kRadioConflict});
        }
    }
    return r;
}

UrlUpdate parse_url_update(std::string_view body)
{
    UrlUpdate r;
    const FormValue url = form_value(body, field::kUpdateUrl);
    r.force = form_value(body, field::kUpdateForce).value == "1";
    if (url.status == FieldStatus::Malformed) {
        r.error = "The address could not be read; please enter it again.";
        return r;
    }
    std::string_view text = url.value;
    while (!text.empty() && (text.front() == ' ' || text.front() == '	')) {
        text.remove_prefix(1);
    }
    while (!text.empty() && (text.back() == ' ' || text.back() == '	')) {
        text.remove_suffix(1);
    }
    if (text.empty()) {
        r.error = "Enter the address of the firmware file.";
        return r;
    }
    if (text.size() > kMaxUpdateUrlBytes) {
        r.error = "The address is too long.";
        return r;
    }
    // The same rules as the MQTT command; a space would read as its "force".
    const auto command = text.find(' ') == std::string_view::npos ? ota::parse_update_command(text) : std::nullopt;
    if (!command) {
        r.error = "The address must start with http:// or https:// and contain no spaces.";
        return r;
    }
    r.url = command->url;
    return r;
}

}  // namespace portal
