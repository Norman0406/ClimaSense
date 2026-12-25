#include "settings/store.h"

#include <array>
#include <cstdio>
#include <string>
#include <string_view>

namespace settings {

namespace {

// Reads one field. Not stored: the default stays. Stored: it replaces the default, even if
// empty. A value too long for the field counts as invalid (`bad`).
template <std::size_t N>
void load_field(KvStore &store, const char *key, net::Text<N> &field, uint8_t &stored, bool &bad, bool &failed)
{
    std::array<char, N + 1> buffer{};
    const auto r = store.get(key, buffer);
    if (r) {
        field.set(std::string_view(buffer.data(), *r));
        ++stored;
    } else if (r.error() == KvError::TooLong) {
        bad = true;
    } else if (r.error() == KvError::Failed) {
        failed = true;
    }
}

// Reads a field stored as text into a small buffer; the parsing is the caller's.
std::optional<std::string> load_raw(KvStore &store, const char *key, uint8_t &stored, bool &bad, bool &failed)
{
    std::array<char, 16> buffer{};
    const auto r = store.get(key, buffer);
    if (r) {
        ++stored;
        return std::string(buffer.data(), *r);
    }
    if (r.error() == KvError::TooLong) {
        bad = true;
    } else if (r.error() == KvError::Failed) {
        failed = true;
    }
    return std::nullopt;
}

// A switch stored as "1" or "0"; anything else makes the record invalid (`bad`).
void load_bool(KvStore &store, const char *key, bool &field, uint8_t &stored, bool &bad, bool &failed)
{
    if (const auto raw = load_raw(store, key, stored, bad, failed)) {
        if (*raw == "1" || *raw == "0") {
            field = *raw == "1";
        } else {
            bad = true;
        }
    }
}

template <std::size_t N>
bool save_field(KvStore &store, const char *key, const net::Text<N> &field)
{
    return store.set(key, field.view()).has_value();
}

}  // namespace

Loaded<net::NetSettings> load_net(KvStore &store, const net::NetSettings &defaults)
{
    Loaded<net::NetSettings> result{defaults};
    bool bad = false;
    load_field(store, key::kWifiSsid, result.value.ssid, result.stored_fields, bad, result.store_failed);
    load_field(store, key::kWifiPassword, result.value.password, result.stored_fields, bad, result.store_failed);
    load_field(store, key::kWifiCountry, result.value.country, result.stored_fields, bad, result.store_failed);
    load_field(store, key::kSntpServer, result.value.sntp_server, result.stored_fields, bad, result.store_failed);
    load_field(store, key::kTimezone, result.value.timezone, result.stored_fields, bad, result.store_failed);
    if (const auto ps = load_raw(store, key::kWifiPowerSave, result.stored_fields, bad, result.store_failed)) {
        if (const auto mode = net::parse_power_save(*ps)) {
            result.value.power_save = *mode;
        } else {
            bad = true;
        }
    }
    if (bad || net::validate(result.value)) {
        result.value = defaults;
        result.rejected = true;
    }
    return result;
}

Loaded<DeviceSettings> load_device(KvStore &store, const DeviceSettings &defaults)
{
    Loaded<DeviceSettings> result{defaults};
    bool bad = false;
    load_field(store, key::kDeviceName, result.value.name, result.stored_fields, bad, result.store_failed);
    load_bool(store, key::kStatusLed, result.value.status_led, result.stored_fields, bad, result.store_failed);
    load_bool(store, key::kTagScan, result.value.tag_scan, result.stored_fields, bad, result.store_failed);
    load_bool(store, key::kMqttConfig, result.value.mqtt_config, result.stored_fields, bad, result.store_failed);
    load_bool(store, key::kRadarInstalled, result.value.radar_installed, result.stored_fields, bad,
              result.store_failed);
    load_bool(store, key::kDedicatedUsbA, result.value.dedicated_usb_a, result.stored_fields, bad,
              result.store_failed);
    if (const auto refresh = load_raw(store, key::kDisplayRefresh, result.stored_fields, bad, result.store_failed)) {
        if (const auto parsed = parse_seconds(*refresh)) {
            result.value.display_refresh_s = *parsed;
        } else {
            bad = true;
        }
    }
    if (const auto limit = load_raw(store, key::kInputLimit, result.stored_fields, bad, result.store_failed)) {
        if (const auto parsed = parse_port(*limit)) {  // a whole number; the range is checked below
            result.value.input_limit_ma = *parsed;
        } else {
            bad = true;
        }
    }
    if (bad || validate(result.value)) {
        result.value = defaults;
        result.rejected = true;
    }
    return result;
}

std::optional<uint16_t> parse_port(std::string_view text)
{
    if (text.empty() || text.size() > 5 || text[0] == '0') {
        return std::nullopt;
    }
    uint32_t value = 0;
    for (const char c : text) {
        if (c < '0' || c > '9') {
            return std::nullopt;
        }
        value = value * 10 + static_cast<uint32_t>(c - '0');
    }
    if (value > 65535) {
        return std::nullopt;
    }
    return static_cast<uint16_t>(value);
}

Loaded<telemetry::MqttSettings> load_mqtt(KvStore &store, const telemetry::MqttSettings &defaults)
{
    Loaded<telemetry::MqttSettings> result{defaults};
    bool bad = false;
    auto &v = result.value;
    load_field(store, key::kMqttHost, v.host, result.stored_fields, bad, result.store_failed);
    load_field(store, key::kMqttUser, v.username, result.stored_fields, bad, result.store_failed);
    load_field(store, key::kMqttPassword, v.password, result.stored_fields, bad, result.store_failed);
    load_field(store, key::kMqttBaseTopic, v.base_topic, result.stored_fields, bad, result.store_failed);
    load_field(store, key::kHaPrefix, v.ha_prefix, result.stored_fields, bad, result.store_failed);
    if (const auto port = load_raw(store, key::kMqttPort, result.stored_fields, bad, result.store_failed)) {
        if (const auto parsed = parse_port(*port)) {
            v.port = *parsed;
        } else {
            bad = true;
        }
    }
    if (const auto interval = load_raw(store, key::kMqttInterval, result.stored_fields, bad, result.store_failed)) {
        if (const auto parsed = parse_seconds(*interval)) {
            v.publish_interval_s = *parsed;
        } else {
            bad = true;
        }
    }
    load_bool(store, key::kHaDiscovery, v.ha_discovery, result.stored_fields, bad, result.store_failed);
    load_bool(store, key::kStateMessage, v.state_message, result.stored_fields, bad, result.store_failed);
    if (bad || telemetry::validate(v)) {
        result.value = defaults;
        result.rejected = true;
    }
    return result;
}

Loaded<sensors::SensorSettings> load_sensors(KvStore &store, const sensors::SensorSettings &defaults)
{
    Loaded<sensors::SensorSettings> result{defaults};
    bool bad = false;
    if (const auto mode = load_raw(store, key::kScd41Mode, result.stored_fields, bad, result.store_failed)) {
        if (const auto parsed = sensors::parse_scd41_mode(*mode)) {
            result.value.scd41 = *parsed;
        } else {
            bad = true;
        }
    }
    if (const auto interval = load_raw(store, key::kScd41Interval, result.stored_fields, bad, result.store_failed)) {
        if (const auto parsed = parse_seconds(*interval)) {
            result.value.scd41_interval_s = *parsed;
        } else {
            bad = true;
        }
    }
    load_bool(store, key::kSht45, result.value.sht45, result.stored_fields, bad, result.store_failed);
    load_bool(store, key::kSgp41, result.value.sgp41, result.stored_fields, bad, result.store_failed);
    const uint8_t stored_before_bmp = result.stored_fields;
    load_bool(store, key::kBmp58x, result.value.bmp58x, result.stored_fields, bad, result.store_failed);
    if (result.stored_fields == stored_before_bmp) {
        load_bool(store, key::kBmp580Legacy, result.value.bmp58x, result.stored_fields, bad, result.store_failed);
    }
    load_bool(store, key::kVeml6031, result.value.veml6031, result.stored_fields, bad, result.store_failed);
    if (const auto raw = load_raw(store, key::kVeml6031Interval, result.stored_fields, bad, result.store_failed)) {
        if (const auto parsed = parse_seconds(*raw)) {
            result.value.veml6031_interval_s = *parsed;
        } else {
            bad = true;
        }
    }
    if (const auto raw = load_raw(store, key::kVeml6031Gain, result.stored_fields, bad, result.store_failed)) {
        if (const auto parsed = sensors::parse_light_gain(*raw)) {
            result.value.veml6031_gain = *parsed;
        } else {
            bad = true;
        }
    }
    if (const auto raw = load_raw(store, key::kVeml6031Integration, result.stored_fields, bad, result.store_failed)) {
        if (const auto parsed = sensors::parse_light_integration(*raw)) {
            result.value.veml6031_integration = *parsed;
        } else {
            bad = true;
        }
    }
    load_bool(store, key::kIcs43434, result.value.ics43434, result.stored_fields, bad, result.store_failed);
    if (const auto raw = load_raw(store, key::kIcs43434Rate, result.stored_fields, bad, result.store_failed)) {
        if (const auto parsed = parse_port(*raw)) {
            result.value.ics43434_rate_hz = *parsed;
        } else {
            bad = true;
        }
    }
    if (const auto raw = load_raw(store, key::kIcs43434Offset, result.stored_fields, bad, result.store_failed)) {
        if (const auto parsed = sensors::parse_offset_db(*raw)) {
            result.value.ics43434_offset_tenths_db = *parsed;
        } else {
            bad = true;
        }
    }
    if (bad || !sensors::valid(result.value)) {
        result.value = defaults;
        result.rejected = true;
    }
    return result;
}

std::optional<SaveError> save_sensors(KvStore &store, const sensors::SensorSettings &settings)
{
    if (!sensors::valid(settings)) {
        return SaveError::Invalid;
    }
    char interval[8];
    snprintf(interval, sizeof(interval), "%u", static_cast<unsigned>(settings.scd41_interval_s));
    char light_interval[8];
    snprintf(light_interval, sizeof(light_interval), "%u", static_cast<unsigned>(settings.veml6031_interval_s));
    char rate[8];
    snprintf(rate, sizeof(rate), "%u", static_cast<unsigned>(settings.ics43434_rate_hz));
    const bool ok = store.set(key::kScd41Mode, sensors::scd41_mode_name(settings.scd41)).has_value() &&
                    store.set(key::kScd41Interval, interval).has_value() &&
                    store.set(key::kSht45, settings.sht45 ? "1" : "0").has_value() &&
                    store.set(key::kSgp41, settings.sgp41 ? "1" : "0").has_value() &&
                    store.set(key::kBmp58x, settings.bmp58x ? "1" : "0").has_value() &&
                    store.set(key::kVeml6031, settings.veml6031 ? "1" : "0").has_value() &&
                    store.set(key::kVeml6031Interval, light_interval).has_value() &&
                    store.set(key::kVeml6031Gain, sensors::light_gain_name(settings.veml6031_gain)).has_value() &&
                    store.set(key::kVeml6031Integration,
                              sensors::light_integration_name(settings.veml6031_integration))
                        .has_value() &&
                    store.set(key::kIcs43434, settings.ics43434 ? "1" : "0").has_value() &&
                    store.set(key::kIcs43434Rate, rate).has_value() &&
                    store.set(key::kIcs43434Offset, sensors::format_offset_db(settings.ics43434_offset_tenths_db).text)
                        .has_value() &&
                    store.commit().has_value();
    return ok ? std::nullopt : std::optional<SaveError>{SaveError::StoreFailed};
}

std::optional<SaveError> save_mqtt(KvStore &store, const telemetry::MqttSettings &settings)
{
    if (telemetry::validate(settings)) {
        return SaveError::Invalid;
    }
    char port[8];
    snprintf(port, sizeof(port), "%u", static_cast<unsigned>(settings.port));
    char interval[8];
    snprintf(interval, sizeof(interval), "%u", static_cast<unsigned>(settings.publish_interval_s));
    const bool ok = save_field(store, key::kMqttHost, settings.host) &&
                    store.set(key::kMqttPort, port).has_value() &&
                    save_field(store, key::kMqttUser, settings.username) &&
                    save_field(store, key::kMqttPassword, settings.password) &&
                    save_field(store, key::kMqttBaseTopic, settings.base_topic) &&
                    store.set(key::kHaDiscovery, settings.ha_discovery ? "1" : "0").has_value() &&
                    store.set(key::kStateMessage, settings.state_message ? "1" : "0").has_value() &&
                    save_field(store, key::kHaPrefix, settings.ha_prefix) &&
                    store.set(key::kMqttInterval, interval).has_value() && store.commit().has_value();
    return ok ? std::nullopt : std::optional<SaveError>{SaveError::StoreFailed};
}

std::optional<SaveError> save_net(KvStore &store, const net::NetSettings &settings)
{
    if (net::validate(settings)) {
        return SaveError::Invalid;
    }
    const bool ok = save_field(store, key::kWifiSsid, settings.ssid) &&
                    save_field(store, key::kWifiPassword, settings.password) &&
                    save_field(store, key::kWifiCountry, settings.country) &&
                    save_field(store, key::kSntpServer, settings.sntp_server) &&
                    save_field(store, key::kTimezone, settings.timezone) &&
                    store.set(key::kWifiPowerSave, net::power_save_name(settings.power_save)).has_value() &&
                    store.commit().has_value();
    return ok ? std::nullopt : std::optional<SaveError>{SaveError::StoreFailed};
}

std::optional<SaveError> save_device(KvStore &store, const DeviceSettings &settings)
{
    if (validate(settings)) {
        return SaveError::Invalid;
    }
    char refresh[8];
    snprintf(refresh, sizeof(refresh), "%u", static_cast<unsigned>(settings.display_refresh_s));
    char limit[8];
    snprintf(limit, sizeof(limit), "%u", static_cast<unsigned>(settings.input_limit_ma));
    // Each field is in flash at once. Two of them decide what the unit may draw: without a radar it may run on
    // 1.5 A, with the USB-A charger ticked on one that offers nothing. What is withdrawn goes first and what is
    // granted last, so a loss of power in between never leaves a mixture that allows more than the old or the
    // new settings (finding F505).
    const auto save_power = [&](bool grants) {
        return (settings.radar_installed == grants ||
                store.set(key::kRadarInstalled, settings.radar_installed ? "1" : "0").has_value()) &&
               (settings.dedicated_usb_a != grants ||
                store.set(key::kDedicatedUsbA, settings.dedicated_usb_a ? "1" : "0").has_value());
    };
    const bool ok = save_power(false) && save_field(store, key::kDeviceName, settings.name) &&
                    store.set(key::kInputLimit, limit).has_value() &&
                    store.set(key::kStatusLed, settings.status_led ? "1" : "0").has_value() &&
                    store.set(key::kTagScan, settings.tag_scan ? "1" : "0").has_value() &&
                    store.set(key::kMqttConfig, settings.mqtt_config ? "1" : "0").has_value() &&
                    store.set(key::kDisplayRefresh, refresh).has_value() && save_power(true) &&
                    store.commit().has_value();
    return ok ? std::nullopt : std::optional<SaveError>{SaveError::StoreFailed};
}

std::expected<bool, KvError> load_panel_remembered(KvStore &store)
{
    std::array<char, 2> buffer{};
    const auto r = store.get(key::kPanelRemembered, buffer);
    if (r) {
        return std::string_view(buffer.data(), *r) == "1";
    }
    if (r.error() == KvError::NotFound) {
        return false;
    }
    return std::unexpected(r.error());
}

std::optional<SaveError> save_panel_remembered(KvStore &store, bool remembered)
{
    const bool ok = store.set(key::kPanelRemembered, remembered ? "1" : "0").has_value() && store.commit().has_value();
    return ok ? std::nullopt : std::optional<SaveError>{SaveError::StoreFailed};
}

}  // namespace settings
