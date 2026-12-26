// The MQTT messages: topics, the state and diagnostic JSON, Home Assistant discovery. Pure, tested on
// the PC.
//
// Two messages per interval (split on 2026-12-12), each one flat JSON object of numbers (plus id, name
// and time, and the sensor states, as strings): the shape mqtt-exporter turns into one Prometheus
// metric per field, and Home Assistant reads with a value template. A value without data is left out,
// never sent as 0.
//
// The state message (<base>/<id>/state) carries the room's values (kStateFields) and can be switched
// off (MqttSettings::state_message): temperature_c and humidity_pct (SHT45), pressure_hpa (BMP58x),
// co2_ppm and co2_age_s (SCD41), voc_index and nox_index (SGP41), and on revision 2.0 (written, not run
// on a board) illuminance_lx and ir_ratio (VEML6031X00), sound_leq_dba and sound_max_dba (ICS-43434).
// Every value is the interval's, except CO2 (measured on the SCD41's own schedule, every 30 s by
// default): the mean of the interval's readings (decided 2026-12-11), and in an interval without a
// reading the last value again, with the age of its latest reading (decided 2026-11-20).
//
// The diagnostic message (<base>/<id>/diag) is always sent, so that a board with its state message off
// can still be read. It has no generic field (decided 2026-12-12): every reading is named after the
// sensor that took it, grouped by sensor. sht45_temperature_c, sht45_humidity_pct, sht45_samples;
// scd41_co2_ppm, scd41_age_s (the age of the latest reading; the SCD41's temperature and humidity come
// with its CO2 value and share it), scd41_temperature_c, scd41_humidity_pct, scd41_samples (0: the CO2
// value is the last interval's); sgp41_voc_index, sgp41_nox_index, sgp41_voc_raw, sgp41_nox_raw (raw
// signals, already during the indices' start-up); bmp58x_pressure_hpa, bmp58x_temperature_c (its die),
// bmp58x_samples; on revision 2.0 veml6031_illuminance_lx, veml6031_ir_ratio, veml6031_ir_counts (IR at
// x1 / 100 ms), veml6031_samples, ics43434_leq_dba (LAeq over the interval), ics43434_max_dba (the
// highest 125 ms LAeq in it), only on a board with the part; then chip_temperature_c (the ESP32-C6's
// own sensor). The sample counts are always sent. Then each sensor's state, <sensor>_state.
// sht45_failures_last_60 counts failed attempts in a rolling window, even across publishes.
// sgp41_uncompensated_total counts checked raw replies with the default compensation pair.
// sgp41_sht45_fallback_total is the subset due to a failed reading of an enabled SHT45.
// Before rssi_dbm come the counters (added 2026-12-11; written, not run on a board), which count
// since start, only ever grow and are always sent: <sensor>_failures_total (failed readings of the
// SHT45, SCD41, SGP41, BMP58x and, on a board with it, VEML6031X00), rail_recoveries_total (the sensor
// rail switched off and on to recover), wifi_disconnects_total and mqtt_disconnects_total
// (connections that were up and then lost). Home Assistant gets them as diagnostic entities with the
// state class total_increasing, switched off.
// Last come the firmware's own numbers (added 2026-12-11; on both revision 1.0 boards since 0.16.0):
// heap_free_bytes, heap_min_free_bytes (the least since start), heap_largest_block_bytes,
// cpu_load_pct (since the last message; left out of the first), stack_min_free_bytes (the least any
// task's stack has had free) and one stack_free_<task>_bytes per task that exists at that moment,
// FreeRTOS's and ESP-IDF's own included (<task> as diagnostics::task_field_name writes it). Home
// Assistant gets all but the per-task ones, as diagnostic entities, switched off: the set of tasks
// changes (setup portal, update), and discovery needs a fixed list.
#pragma once

#include <array>
#include <cstdint>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

#include "ble/sightings.h"
#include "board/cc_diagnostics.h"
#include "board/input_current.h"
#include "diagnostics/log_line.h"
#include "diagnostics/system_stats.h"
#include "radar/tracker.h"
#include "sensors/snapshot.h"

namespace telemetry {

std::string state_topic(std::string_view base_topic, std::string_view device_id);   // <base>/<id>/state
std::string diag_topic(std::string_view base_topic, std::string_view device_id);    // <base>/<id>/diag
std::string status_topic(std::string_view base_topic, std::string_view device_id);  // <base>/<id>/status

std::string boot_topic(std::string_view base_topic, std::string_view device_id);       // <base>/<id>/boot
std::string log_topic(std::string_view base_topic, std::string_view device_id);        // <base>/<id>/log
std::string log_level_topic(std::string_view base_topic, std::string_view device_id);  // <base>/<id>/set/log_level
std::string update_topic(std::string_view base_topic, std::string_view device_id);     // <base>/<id>/set/ota
std::string update_status_topic(std::string_view base_topic, std::string_view device_id);  // <base>/<id>/ota
// Configuration over MQTT (settings/remote_config.h).
std::string config_topic(std::string_view base_topic, std::string_view device_id);         // <base>/<id>/config
std::string config_set_topic(std::string_view base_topic, std::string_view device_id);     // <base>/<id>/set/config
std::string config_result_topic(std::string_view base_topic, std::string_view device_id);  // <base>/<id>/config/result
// The measuring command for the rails (settings/rail_command.h) and its answer.
std::string rails_set_topic(std::string_view base_topic, std::string_view device_id);  // <base>/<id>/set/rails
std::string rails_topic(std::string_view base_topic, std::string_view device_id);      // <base>/<id>/rails
// The LED mode (settings/led_command.h) and its answer.
std::string led_set_topic(std::string_view base_topic, std::string_view device_id);  // <base>/<id>/set/led
std::string led_topic(std::string_view base_topic, std::string_view device_id);      // <base>/<id>/led

inline constexpr std::string_view kOnline = "online";
inline constexpr std::string_view kOffline = "offline";

// JSON string contents: escapes '"', '\\' and control characters; UTF-8 passes through.
std::string json_escape(std::string_view text);

// value / scale with `decimals` digits, rounded half away from zero: fixed(22415, 1000, 2) ==
// "22.42", fixed(-50, 1000, 2) == "-0.05".
std::string fixed(int64_t value, int64_t scale, int decimals);

// Valid UTF-8 for a JSON string: bytes that do not form valid UTF-8 become '?'. For log text,
// which may contain anything.
std::string sanitize_utf8(std::string_view text);

// strftime's "%z" offset "+0100" written as RFC 3339's "+01:00" at the end of a time stamp.
std::string rfc3339_offset(std::string_view time_with_z);

struct StateMeta {
    std::string_view device_id;
    std::string_view name;   // display name (the ID if none is set)
    std::string_view time;   // RFC 3339 local time; empty before the clock is set: left out
    std::optional<int> rssi_dbm;
    uint32_t uptime_s = 0;
    // Heap, task stacks and CPU load (diagnostics/system_stats.h); nullptr: their fields are left out.
    const diagnostics::SystemStats *system = nullptr;
    // Connections lost since start (net::connection_losses(), telemetry::connection_losses()).
    uint32_t wifi_disconnects = 0;
    uint32_t mqtt_disconnects = 0;
    board::CcDiagnostics cc{};
    std::string_view sensor_latch{};  // why the sensor supply is held off (board/sensor_latch.h); left out if empty
    // The board's input current (board/input_current.h): lowest, mean and highest since the last
    // message, and the highest ten-second mean since start; left out without a reading.
    std::optional<board::InputInterval> input_current{};
    std::optional<uint32_t> input_current_highest_ma{};
    std::string_view input_current_check{};  // board::input_path(); left out if empty
    std::string_view display_fault{};  // why the display was given up (display::fault()); left out if empty
    std::string_view loads_left_out{};  // on a weak USB-A charger (board::loads_left_out()); left out if empty
    std::optional<int> supply_sag_permille{};  // board::supply_sag_permille(); left out without a reading
    std::optional<bool> panel_remembered{};  // a display panel has worked on this unit; left out without display lines
    const radar::Reading *radar_reading = nullptr;  // the radar's fields; left out without (radar::reading())
};

// The fields of the state message besides id, name and time, in its order: the room's values.
inline constexpr std::array<std::string_view, 11> kStateFields{
    "temperature_c",  "humidity_pct", "pressure_hpa",  "co2_ppm",       "co2_age_s",    "voc_index",
    "nox_index",      "illuminance_lx", "ir_ratio",    "sound_leq_dba", "sound_max_dba"};

// The state message: id, name, time and the room's values (kStateFields) that have data. Uses
// meta's device_id, name and time only.
std::string state_json(const sensors::SensorSnapshot &snapshot, const StateMeta &meta);

// The diagnostic message: each sensor's readings under its own name, the states and counters, the
// connection and the firmware's numbers (the header comment above). No field of the state message.
std::string diag_json(const sensors::SensorSnapshot &snapshot, const StateMeta &meta);

// --- Radar ---------------------------------------------------------------------------------------

std::string presence_topic(std::string_view base_topic, std::string_view device_id);  // <base>/<id>/presence

// Whether somebody is there, sent at once when it changes and with every interval:
// {"id":...,"time":...,"state":"ok","presence":1,"moving":1,"still":0,"distance_cm":123}. `state` is
// radar::State's name; without a current report the fields after it are left out. `moving` and
// `still` come from the LD2412 only.
std::string presence_json(const radar::Reading &reading, std::string_view device_id, std::string_view time);

// --- Bluetooth tags ------------------------------------------------------------------------------

std::string ble_topic(std::string_view base_topic, std::string_view device_id);  // <base>/<id>/ble

struct BleMeta {
    std::string_view device_id;
    std::string_view time;  // RFC 3339 local time; empty before the clock is set: left out
    uint32_t now_s = 0;     // uptime, the clock the report's sightings were stamped with
};

// The Find Hub tags heard since the last message (ble/sightings.h), for a service that knows the
// tags' keys: {"id":...,"time":...,"window_s":60,"fhn":[{"eid":"<hex>","type":64,"flags":"<hex>",
// "rssi":-71,"count":12,"age_s":3}]}. `type` is the frame type (64 or 65), `rssi` the strongest
// in the window, `count` the frames heard, `age_s` the time since the last one; `flags` and
// `rssi` are left out when the tag or the controller gave none, "dropped" appears when frames
// found no room in the table. An empty list says the board listened and heard no tag. Its own
// topic, not part of the state message, which stays flat numbers for Prometheus.
std::string ble_json(const ble::Report &report, const BleMeta &meta);

// --- Diagnostics -------------------------------------------------------------------------------

struct CrashInfo {
    std::string_view reason;
    std::string_view task;
    uint32_t pc = 0;
    uint32_t mcause = 0;
    uint32_t mtval = 0;
    uint32_t ra = 0;
    uint32_t sp = 0;
    std::string_view build;
    bool this_build = false;
    bool from_this_reset = false;
};

struct BootInfo {
    std::string_view device_id;
    std::string_view name;
    std::string_view firmware_version;
    std::string_view board_revision;  // "1.0", "2.0", "unknown" (board/revision.h); left out if empty
    std::string_view build_id;
    std::string_view reset_reason;
    std::string_view previous_log;  // the log lines kept from before the reset; may be empty
    bool on_trial = false;          // a new firmware not yet confirmed after an update
    std::optional<CrashInfo> crash;
    std::string_view usb_source{};
    std::string_view power_mode{};
    std::string_view previous_cc_withdrawal{};
    uint32_t failed_starts = 0;  // starts in a row before this one that did not last a minute; left out if 0
    std::string_view sensor_latch{};  // why the sensor supply is held off (board/sensor_latch.h); left out if empty
    // The last time the unit switched itself off (board/input_current.h), in every report since then;
    // left out if it never did.
    board::CutOffRecord cut_off{};
};

// The boot report: published once per start (QoS 1, retained), on <base>/<id>/boot. Register
// values as hex strings ("0x4200a3c4"), the previous log as one string with \n line breaks.
std::string boot_json(const BootInfo &info);

// The same boot report once the firmware has passed its trial: without "on_trial". Every string
// value in the report is escaped, so the field's text cannot occur inside one.
std::string boot_json_confirmed(std::string_view boot_json);

// One log line as a message on <base>/<id>/log: {"level":"W","tag":...,"t_ms":...,"msg":...}.
// Text that is not an ESP-IDF log line is sent as the message alone.
std::string log_json(std::string_view line);

// The note sent when log lines were not sent: `rate_limited` were over the rate limit,
// `queue_full` found the queue full (mostly while the broker was not connected). "dropped" is
// their sum.
std::string dropped_log_json(uint32_t rate_limited, uint32_t queue_full);

// --- Home Assistant discovery ----------------------------------------------------------------

struct DiscoveryInfo {
    std::string_view prefix;      // usually "homeassistant"
    std::string_view base_topic;
    std::string_view device_id;
    std::string_view device_name;
    std::string_view firmware_version;
    std::string_view hardware_version;  // the board revision, Home Assistant's hw_version; left out if empty
    // The parts of revision 2.0 (board::parts()): their values and states are announced only on a
    // board that has them.
    bool light_sensor = false;
    bool microphone = false;
    // A board with the radar connector: the occupancy sensor, or without "Radar installed"
    // (radar_expected false) its removal.
    bool radar_connector = false;
    bool radar_expected = false;
    // A board with the display's lines and the sensor supply cut-off (revision 2.0): the two faults for
    // which somebody has to unplug the unit.
    bool supply_faults = false;
};

struct Message {
    std::string topic;
    std::string payload;
};

// One retained message per value, to <prefix>/sensor/<id>/<field>/config, then one per sensor
// state (<field> sht45_state ...) as an enum sensor, to the same kind of topic. A value of the
// state message (kStateFields) is read from the state topic, every other from the diagnostic topic. The light sensor's
// and the microphone's only with `light_sensor` and `microphone`. With `radar_connector`
// one binary sensor, <prefix>/binary_sensor/<id>/presence/config, read from the presence topic. With
// `supply_faults` three more, display_problem, sensor_supply_problem and weak_supply_problem, on while `diag`
// carries display_fault, sensor_supply_latch or loads_left_out, with that text as the attribute "reason". Last, an empty retained message to
// each topic of a field that was renamed (bmp580_* until 2026-12-08), which removes its old entity.
std::vector<Message> discovery_messages(const DiscoveryInfo &info);

// The topic Home Assistant announces itself on ("online" after it restarts).
std::string ha_status_topic(std::string_view prefix);

}  // namespace telemetry
