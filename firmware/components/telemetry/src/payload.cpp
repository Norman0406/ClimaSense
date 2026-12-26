#include "telemetry/payload.h"

#include <array>
#include <cstdio>

namespace telemetry {

namespace {

// Which board carries a value: every board, or only one with the light sensor or the microphone
// (revision 2.0, board::parts()).
enum class Part : uint8_t { All, Light, Mic };

struct ValueInfo {
    const char *field;         // key in the state or diagnostic JSON
    const char *name;          // shown in Home Assistant
    const char *unit;          // nullptr: none
    const char *device_class;  // nullptr: none
    bool diagnostic;
    bool enabled = true;  // false: Home Assistant creates the entity switched off
    Part part = Part::All;
    bool counter = false;  // counts up since start: Home Assistant's state class total_increasing
};

// The values Home Assistant is told about: first the state message's (the room's values, read from
// the state topic), then the diagnostic message's (read from the diagnostic topic), each in its
// message's order. The diagnostic message names every reading after the sensor that took it, with
// no generic field (decided 2026-12-12): its readings are for looking into the board, so they are
// diagnostic and switched off, and the device page shows one temperature. Home Assistant's
// sound_pressure class takes "dB" or "dBA"; the levels are A-weighted, so "dBA". The IR values have
// no class: Home Assistant has none for them.
constexpr std::array<ValueInfo, 51> kValues{{
    // The state message.
    {"temperature_c", "Temperature", "°C", "temperature", false},
    {"humidity_pct", "Humidity", "%", "humidity", false},
    {"pressure_hpa", "Pressure", "hPa", "atmospheric_pressure", false},
    {"co2_ppm", "CO2", "ppm", "carbon_dioxide", false},
    {"co2_age_s", "CO2 age", "s", "duration", true},
    {"voc_index", "VOC index", nullptr, nullptr, false},  // Home Assistant has no class for an index
    {"nox_index", "NOx index", nullptr, nullptr, false},
    {"illuminance_lx", "Illuminance", "lx", "illuminance", false, true, Part::Light},
    {"ir_ratio", "IR to visible light", nullptr, nullptr, false, true, Part::Light},
    {"sound_leq_dba", "Sound level", "dBA", "sound_pressure", false, true, Part::Mic},
    {"sound_max_dba", "Sound level maximum", "dBA", "sound_pressure", false, true, Part::Mic},
    // The diagnostic message: each sensor's readings.
    {"sht45_temperature_c", "SHT45 temperature", "°C", "temperature", true, false},
    {"sht45_humidity_pct", "SHT45 humidity", "%", "humidity", true, false},
    {"sht45_samples", "SHT45 samples", nullptr, nullptr, true, false},
    {"sht45_failures_last_60", "SHT45 failures in last 60 attempts", nullptr, nullptr, true, false},
    {"scd41_co2_ppm", "SCD41 CO2", "ppm", "carbon_dioxide", true, false},
    {"scd41_age_s", "SCD41 reading age", "s", "duration", true, false},
    {"scd41_temperature_c", "SCD41 temperature", "°C", "temperature", true, false},
    {"scd41_humidity_pct", "SCD41 humidity", "%", "humidity", true, false},
    {"scd41_samples", "SCD41 samples", nullptr, nullptr, true, false},
    {"sgp41_voc_index", "SGP41 VOC index", nullptr, nullptr, true, false},
    {"sgp41_nox_index", "SGP41 NOx index", nullptr, nullptr, true, false},
    {"sgp41_voc_raw", "SGP41 VOC raw signal", nullptr, nullptr, true, false},
    {"sgp41_nox_raw", "SGP41 NOx raw signal", nullptr, nullptr, true, false},
    {"bmp58x_pressure_hpa", "BMP58x pressure", "hPa", "atmospheric_pressure", true, false},
    {"bmp58x_temperature_c", "BMP58x temperature", "°C", "temperature", true, false},
    {"bmp58x_samples", "BMP58x samples", nullptr, nullptr, true, false},
    {"veml6031_illuminance_lx", "VEML6031X00 illuminance", "lx", "illuminance", true, false, Part::Light},
    {"veml6031_ir_ratio", "VEML6031X00 IR to visible light", nullptr, nullptr, true, false, Part::Light},
    {"veml6031_ir_counts", "VEML6031X00 IR counts", nullptr, nullptr, true, false, Part::Light},
    {"veml6031_samples", "VEML6031X00 samples", nullptr, nullptr, true, false, Part::Light},
    {"ics43434_leq_dba", "ICS-43434 sound level", "dBA", "sound_pressure", true, false, Part::Mic},
    {"ics43434_max_dba", "ICS-43434 sound level maximum", "dBA", "sound_pressure", true, false, Part::Mic},
    {"chip_temperature_c", "ESP32 temperature", "°C", "temperature", true, false},
    {"sht45_failures_total", "SHT45 failed readings", nullptr, nullptr, true, false, Part::All, true},
    {"scd41_failures_total", "SCD41 failed readings", nullptr, nullptr, true, false, Part::All, true},
    {"sgp41_failures_total", "SGP41 failed readings", nullptr, nullptr, true, false, Part::All, true},
    {"sgp41_uncompensated_total", "SGP41 uncompensated readings", nullptr, nullptr, true, false, Part::All, true},
    {"sgp41_sht45_fallback_total", "SGP41 readings after SHT45 failure", nullptr, nullptr, true, false, Part::All, true},
    {"bmp58x_failures_total", "BMP58x failed readings", nullptr, nullptr, true, false, Part::All, true},
    {"veml6031_failures_total", "VEML6031X00 failed readings", nullptr, nullptr, true, false, Part::Light, true},
    {"rail_recoveries_total", "Sensor rail recoveries", nullptr, nullptr, true, false, Part::All, true},
    {"wifi_disconnects_total", "Wi-Fi connections lost", nullptr, nullptr, true, false, Part::All, true},
    {"mqtt_disconnects_total", "Broker connections lost", nullptr, nullptr, true, false, Part::All, true},
    {"rssi_dbm", "Wi-Fi signal", "dBm", "signal_strength", true},
    {"uptime_s", "Uptime", "s", "duration", true},
    {"heap_free_bytes", "Free memory", "B", "data_size", true, false},
    {"heap_min_free_bytes", "Least free memory", "B", "data_size", true, false},
    {"heap_largest_block_bytes", "Largest free memory block", "B", "data_size", true, false},
    {"cpu_load_pct", "CPU load", "%", nullptr, true, false},  // Home Assistant has no class for a load
    {"stack_min_free_bytes", "Least free task stack", "B", "data_size", true, false},
}};

// One entry per sensor: its state as text (SensorStatus, sensors::state_name()). Home Assistant
// shows them as diagnostic enum sensors, switched on: they are the reason to look at a board.
struct SensorCheck {
    const char *field;
    const char *name;
    Part part = Part::All;
};
constexpr std::array<SensorCheck, 6> kSensorChecks{{
    {"sht45_state", "SHT45"},
    {"scd41_state", "SCD41"},
    {"sgp41_state", "SGP41"},
    {"bmp58x_state", "BMP58x"},
    {"veml6031_state", "VEML6031X00", Part::Light},
    {"ics43434_state", "ICS-43434", Part::Mic},
}};

// Fields announced under another name before: their old discovery topics are cleared, so Home
// Assistant drops the old entities (the BMP58x's were named bmp580_* until 2026-12-08; the SGP41's
// raw signals voc_raw and nox_raw until 2026-12-12. ir_counts, renamed the same day, was only ever
// announced by revision 2.0 boards, none of which has run).
constexpr std::array<const char *, 5> kRenamedFields{"bmp580_temperature_c", "bmp580_samples", "bmp580_state",
                                                     "voc_raw", "nox_raw"};

bool in_state_message(std::string_view field)
{
    for (const std::string_view f : kStateFields) {
        if (f == field) {
            return true;
        }
    }
    return false;
}

bool on_board(Part part, const DiscoveryInfo &info)
{
    switch (part) {
    case Part::All:   return true;
    case Part::Light: return info.light_sensor;
    case Part::Mic:   return info.microphone;
    }
    return true;
}
constexpr std::array<sensors::SensorState, 5> kStates{sensors::SensorState::Unknown, sensors::SensorState::Ok,
                                                      sensors::SensorState::Retrying, sensors::SensorState::Failed,
                                                      sensors::SensorState::Off};

void add_number(std::string &out, std::string_view key, const std::string &value)
{
    out += ",\"";
    out += key;
    out += "\":";
    out += value;
}

void add_string(std::string &out, const char *key, std::string_view value, bool first = false)
{
    if (!first) {
        out += ',';
    }
    out += '"';
    out += key;
    out += "\":\"";
    out += json_escape(value);
    out += '"';
}

}  // namespace

std::string state_topic(std::string_view base_topic, std::string_view device_id)
{
    return std::string(base_topic) + "/" + std::string(device_id) + "/state";
}

std::string diag_topic(std::string_view base_topic, std::string_view device_id)
{
    return std::string(base_topic) + "/" + std::string(device_id) + "/diag";
}

std::string status_topic(std::string_view base_topic, std::string_view device_id)
{
    return std::string(base_topic) + "/" + std::string(device_id) + "/status";
}

std::string ha_status_topic(std::string_view prefix) { return std::string(prefix) + "/status"; }

std::string boot_topic(std::string_view base_topic, std::string_view device_id)
{
    return std::string(base_topic) + "/" + std::string(device_id) + "/boot";
}

std::string log_topic(std::string_view base_topic, std::string_view device_id)
{
    return std::string(base_topic) + "/" + std::string(device_id) + "/log";
}

std::string log_level_topic(std::string_view base_topic, std::string_view device_id)
{
    return std::string(base_topic) + "/" + std::string(device_id) + "/set/log_level";
}

std::string update_topic(std::string_view base_topic, std::string_view device_id)
{
    return std::string(base_topic) + "/" + std::string(device_id) + "/set/ota";
}

std::string update_status_topic(std::string_view base_topic, std::string_view device_id)
{
    return std::string(base_topic) + "/" + std::string(device_id) + "/ota";
}

std::string config_topic(std::string_view base_topic, std::string_view device_id)
{
    return std::string(base_topic) + "/" + std::string(device_id) + "/config";
}

std::string config_set_topic(std::string_view base_topic, std::string_view device_id)
{
    return std::string(base_topic) + "/" + std::string(device_id) + "/set/config";
}

std::string config_result_topic(std::string_view base_topic, std::string_view device_id)
{
    return std::string(base_topic) + "/" + std::string(device_id) + "/config/result";
}

std::string rails_set_topic(std::string_view base_topic, std::string_view device_id)
{
    return std::string(base_topic) + "/" + std::string(device_id) + "/set/rails";
}

std::string rails_topic(std::string_view base_topic, std::string_view device_id)
{
    return std::string(base_topic) + "/" + std::string(device_id) + "/rails";
}

std::string led_set_topic(std::string_view base_topic, std::string_view device_id)
{
    return std::string(base_topic) + "/" + std::string(device_id) + "/set/led";
}

std::string led_topic(std::string_view base_topic, std::string_view device_id)
{
    return std::string(base_topic) + "/" + std::string(device_id) + "/led";
}

std::string sanitize_utf8(std::string_view text)
{
    std::string out;
    out.reserve(text.size());
    std::size_t i = 0;
    while (i < text.size()) {
        const auto c = static_cast<unsigned char>(text[i]);
        std::size_t extra = 0;
        uint32_t code = 0;
        if (c < 0x80) {
            out.push_back(text[i++]);
            continue;
        } else if ((c & 0xE0) == 0xC0) {
            extra = 1;
            code = c & 0x1F;
        } else if ((c & 0xF0) == 0xE0) {
            extra = 2;
            code = c & 0x0F;
        } else if ((c & 0xF8) == 0xF0) {
            extra = 3;
            code = c & 0x07;
        } else {
            out.push_back('?');
            ++i;
            continue;
        }
        bool ok = i + extra < text.size();
        for (std::size_t k = 1; ok && k <= extra; ++k) {
            const auto cc = static_cast<unsigned char>(text[i + k]);
            ok = (cc & 0xC0) == 0x80;
            code = (code << 6) | (cc & 0x3F);
        }
        static constexpr uint32_t kMin[] = {0, 0x80, 0x800, 0x10000};
        ok = ok && code >= kMin[extra] && code <= 0x10FFFF && !(code >= 0xD800 && code <= 0xDFFF);
        if (ok) {
            out.append(text.substr(i, extra + 1));
            i += extra + 1;
        } else {
            out.push_back('?');
            ++i;  // resynchronise on the next byte
        }
    }
    return out;
}

std::string json_escape(std::string_view text)
{
    std::string out;
    out.reserve(text.size());
    for (const char ch : text) {
        const auto c = static_cast<unsigned char>(ch);
        switch (ch) {
        case '"':  out += "\\\""; break;
        case '\\': out += "\\\\"; break;
        case '\n': out += "\\n"; break;
        case '\r': out += "\\r"; break;
        case '\t': out += "\\t"; break;
        default:
            if (c < 0x20) {
                char buf[8];
                snprintf(buf, sizeof(buf), "\\u%04x", c);
                out += buf;
            } else {
                out.push_back(ch);
            }
        }
    }
    return out;
}

std::string fixed(int64_t value, int64_t scale, int decimals)
{
    int64_t factor = 1;
    for (int i = 0; i < decimals; ++i) {
        factor *= 10;
    }
    // value * factor / scale, rounded half away from zero.
    const int64_t numerator = value * factor;
    const int64_t half = scale / 2;
    const int64_t scaled = numerator >= 0 ? (numerator + half) / scale : (numerator - half) / scale;

    const int64_t magnitude = scaled < 0 ? -scaled : scaled;
    std::string out = scaled < 0 ? "-" : "";
    out += std::to_string(magnitude / factor);
    if (decimals > 0) {
        std::string fraction = std::to_string(magnitude % factor);
        out += '.';
        out.append(static_cast<std::size_t>(decimals) - fraction.size(), '0');
        out += fraction;
    }
    return out;
}

std::string rfc3339_offset(std::string_view time_with_z)
{
    std::string out(time_with_z);
    // ...+0100 -> ...+01:00
    if (out.size() >= 5) {
        const char sign = out[out.size() - 5];
        if (sign == '+' || sign == '-') {
            out.insert(out.size() - 2, ":");
        }
    }
    return out;
}

namespace {

// id, name and time: the start of both messages. Leaves the object open.
std::string message_head(const StateMeta &meta)
{
    std::string out = "{";
    add_string(out, "id", meta.device_id, true);
    add_string(out, "name", meta.name);
    if (!meta.time.empty()) {
        add_string(out, "time", meta.time);
    }
    return out;
}

}  // namespace

std::string state_json(const sensors::SensorSnapshot &s, const StateMeta &meta)
{
    std::string out = message_head(meta);
    if (s.temperature_mc) add_number(out, "temperature_c", fixed(*s.temperature_mc, 1000, 3));
    if (s.humidity_mpercent) add_number(out, "humidity_pct", fixed(*s.humidity_mpercent, 1000, 3));
    if (s.pressure_milli_pa) add_number(out, "pressure_hpa", fixed(*s.pressure_milli_pa, 100'000, 3));
    if (s.co2_ppm) add_number(out, "co2_ppm", std::to_string(*s.co2_ppm));
    if (s.co2_age_s) add_number(out, "co2_age_s", std::to_string(*s.co2_age_s));
    if (s.voc_index) add_number(out, "voc_index", std::to_string(*s.voc_index));
    if (s.nox_index) add_number(out, "nox_index", std::to_string(*s.nox_index));
    if (s.illuminance_mlx) add_number(out, "illuminance_lx", fixed(*s.illuminance_mlx, 1000, 3));
    if (s.ir_ratio_milli) add_number(out, "ir_ratio", fixed(*s.ir_ratio_milli, 1000, 3));
    if (s.sound_leq_mdb) add_number(out, "sound_leq_dba", fixed(*s.sound_leq_mdb, 1000, 1));
    if (s.sound_max_mdb) add_number(out, "sound_max_dba", fixed(*s.sound_max_mdb, 1000, 1));
    out += '}';
    return out;
}

std::string diag_json(const sensors::SensorSnapshot &s, const StateMeta &meta)
{
    std::string out = message_head(meta);
    // Each sensor's readings under its own name, grouped by sensor. The sample counts are always
    // sent: 0 is the news here. The light sensor's only on a board with the part (a status).
    if (s.temperature_mc) add_number(out, "sht45_temperature_c", fixed(*s.temperature_mc, 1000, 3));
    if (s.humidity_mpercent) add_number(out, "sht45_humidity_pct", fixed(*s.humidity_mpercent, 1000, 3));
    add_number(out, "sht45_samples", std::to_string(s.sht45_samples));
    add_number(out, "sht45_failures_last_60", std::to_string(s.sht45_failures_last_60));
    if (s.co2_ppm) add_number(out, "scd41_co2_ppm", std::to_string(*s.co2_ppm));
    if (s.co2_age_s) add_number(out, "scd41_age_s", std::to_string(*s.co2_age_s));
    if (s.scd41_temperature_mc) add_number(out, "scd41_temperature_c", fixed(*s.scd41_temperature_mc, 1000, 3));
    if (s.scd41_humidity_mpercent) add_number(out, "scd41_humidity_pct", fixed(*s.scd41_humidity_mpercent, 1000, 3));
    add_number(out, "scd41_samples", std::to_string(s.scd41_samples));
    if (s.voc_index) add_number(out, "sgp41_voc_index", std::to_string(*s.voc_index));
    if (s.nox_index) add_number(out, "sgp41_nox_index", std::to_string(*s.nox_index));
    if (s.voc_raw) add_number(out, "sgp41_voc_raw", std::to_string(*s.voc_raw));
    if (s.nox_raw) add_number(out, "sgp41_nox_raw", std::to_string(*s.nox_raw));
    if (s.pressure_milli_pa) add_number(out, "bmp58x_pressure_hpa", fixed(*s.pressure_milli_pa, 100'000, 3));
    if (s.bmp58x_temperature_mc) add_number(out, "bmp58x_temperature_c", fixed(*s.bmp58x_temperature_mc, 1000, 3));
    add_number(out, "bmp58x_samples", std::to_string(s.bmp58x_samples));
    if (s.illuminance_mlx) add_number(out, "veml6031_illuminance_lx", fixed(*s.illuminance_mlx, 1000, 3));
    if (s.ir_ratio_milli) add_number(out, "veml6031_ir_ratio", fixed(*s.ir_ratio_milli, 1000, 3));
    if (s.ir_mcounts) add_number(out, "veml6031_ir_counts", fixed(*s.ir_mcounts, 1000, 2));
    if (s.status.veml6031) add_number(out, "veml6031_samples", std::to_string(s.veml6031_samples));
    if (s.sound_leq_mdb) add_number(out, "ics43434_leq_dba", fixed(*s.sound_leq_mdb, 1000, 1));
    if (s.sound_max_mdb) add_number(out, "ics43434_max_dba", fixed(*s.sound_max_mdb, 1000, 1));
    if (s.chip_temperature_mc) add_number(out, "chip_temperature_c", fixed(*s.chip_temperature_mc, 1000, 3));
    add_string(out, "sht45_state", sensors::state_name(s.status.sht45));
    add_string(out, "scd41_state", sensors::state_name(s.status.scd41));
    add_string(out, "sgp41_state", sensors::state_name(s.status.sgp41));
    add_string(out, "bmp58x_state", sensors::state_name(s.status.bmp58x));
    // Only on a board with the part (an empty status).
    if (s.status.veml6031) add_string(out, "veml6031_state", sensors::state_name(*s.status.veml6031));
    if (s.status.ics43434) add_string(out, "ics43434_state", sensors::state_name(*s.status.ics43434));
    // Counted since start, always sent: they only ever grow, and 0 is the good news.
    add_number(out, "sht45_failures_total", std::to_string(s.counters.sht45_failures));
    add_number(out, "scd41_failures_total", std::to_string(s.counters.scd41_failures));
    add_number(out, "sgp41_failures_total", std::to_string(s.counters.sgp41_failures));
    add_number(out, "sgp41_uncompensated_total", std::to_string(s.sgp41_uncompensated_total));
    add_number(out, "sgp41_sht45_fallback_total", std::to_string(s.sgp41_sht45_fallback_total));
    add_number(out, "bmp58x_failures_total", std::to_string(s.counters.bmp58x_failures));
    if (s.status.veml6031) add_number(out, "veml6031_failures_total", std::to_string(s.counters.veml6031_failures));
    add_number(out, "rail_recoveries_total", std::to_string(s.counters.rail_recoveries));
    add_number(out, "wifi_disconnects_total", std::to_string(meta.wifi_disconnects));
    add_number(out, "mqtt_disconnects_total", std::to_string(meta.mqtt_disconnects));
    if (meta.rssi_dbm) add_number(out, "rssi_dbm", std::to_string(*meta.rssi_dbm));
    add_number(out, "uptime_s", std::to_string(meta.uptime_s));
    const auto add_cc = [&](const std::string &prefix, const board::CcRange &r) {
        if (!r.polls && !r.errors) return;
        add_number(out, prefix + "_polls", std::to_string(r.polls));
        add_number(out, prefix + "_errors", std::to_string(r.errors));
        add_number(out, prefix + "_ambiguous", std::to_string(r.ambiguous));
        if (r.polls) {
            add_number(out, prefix + "_min_mv", std::to_string(r.min_mv));
            add_number(out, prefix + "_max_mv", std::to_string(r.max_mv));
        }
    };
    add_cc("cc_startup", meta.cc.startup);
    add_cc("cc_wifi", meta.cc.wifi);
    if (meta.cc.longest_gap_ms > 0) {
        add_number(out, "cc_longest_gap_ms", std::to_string(meta.cc.longest_gap_ms));
    }
    if (!meta.sensor_latch.empty()) {
        add_string(out, "sensor_supply_latch", meta.sensor_latch);
    }
    if (meta.input_current) {
        add_number(out, "input_current_min_ma", std::to_string(meta.input_current->min_ma));
        add_number(out, "input_current_avg_ma", std::to_string(meta.input_current->avg_ma));
        add_number(out, "input_current_max_ma", std::to_string(meta.input_current->max_ma));
    }
    if (meta.input_current_highest_ma) {
        add_number(out, "input_current_highest_ma", std::to_string(*meta.input_current_highest_ma));
    }
    if (!meta.input_current_check.empty()) {
        add_string(out, "input_current_check", meta.input_current_check);
    }
    if (!meta.display_fault.empty()) {
        add_string(out, "display_fault", meta.display_fault);
    }
    if (!meta.loads_left_out.empty()) {
        add_string(out, "loads_left_out", meta.loads_left_out);
    }
    if (meta.supply_sag_permille) {
        add_number(out, "supply_sag_pct", fixed(*meta.supply_sag_permille, 10, 1));
    }
    if (meta.panel_remembered) {
        add_number(out, "panel_remembered", *meta.panel_remembered ? "1" : "0");
    }
    if (meta.radar_reading != nullptr) {
        const radar::Reading &reading = *meta.radar_reading;
        const radar::Report &r = reading.report;
        add_string(out, "radar_module", radar::to_string(reading.module));
        add_string(out, "radar_state", radar::to_string(reading.state));
        if (r.presence) add_number(out, "radar_presence", *r.presence ? "1" : "0");
        if (r.moving) add_number(out, "radar_moving", *r.moving ? "1" : "0");
        if (r.still) add_number(out, "radar_still", *r.still ? "1" : "0");
        if (r.distance_cm) add_number(out, "radar_distance_cm", std::to_string(*r.distance_cm));
        if (r.moving_energy) add_number(out, "radar_moving_energy", std::to_string(*r.moving_energy));
        if (r.still_energy) add_number(out, "radar_still_energy", std::to_string(*r.still_energy));
        add_number(out, "radar_reports_total", std::to_string(reading.reports));
        if (reading.bluetooth_off) add_number(out, "radar_bluetooth_off", *reading.bluetooth_off ? "1" : "0");
    }
    if (meta.system != nullptr) {
        const diagnostics::SystemStats &sys = *meta.system;
        add_number(out, "heap_free_bytes", std::to_string(sys.heap_free_bytes));
        add_number(out, "heap_min_free_bytes", std::to_string(sys.heap_min_free_bytes));
        add_number(out, "heap_largest_block_bytes", std::to_string(sys.heap_largest_block_bytes));
        if (sys.cpu_load_permille) add_number(out, "cpu_load_pct", fixed(*sys.cpu_load_permille, 10, 1));
        if (const auto least = sys.stack_min_free_bytes()) {
            add_number(out, "stack_min_free_bytes", std::to_string(*least));
        }
        // One field per task: the names are already those of a key (task_field_name).
        for (std::size_t i = 0; i < sys.task_count; ++i) {
            const std::string key = "stack_free_" + std::string(sys.tasks[i].name_view()) + "_bytes";
            add_number(out, key.c_str(), std::to_string(sys.tasks[i].free_bytes));
        }
    }
    out += '}';
    return out;
}

std::string presence_topic(std::string_view base_topic, std::string_view device_id)
{
    return std::string(base_topic) + "/" + std::string(device_id) + "/presence";
}

std::string presence_json(const radar::Reading &reading, std::string_view device_id, std::string_view time)
{
    std::string out = "{";
    add_string(out, "id", device_id, true);
    if (!time.empty()) {
        add_string(out, "time", time);
    }
    add_string(out, "state", radar::to_string(reading.state));
    const radar::Report &r = reading.report;
    if (r.presence) add_number(out, "presence", *r.presence ? "1" : "0");
    if (r.moving) add_number(out, "moving", *r.moving ? "1" : "0");
    if (r.still) add_number(out, "still", *r.still ? "1" : "0");
    if (r.distance_cm) add_number(out, "distance_cm", std::to_string(*r.distance_cm));
    out += '}';
    return out;
}

std::string ble_topic(std::string_view base_topic, std::string_view device_id)
{
    return std::string(base_topic) + "/" + std::string(device_id) + "/ble";
}

std::string ble_json(const ble::Report &report, const BleMeta &meta)
{
    static constexpr char kHex[] = "0123456789abcdef";
    const auto add_hex = [](std::string &out, std::span<const uint8_t> bytes) {
        for (const uint8_t b : bytes) {
            out += kHex[b >> 4];
            out += kHex[b & 0x0F];
        }
    };
    std::string out = "{";
    out.reserve(160 + report.count * 112);
    add_string(out, "id", meta.device_id, true);
    if (!meta.time.empty()) {
        add_string(out, "time", meta.time);
    }
    add_number(out, "window_s", std::to_string(report.window_s));
    if (report.dropped > 0) {
        add_number(out, "dropped", std::to_string(report.dropped));
    }
    out += ",\"fhn\":[";
    for (std::size_t i = 0; i < report.count; ++i) {
        const ble::Sighting &s = report.heard[i];
        out += i == 0 ? "{\"eid\":\"" : ",{\"eid\":\"";
        add_hex(out, s.eid_bytes());
        out += '"';
        add_number(out, "type", std::to_string(s.type));
        if (s.flags) {
            out += ",\"flags\":\"";
            add_hex(out, std::span<const uint8_t>(&*s.flags, 1));
            out += '"';
        }
        if (s.rssi != ble::kRssiUnknown) {
            add_number(out, "rssi", std::to_string(s.rssi));
        }
        add_number(out, "count", std::to_string(s.count));
        add_number(out, "age_s", std::to_string(meta.now_s - s.last_s));
        out += '}';
    }
    out += "]}";
    return out;
}

namespace {

std::string hex32(uint32_t value)
{
    char text[11];
    snprintf(text, sizeof(text), "0x%08lx", static_cast<unsigned long>(value));
    return text;
}

}  // namespace

std::string boot_json_confirmed(std::string_view boot_json)
{
    constexpr std::string_view kField = ",\"on_trial\":true";
    std::string out(boot_json);
    if (const std::size_t at = out.find(kField); at != std::string::npos) {
        out.erase(at, kField.size());
    }
    return out;
}

std::string boot_json(const BootInfo &info)
{
    std::string out = "{";
    add_string(out, "id", info.device_id, true);
    add_string(out, "name", info.name);
    add_string(out, "firmware", info.firmware_version);
    if (!info.board_revision.empty()) {
        add_string(out, "board", info.board_revision);
    }
    add_string(out, "build", info.build_id);
    add_string(out, "reset_reason", info.reset_reason);
    if (!info.usb_source.empty()) {
        add_string(out, "usb_source", info.usb_source);
        add_string(out, "power_mode", info.power_mode);
        if (!info.previous_cc_withdrawal.empty()) {
            add_string(out, "previous_cc_withdrawal", info.previous_cc_withdrawal);
        }
    }
    if (info.failed_starts > 0) {
        add_number(out, "failed_starts", std::to_string(info.failed_starts));
    }
    if (!info.sensor_latch.empty()) {
        add_string(out, "sensor_supply_latch", info.sensor_latch);
    }
    if (info.cut_off.state != board::CutState::None) {
        const board::CutOffRecord &cut = info.cut_off;
        out += ",\"cut_off\":{\"reason\":\"";
        out += board::to_string(cut.reason);
        out += "\"";
        add_number(out, "current_ma", std::to_string(cut.mean_ma));
        add_number(out, "limit_ma", std::to_string(cut.limit_ma));
        add_number(out, "in_a_row", std::to_string(cut.tries));
        if (cut.time_s > 0) {
            add_number(out, "time", std::to_string(cut.time_s));
        }
        // Whether U15 opened and stayed open, as far as the firmware can tell.
        out += ",\"input_switch\":\"";
        out += cut.failed == board::CutOffRecord::kCameBack ? "came_back"
               : cut.failed != 0                            ? "did_not_open"
               : cut.held != 0                              ? "stayed_off"
                                                            : "unknown";
        out += "\",\"loads\":\"";
        out += cut.holds_loads() ? "held_off" : "released";
        out += "\"}";
    }
    if (info.on_trial) {
        out += ",\"on_trial\":true";
    }
    if (info.crash) {
        const CrashInfo &c = *info.crash;
        out += ",\"crash\":{";
        add_string(out, "reason", sanitize_utf8(c.reason), true);
        add_string(out, "task", sanitize_utf8(c.task));
        add_string(out, "pc", hex32(c.pc));
        add_string(out, "mcause", hex32(c.mcause));
        add_string(out, "mtval", hex32(c.mtval));
        add_string(out, "ra", hex32(c.ra));
        add_string(out, "sp", hex32(c.sp));
        add_string(out, "build", sanitize_utf8(c.build));
        out += c.this_build ? ",\"this_build\":true" : ",\"this_build\":false";
        out += c.from_this_reset ? ",\"from_this_reset\":true" : ",\"from_this_reset\":false";
        out += '}';
    }
    if (!info.previous_log.empty()) {
        add_string(out, "previous_log", sanitize_utf8(info.previous_log));
    }
    out += '}';
    return out;
}

std::string log_json(std::string_view line)
{
    const auto parsed = diagnostics::parse_log_line(line);
    std::string out = "{";
    if (!parsed) {
        std::string_view text = line;
        while (!text.empty() && (text.back() == '\n' || text.back() == '\r')) {
            text.remove_suffix(1);
        }
        add_string(out, "msg", sanitize_utf8(text), true);
        out += '}';
        return out;
    }
    const char level[2] = {diagnostics::level_letter(parsed->level), '\0'};
    add_string(out, "level", level, true);
    add_string(out, "tag", sanitize_utf8(parsed->tag));
    add_number(out, "t_ms", std::to_string(parsed->time_ms));
    add_string(out, "msg", sanitize_utf8(parsed->message));
    out += '}';
    return out;
}

std::string dropped_log_json(uint32_t rate_limited, uint32_t queue_full)
{
    const uint64_t total = static_cast<uint64_t>(rate_limited) + queue_full;
    return "{\"level\":\"W\",\"tag\":\"climasense\",\"msg\":\"" + std::to_string(total) + " log line(s) not sent: " +
           std::to_string(rate_limited) + " over the rate limit, " + std::to_string(queue_full) +
           " with the queue full\",\"dropped\":" + std::to_string(total) +
           ",\"rate_limited\":" + std::to_string(rate_limited) + ",\"queue_full\":" + std::to_string(queue_full) + "}";
}

std::vector<Message> discovery_messages(const DiscoveryInfo &info)
{
    const std::string id(info.device_id);
    const std::string state = state_topic(info.base_topic, info.device_id);
    const std::string diag = diag_topic(info.base_topic, info.device_id);
    const std::string status = status_topic(info.base_topic, info.device_id);

    std::string device = "\"device\":{\"identifiers\":[\"" + json_escape(id) + "\"],\"name\":\"" +
                         json_escape(info.device_name) + "\",\"manufacturer\":\"ClimaSense\",\"model\":\"ClimaSense\"," +
                         (info.hardware_version.empty()
                              ? std::string()
                              : "\"hw_version\":\"" + json_escape(info.hardware_version) + "\",") +
                         "\"sw_version\":\"" + json_escape(info.firmware_version) + "\"}";

    std::vector<Message> messages;
    for (const ValueInfo &v : kValues) {
        if (!on_board(v.part, info)) {
            continue;
        }
        std::string p = "{";
        p += "\"name\":\"" + std::string(v.name) + "\"";
        p += ",\"unique_id\":\"" + json_escape(id) + "_" + v.field + "\"";
        p += ",\"state_topic\":\"" + json_escape(in_state_message(v.field) ? state : diag) + "\"";
        p += ",\"value_template\":\"{{ value_json." + std::string(v.field) + " }}\"";
        if (v.unit != nullptr) p += ",\"unit_of_measurement\":\"" + std::string(v.unit) + "\"";
        if (v.device_class != nullptr) p += ",\"device_class\":\"" + std::string(v.device_class) + "\"";
        p += v.counter ? ",\"state_class\":\"total_increasing\"" : ",\"state_class\":\"measurement\"";
        if (v.diagnostic) p += ",\"entity_category\":\"diagnostic\"";
        if (!v.enabled) p += ",\"enabled_by_default\":false";
        p += ",\"availability_topic\":\"" + json_escape(status) + "\"";
        p += ",\"payload_available\":\"online\",\"payload_not_available\":\"offline\"";
        p += "," + device + "}";
        messages.push_back({std::string(info.prefix) + "/sensor/" + id + "/" + v.field + "/config", std::move(p)});
    }
    std::string options;
    for (const sensors::SensorState s : kStates) {
        options += std::string(options.empty() ? "" : ",") + "\"" + sensors::state_name(s) + "\"";
    }
    for (const SensorCheck &c : kSensorChecks) {
        if (!on_board(c.part, info)) {
            continue;
        }
        std::string p = "{";
        p += "\"name\":\"" + std::string(c.name) + "\"";
        p += ",\"unique_id\":\"" + json_escape(id) + "_" + c.field + "\"";
        p += ",\"state_topic\":\"" + json_escape(diag) + "\"";
        p += ",\"value_template\":\"{{ value_json." + std::string(c.field) + " }}\"";
        p += ",\"device_class\":\"enum\",\"options\":[" + options + "]";
        p += ",\"entity_category\":\"diagnostic\"";
        p += ",\"availability_topic\":\"" + json_escape(status) + "\"";
        p += ",\"payload_available\":\"online\",\"payload_not_available\":\"offline\"";
        p += "," + device + "}";
        messages.push_back({std::string(info.prefix) + "/sensor/" + id + "/" + c.field + "/config", std::move(p)});
    }
    if (info.radar_connector) {
        std::string p;
        if (info.radar_expected) {
            // "None" is Home Assistant's payload for an unknown state: no current report.
            p = "{\"name\":\"Presence\",\"unique_id\":\"" + json_escape(id) + "_presence\"";
            p += ",\"state_topic\":\"" + json_escape(presence_topic(info.base_topic, info.device_id)) + "\"";
            p += ",\"value_template\":\"{% if value_json.presence is defined %}"
                 "{{ 'ON' if value_json.presence == 1 else 'OFF' }}{% else %}None{% endif %}\"";
            p += ",\"device_class\":\"occupancy\"";
            p += ",\"availability_topic\":\"" + json_escape(status) + "\"";
            p += ",\"payload_available\":\"online\",\"payload_not_available\":\"offline\"";
            p += "," + device + "}";
        }
        messages.push_back({std::string(info.prefix) + "/binary_sensor/" + id + "/presence/config", std::move(p)});
    }
    if (info.supply_faults) {
        // Switched on by default: somebody has to be told. A field that is missing means no fault.
        struct Fault {
            const char *object;
            const char *name;
            const char *field;
        };
        for (const Fault &f : {Fault{"display_problem", "Display fault", "display_fault"},
                               Fault{"sensor_supply_problem", "Sensor supply fault", "sensor_supply_latch"},
                               Fault{"weak_supply_problem", "Charger too weak", "loads_left_out"}}) {
            const std::string value = "value_json." + std::string(f.field);
            std::string p = "{\"name\":\"" + std::string(f.name) + "\"";
            p += ",\"unique_id\":\"" + json_escape(id) + "_" + f.object + "\"";
            p += ",\"state_topic\":\"" + json_escape(diag) + "\"";
            p += ",\"value_template\":\"{{ 'ON' if " + value + " is defined else 'OFF' }}\"";
            p += ",\"json_attributes_topic\":\"" + json_escape(diag) + "\"";
            p += ",\"json_attributes_template\":\"{{ {'reason': " + value + " | default('')} | tojson }}\"";
            p += ",\"device_class\":\"problem\",\"entity_category\":\"diagnostic\"";
            p += ",\"availability_topic\":\"" + json_escape(status) + "\"";
            p += ",\"payload_available\":\"online\",\"payload_not_available\":\"offline\"";
            p += "," + device + "}";
            messages.push_back({std::string(info.prefix) + "/binary_sensor/" + id + "/" + f.object + "/config", std::move(p)});
        }
    }
    for (const char *field : kRenamedFields) {
        messages.push_back({std::string(info.prefix) + "/sensor/" + id + "/" + field + "/config", std::string()});
    }
    return messages;
}

}  // namespace telemetry
