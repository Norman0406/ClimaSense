#include "sensors/sensor_task.h"

#include <algorithm>
#include <array>
#include <atomic>
#include <cinttypes>
#include <cstdint>
#include <cstdio>
#include <mutex>
#include <optional>
#include <span>
#include <utility>

#include "esp_attr.h"
#include "esp_check.h"
#include "esp_log.h"
#include "esp_system.h"
#include "esp_rtc_time.h"
#include "esp_task_wdt.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#include "driver/temperature_sensor.h"

#include "board/board.h"
#include "sensors/bmp58x.h"
#include "sensors/bus_scan.h"
#include "sensors/devices.h"
#include "sensors/esp_i2c_bus.h"
#include "sensors/gas_index.h"
#include "sensors/gas_watch.h"
#include "sensors/light_schedule.h"
#include "sensors/microphone.h"
#include "sensors/recovery.h"
#include "sensors/scd41.h"
#include "sensors/settings.h"
#include "sensors/sgp41.h"
#include "sensors/sht45.h"
#include "sensors/single_shot.h"
#include "sensors/snapshot.h"
#include "sensors/veml6031.h"
#include "sensors/voc_baseline.h"

namespace sensors {

namespace {

constexpr const char *kTag = "sensors";
constexpr TickType_t kTick = pdMS_TO_TICKS(1000);
constexpr int64_t kRtosTickUs = 1'000'000 / configTICK_RATE_HZ;
constexpr uint32_t kConversionMs = std::max(Sht45::kMeasureMs, Bmp58x::kMeasureMs);
constexpr uint32_t kStackBytes = 6144;  // log formatting; drivers and gas index states are static
// Above the app task (priority 1), well below ESP-IDF's Wi-Fi and network tasks.
constexpr UBaseType_t kPriority = 5;
// The handover to the app task: the only state shared with it, besides g_working and g_status.
std::mutex g_snapshot_lock;
SnapshotBuilder g_snapshot;
// False while a sensor or the bus counts as stuck, or a sensor as missing (sensors/recovery.h);
// for the status LED.
std::atomic<bool> g_working{true};
// The sensors' states (SensorStatus), four bits each in the order SHT45, SCD41, SGP41, BMP58x,
// VEML6031X00, ICS-43434 (0xF: not on this board), updated every tick; for the state message. Until
// the first tick: all Unknown, the two parts of revision 2.0 absent.
constexpr uint32_t kAbsent = 0xF;
std::atomic<uint32_t> g_status{kAbsent << 16 | kAbsent << 20};

constexpr uint32_t pack(const SensorStatus &s)
{
    const auto opt = [](const std::optional<SensorState> &state) {
        return state ? static_cast<uint32_t>(*state) : kAbsent;
    };
    return static_cast<uint32_t>(s.sht45) | static_cast<uint32_t>(s.scd41) << 4 | static_cast<uint32_t>(s.sgp41) << 8 |
           static_cast<uint32_t>(s.bmp58x) << 12 | opt(s.veml6031) << 16 | opt(s.ics43434) << 20;
}

constexpr SensorStatus unpack(uint32_t bits)
{
    const auto at = [bits](int shift) { return static_cast<SensorState>((bits >> shift) & 0xF); };
    const auto opt = [bits](int shift) -> std::optional<SensorState> {
        const uint32_t v = (bits >> shift) & 0xF;
        return v == kAbsent ? std::nullopt : std::optional<SensorState>(static_cast<SensorState>(v));
    };
    return {at(0), at(4), at(8), at(12), opt(16), opt(20)};
}
static_assert(static_cast<uint8_t>(SensorState::Off) < kAbsent, "four bits per sensor, 0xF for absent");
static_assert(unpack(pack(SensorStatus{SensorState::Ok, SensorState::Retrying, SensorState::Failed, SensorState::Off,
                                       SensorState::Ok, std::nullopt})) ==
              SensorStatus{SensorState::Ok, SensorState::Retrying, SensorState::Failed, SensorState::Off,
                           SensorState::Ok, std::nullopt});

// Which sensors run and how the SCD41 measures (sensors/settings.h); set by start_task(). Only the SCD41's
// mode can change later, in follow_load_plan().
SensorSettings g_settings;
SensorSettings g_configured;  // without what a weak charger leaves out
// What the board carries beyond revision 1.0's sensors (board::parts()); set once by start_task().
board::BoardParts g_parts;

// How long the sensor rail stays off in a recovery: long enough for the rail and the sensors'
// own supply capacitors to discharge, so that every sensor starts from a power-on reset.
constexpr uint32_t kRailOffMs = 1000;

// The sensor rail as set_sensor_rail() wants it: off only for measuring its current.
RailRequest g_rail;
std::atomic<bool> g_rail_fault{false};
std::atomic<bool> g_gas_silent_test{false};  // test_gas_silent()
bool g_mic_start_attempted = false;  // sensor task only

// The VOC algorithm's learned state (sensors/voc_baseline.h), in RTC memory, which keeps it
// across a software reset.
RTC_NOINIT_ATTR RtcVocBaseline g_rtc_voc;

uint32_t uptime_s() { return static_cast<uint32_t>(esp_timer_get_time() / 1'000'000); }

// Readings are logged at INFO every this many ticks (every tick at DEBUG).
constexpr uint32_t kLogEveryTicks = 10;
// A sensor whose start-up failed is tried again every this many ticks; one that has not
// answered since start, not even after a rail cycle, only every 5 minutes (sensors/recovery.h).
constexpr uint32_t kRetryInitS = 10;
constexpr uint32_t kRetryMissingS = 300;
constexpr uint32_t kRetryInitTicks = kRetryInitS;  // one measurement tick per second
constexpr uint32_t kRetryMissingTicks = kRetryMissingS;

// Waits at least `ms` (a plain vTaskDelay can return up to one tick early).
void wait_ms(uint32_t ms) { vTaskDelay(pdMS_TO_TICKS(ms) + 1); }

// Recheck the absolute target after rounding to milliseconds and RTOS ticks.
void wait_until_us(int64_t target)
{
    for (;;) {
        const int64_t remaining = target - esp_timer_get_time();
        if (remaining <= 0) {
            return;
        }
        // Round down, then recheck. Adding a full tick on every exact
        // boundary would bias the recurring sampling period.
        vTaskDelay(std::max<TickType_t>(1, pdMS_TO_TICKS(remaining / 1000)));
    }
}

// Milli-units as text with two decimals, e.g. -1234 -> "-1.23".
struct Milli {
    char text[16];
    explicit Milli(int32_t value)
    {
        const int32_t abs = value < 0 ? -value : value;
        snprintf(text, sizeof(text), "%s%" PRId32 ".%02" PRId32, value < 0 ? "-" : "",
                 abs / 1000, (abs % 1000) / 10);
    }
};

// One sensor's error state (sensors/recovery.h), logged when errors start and end, not every
// second, and once when the sensor is given up as missing. The end is a warning when the sensor
// had left `ok` (retrying or failed), so that it reaches MQTT next to the warnings before it; after
// a few failed readings that never changed its state it stays at info.
class Health {
public:
    Health(const char *name, uint32_t stuck_after) : name_(name), state_(stuck_after) {}

    void ok()
    {
        if (state_.failures() > 0) {
            const SensorState was = state_.state();
            const esp_log_level_t level =
                was == SensorState::Retrying || was == SensorState::Failed ? ESP_LOG_WARN : ESP_LOG_INFO;
            ESP_LOG_LEVEL_LOCAL(level, kTag, "%s: working again after %" PRIu32 " failed readings (was %s)", name_,
                                state_.failures(), state_name(was));
        }
        state_.ok();
        missing_logged_ = false;
    }

    void failed(SensorError error)
    {
        if (state_.failures() == 0) {
            ESP_LOGW(kTag, "%s: %s", name_, to_string(error));
        }
        state_.failed();
    }

    void rail_cycled()
    {
        state_.rail_cycled();
        if (state_.missing() && !missing_logged_) {
            missing_logged_ = true;
            ESP_LOGE(kTag, "%s: no reading since start, not even after switching the sensor rail; a missing "
                           "or unsoldered part? Left out of recovery from now on",
                     name_);
        }
    }

    const char *name() const { return name_; }
    // Failed readings in a row.
    uint32_t failures() const { return state_.failures(); }
    // All failed readings since start.
    uint32_t failures_total() const { return state_.failures_total(); }
    bool stuck() const { return state_.stuck(); }
    bool missing() const { return state_.missing(); }
    SensorState state() const { return state_.state(); }

private:
    const char *name_;
    SensorHealth state_;
    bool missing_logged_ = false;
};

std::span<const DeviceInfo> expected_devices()
{
    if (g_parts.light_sensor) {
        return kSensorBusDevicesWithLight;
    }
    return kSensorBusDevices;
}

// The sensors switched off in the settings: a missing one is no error (board 2's BMP580 is switched
// off because it does not answer).
std::bitset<128> switched_off_devices()
{
    std::bitset<128> off;
    off.set(kSht45.address, !g_settings.sht45);
    off.set(kBmp58x.address, !g_settings.bmp58x);
    off.set(kSgp41.address, !g_settings.sgp41);
    off.set(kScd41.address, g_settings.scd41 == Scd41Mode::Off);
    off.set(kVeml6031.address, !g_settings.veml6031);
    return off;
}

void log_scan(const ScanResult &result)
{
    const std::span<const DeviceInfo> expected = expected_devices();
    const std::bitset<128> off = switched_off_devices();
    const ScanReport report = compare(result, expected, off);

    for (const DeviceInfo &d : expected) {
        if (off.test(d.address)) {
            ESP_LOGI(kTag, "%-6s at 0x%02x: switched off, %s", d.name, d.address,
                     result.found(d.address) ? "answers" : "does not answer");
        } else if (result.found(d.address)) {
            ESP_LOGI(kTag, "%-6s at 0x%02x: found", d.name, d.address);
        } else if (report.missing.test(d.address) && !result.fault) {
            ESP_LOGE(kTag, "%-6s at 0x%02x: MISSING", d.name, d.address);
        }
    }
    for (unsigned a = 0; a < 128; ++a) {
        if (report.unexpected.test(a)) {
            ESP_LOGW(kTag, "unexpected device at 0x%02x", a);
        }
    }
    if (result.fault) {
        ESP_LOGE(kTag, "bus fault (%s) while probing 0x%02x, scan stopped; SDA/SCL held low, "
                 "or the sensor rail is off", to_string(result.fault->error), result.fault->address);
    } else if (report.all_as_expected(result)) {
        ESP_LOGI(kTag, "sensor bus: all %u devices found", static_cast<unsigned>(expected.size()));
    }
}

void wait_for_power_up()
{
    // Count from the last enable, including the Rev 1 startup power cycle.
    const int64_t ready_us = board::sensor_rail_on_since_us() + static_cast<int64_t>(kPowerUpMs) * 1000;
    const int64_t now_us = esp_timer_get_time();
    if (now_us < ready_us) {
        vTaskDelay(pdMS_TO_TICKS((ready_us - now_us) / 1000) + 1);
    }
}

void init_sht45(Sht45 &sht)
{
    if (auto r = sht.soft_reset(); !r) {
        ESP_LOGW(kTag, "SHT45: reset failed: %s", to_string(r.error()));
        return;
    }
    wait_ms(Sht45::kResetMs);
    if (auto r = sht.request_serial(); !r) {
        ESP_LOGW(kTag, "SHT45: serial number request failed: %s", to_string(r.error()));
        return;
    }
    wait_ms(Sht45::kSerialMs);
    if (const auto serial = sht.read_serial()) {
        ESP_LOGI(kTag, "SHT45: serial number 0x%08" PRIx32, *serial);
    } else {
        ESP_LOGW(kTag, "SHT45: serial number read failed: %s", to_string(serial.error()));
    }
}

// `quiet`: no warning if it fails (a BMP58x given up as missing is tried again in silence).
bool init_bmp58x(Bmp58x &bmp, bool quiet = false)
{
    const esp_log_level_t level = quiet ? ESP_LOG_DEBUG : ESP_LOG_WARN;
    if (auto r = bmp.soft_reset(); !r) {
        ESP_LOG_LEVEL_LOCAL(level, kTag, "BMP58x: reset failed: %s", to_string(r.error()));
        return false;
    }
    wait_ms(Bmp58x::kResetMs);
    const auto chip_id = bmp.check_after_reset();
    if (!chip_id) {
        ESP_LOG_LEVEL_LOCAL(level, kTag, "BMP58x: start-up check failed: %s", to_string(chip_id.error()));
        return false;
    }
    if (auto r = bmp.configure(); !r) {
        ESP_LOG_LEVEL_LOCAL(level, kTag, "BMP58x: configuration failed: %s", to_string(r.error()));
        return false;
    }
    ESP_LOGI(kTag, "BMP58x: chip ID 0x%02x, configured", *chip_id);
    return true;
}

// One self-calibration period: read, and set if it differs. Not persisted (the sensor's EEPROM
// keeps Sensirion's 44 and 156 hours), so set again at every start and after every rail cycle.
void set_asc_period(const char *name, SensorResult<uint16_t> current, uint16_t wanted,
                    SensorResult<void> (Scd41::*set)(uint16_t), Scd41 &scd)
{
    if (current && *current == wanted) {
        return;
    }
    if (auto r = (scd.*set)(wanted); !r) {
        ESP_LOGW(kTag, "SCD41: self-calibration %s period not set: %s", name, to_string(r.error()));
    } else if (current) {
        ESP_LOGI(kTag, "SCD41: self-calibration %s period %u h -> %u h", name, static_cast<unsigned>(*current),
                 static_cast<unsigned>(wanted));
    } else {
        ESP_LOGI(kTag, "SCD41: self-calibration %s period set to %u h", name, static_cast<unsigned>(wanted));
    }
}

void init_scd41(Scd41 &scd, Scd41AscPeriods asc_periods)
{
    // In case the SCD41 kept running periodic measurements across an ESP32 reset.
    if (auto r = scd.stop_periodic_measurement(); !r) {
        ESP_LOGW(kTag, "SCD41: stop command failed: %s", to_string(r.error()));
        return;
    }
    wait_ms(Scd41::kStopMs);
    if (const auto serial = scd.read_serial()) {
        ESP_LOGI(kTag, "SCD41: serial number 0x%012llx", static_cast<unsigned long long>(*serial));
    } else {
        ESP_LOGW(kTag, "SCD41: serial number read failed: %s", to_string(serial.error()));
    }
    if (g_settings.scd41 != Scd41Mode::Off) {
        const bool enable = g_settings.scd41 != Scd41Mode::SingleShot ||
                            g_settings.scd41_interval_s >= kScd41AscShotIntervalS;
        if (auto r = scd.ensure_asc(enable); !r) {
            ESP_LOGW(kTag, "SCD41: calibration mode unconfirmed: %s", to_string(r.error()));
        } else {
            ESP_LOGI(kTag, "SCD41: automatic self-calibration %s", enable ? "on" : "off for fast shots");
        }
    }
    // Scaled to the single shot's interval (sensors/settings.h, scd41_asc_periods).
    set_asc_period("initial", scd.asc_initial_period_h(), asc_periods.initial_h, &Scd41::set_asc_initial_period_h,
                   scd);
    set_asc_period("standard", scd.asc_standard_period_h(), asc_periods.standard_h,
                   &Scd41::set_asc_standard_period_h, scd);
    // Offset 0: its temperature output is then the temperature at the SCD41, a diagnostic of how
    // warm the board runs there. The default 4 C put it below the room. CO2 is not affected.
    // Not persisted, so set again at every start and after every rail cycle.
    const auto offset = scd.temperature_offset_mc();
    if (offset && *offset == 0) {
        return;
    }
    if (auto r = scd.set_temperature_offset(0); r) {
        if (offset) {
            ESP_LOGI(kTag, "SCD41: temperature offset %s C -> 0", Milli(*offset).text);
        } else {
            ESP_LOGI(kTag, "SCD41: temperature offset set to 0");
        }
    } else {
        ESP_LOGW(kTag, "SCD41: temperature offset not set: %s", to_string(r.error()));
    }
}

// Hands one SCD41 reading to the snapshot, which averages the readings of a publish interval
// (sensors/snapshot.h): three of them at 15 s in periodic mode, one single shot as it is.
void add_co2_reading(const Scd41Reading &reading)
{
    bool added = false;
    {
        std::lock_guard<std::mutex> lock(g_snapshot_lock);
        added = g_snapshot.add_co2(reading.co2_ppm, reading.temperature_mc, reading.humidity_mpercent, uptime_s());
    }
    if (!added) {
        ESP_LOGW(kTag, "SCD41: a reading of 0 ppm CO2 left out");
    }
}

// One tick of the SCD41's single-shot cycle. Runs at the end of the tick, after the BMP58x;
// the schedule's first poll comes 6 ticks after the start, which covers the 5 s measurement
// even though the start is late in its tick. `pressure_milli_pa` is 0 if there is no BMP58x
// reading yet.
void step_scd41(Scd41 &scd, SingleShotSchedule &schedule, Health &health, uint32_t tick,
                int32_t pressure_milli_pa)
{
    switch (schedule.next(tick)) {
    case SingleShotSchedule::Step::Wait:
        return;
    case SingleShotSchedule::Step::Start:
        // A sensor reset can restore factory ASC without resetting the processor.
        if (g_settings.scd41_interval_s < kScd41AscShotIntervalS) {
            if (auto r = scd.ensure_asc(false); !r) {
                schedule.start_failed(tick);
                health.failed(r.error());
                return;
            }
        }
        if (pressure_milli_pa > 0) {
            if (auto r = scd.set_ambient_pressure(pressure_milli_pa); !r) {
                ESP_LOGW(kTag, "SCD41: pressure compensation not set: %s", to_string(r.error()));
            }
        }
        if (auto r = scd.start_single_shot(); r) {
            schedule.started(tick);
        } else {
            schedule.start_failed(tick);
            health.failed(r.error());
        }
        return;
    case SingleShotSchedule::Step::Poll: {
        const auto ready = scd.data_ready();
        if (ready && !*ready) {
            return;  // not yet; try again next tick
        }
        const auto reading = ready ? scd.read_measurement() : SensorResult<Scd41Reading>{std::unexpected(ready.error())};
        schedule.done();
        if (!reading) {
            health.failed(reading.error());
            return;
        }
        health.ok();
        add_co2_reading(*reading);
        ESP_LOGI(kTag, "SCD41: %u ppm CO2 (own sensor %s C, %s %%RH)", reading->co2_ppm,
                 Milli(reading->temperature_mc).text, Milli(reading->humidity_mpercent).text);
        return;
    }
    case SingleShotSchedule::Step::GiveUp:
        schedule.done();
        health.failed(SensorError::NotReady);
        return;
    }
}

// One tick of the SCD41 in periodic or low-power periodic mode: start it once, then take each
// new value. The BMP58x's latest pressure goes to the sensor on every tick, so each reading as it
// comes (decided 2026-12-11; once a minute before, which left a measurement started without a
// pressure reading at the sensor's 1013 hPa for up to a minute); the sensor takes it while it
// measures (datasheet 1.7, section 3.7.5). The command takes whole hPa: mostly the same number again.
void step_scd41_periodic(Scd41 &scd, PeriodicWatch &watch, Health &health, uint32_t tick, int32_t pressure_milli_pa)
{
    if (watch.start_due(tick)) {
        if (pressure_milli_pa > 0) {
            (void)scd.set_ambient_pressure(pressure_milli_pa);  // before the start: for the first value already
        }
        const bool low_power = g_settings.scd41 == Scd41Mode::LowPower;
        const auto r = low_power ? scd.start_low_power_periodic_measurement() : scd.start_periodic_measurement();
        if (r) {
            watch.started(tick);
            ESP_LOGI(kTag, "SCD41: %s measurement started", low_power ? "low-power periodic" : "periodic");
        } else {
            watch.start_failed(tick);
            health.failed(r.error());
        }
        return;
    }
    if (!watch.running()) {
        return;
    }
    if (pressure_milli_pa > 0) {
        if (auto r = scd.set_ambient_pressure(pressure_milli_pa); !r) {
            ESP_LOGD(kTag, "SCD41: pressure compensation not set: %s", to_string(r.error()));
        }
    }
    // Asked every tick, so a failed request or read alone is no failure yet: one is counted per
    // give-up window without a value, as a single shot that brings none counts once.
    const auto ready = scd.data_ready();
    const auto reading = ready && *ready ? scd.read_measurement()
                                         : SensorResult<Scd41Reading>{std::unexpected(ready ? SensorError::NotReady
                                                                                             : ready.error())};
    if (!reading) {
        if (watch.overdue(tick)) {
            health.failed(reading.error());
        }
        return;
    }
    watch.got_value(tick);
    health.ok();
    add_co2_reading(*reading);
    ESP_LOGD(kTag, "SCD41: %u ppm CO2 (own sensor %s C, %s %%RH)", reading->co2_ppm,
             Milli(reading->temperature_mc).text, Milli(reading->humidity_mpercent).text);
}

// Leaves the SGP41 idle with its heater off: the heater stays on after a measurement, also across
// an ESP32 reset, as long as the sensor rail is on.
void switch_off_sgp41(Sgp41 &sgp)
{
    if (auto r = sgp.turn_heater_off(); !r) {
        ESP_LOGW(kTag, "SGP41: heater not switched off: %s", to_string(r.error()));
        return;
    }
    wait_ms(Sgp41::kHeaterOffMs);
    ESP_LOGI(kTag, "SGP41: switched off in the settings, heater off");
}

bool init_sgp41(Sgp41 &sgp)
{
    if (auto r = sgp.request_serial(); !r) {
        ESP_LOGW(kTag, "SGP41: serial number request failed: %s", to_string(r.error()));
        return false;
    }
    wait_ms(Sgp41::kSerialMs);
    if (const auto serial = sgp.read_serial()) {
        ESP_LOGI(kTag, "SGP41: serial number 0x%012llx", static_cast<unsigned long long>(*serial));
        return true;
    } else {
        ESP_LOGW(kTag, "SGP41: serial number read failed: %s", to_string(serial.error()));
        return false;
    }
}

// RTC memory survives a software reset, panic and watchdog reset, but not a power cut or
// brownout (then it holds garbage, which the checksum catches as well).
bool rtc_memory_survived()
{
    const esp_reset_reason_t reason = esp_reset_reason();
    return reason != ESP_RST_POWERON && reason != ESP_RST_BROWNOUT && reason != ESP_RST_PWR_GLITCH &&
           reason != ESP_RST_UNKNOWN;
}

#if !CONFIG_ESP_TIMER_SUPPORTS_ISR_DISPATCH_METHOD || !CONFIG_ESP_TIMER_IN_IRAM
#error "Enable ESP_TIMER_SUPPORTS_ISR_DISPATCH_METHOD and ESP_TIMER_IN_IRAM for the gas heater cutoff"
#endif
esp_timer_handle_t g_cutoff = nullptr;
HeaterShutdown g_heater_shutdown;
bool g_heater_lost = false;  // the gas sensor did not take "heater off" (sensor task only)

void trip_heater_cutoff()
{
    if (!board::inhibit_sensor_rail()) {
        // This also runs from a restart handler. Do not block on logging.
        g_rail_fault = true;
    }
}

// A normal software restart discards the timer. Cut power first if the
// heater could still be conditioning. Panic resets bypass shutdown handlers.
void stop_conditioning_on_restart()
{
    if (g_heater_shutdown.begin([] { return esp_timer_is_active(g_cutoff); })) {
        trip_heater_cutoff();
    }
}

// Arm before issuing the first command. Even an unacknowledged transaction
// may have started heating. A failed heater-off leaves the timer armed.
bool step_sgp41(Sgp41 &sgp, GasIndexTracker &indices, Health &health, Conditioning &state,
                const Sht45Reading *sht, esp_log_level_t level)
{
    const auto fail = [&](SensorError error) {
        state.failed = true;
        if (!board::sensor_cutoff_requested()) {
            if (state.start_us >= 0 && esp_timer_get_time() - state.start_us >= Conditioning::kCutoffUs) {
                trip_heater_cutoff();
            } else if (sgp.turn_heater_off()) {
                wait_ms(Sgp41::kHeaterOffMs);
                esp_timer_stop(g_cutoff);
            } else {
                // Try immediately. Keep the interrupt armed as a backstop.
                g_heater_lost = true;
                trip_heater_cutoff();
            }
        }
        health.failed(error);
        return false;
    };
    if (state.failed || g_heater_shutdown.requested() || board::sensor_cutoff_requested()) {
        health.failed(SensorError::NotReady);
        return false;
    }
    const int64_t now = esp_timer_get_time();
    const auto step = state.next(now);
    if (step == Conditioning::Step::Abort) {
        return fail(SensorError::Timeout);
    }
    if (step == Conditioning::Step::Start) {
        state.start_us = now;
        if (esp_timer_start_once_at(g_cutoff, now + Conditioning::kCutoffUs) != ESP_OK) {
            state.failed = true;
            health.failed(SensorError::Bus);
            return false;
        }
    }
    if (step != Conditioning::Step::Measure) {
        // Shutdown may have checked the timer between our entry and arm.
        // Do not send even the first conditioning command in that case.
        if (g_heater_shutdown.requested() || board::sensor_cutoff_requested()) {
            trip_heater_cutoff();
            return false;
        }
        if (auto r = sgp.start_conditioning(Sgp41::kDefaultHumidityTicks, Sgp41::kDefaultTemperatureTicks); !r) {
            return fail(r.error());
        }
        wait_ms(Sgp41::kCommandMs);
        if (board::sensor_cutoff_requested() || state.next(esp_timer_get_time()) == Conditioning::Step::Abort) {
            return fail(SensorError::Timeout);
        }
        if (auto r = sgp.read_conditioning(); !r) {
            return fail(r.error());
        }
        health.ok();
        return false;
    }

    // The compensation reading may finish before the command is due.
    wait_until_us(state.raw_target_us());
    if (g_heater_shutdown.requested()) {
        return false;
    }
    if (board::sensor_cutoff_requested() || state.next(esp_timer_get_time()) == Conditioning::Step::Abort) {
        return fail(SensorError::Timeout);
    }
    const uint16_t rh = sht ? Sgp41::humidity_ticks(sht->humidity_mpercent) : Sgp41::kDefaultHumidityTicks;
    const uint16_t t = sht ? Sgp41::temperature_ticks(sht->temperature_mc) : Sgp41::kDefaultTemperatureTicks;
    const auto command = sgp.start_measurement(rh, t);
    const int64_t written_us = esp_timer_get_time();
    if (!command) {
        if (!state.measuring) {
            return fail(command.error());
        }
        state.raw_attempted(written_us, kRtosTickUs);
        health.failed(command.error());
        return false;
    }
    wait_ms(Sgp41::kCommandMs);
    if (board::sensor_cutoff_requested() || state.next(esp_timer_get_time()) == Conditioning::Step::Abort) {
        return fail(SensorError::Timeout);
    }
    const auto raw = sgp.read_measurement();
    // Keep RTC acquisition time separate from the monotonic scheduler.
    const uint64_t sampled_us = esp_rtc_get_time_us();
    if (!state.measuring) {
        if (!raw) {
            return fail(raw.error());
        }
        if (board::sensor_cutoff_requested() || state.next(esp_timer_get_time()) == Conditioning::Step::Abort) {
            return fail(SensorError::Timeout);
        }
        if (esp_timer_stop(g_cutoff) != ESP_OK || board::sensor_cutoff_requested()) {
            return fail(SensorError::Timeout);
        }
    }
    state.raw_attempted(written_us, kRtosTickUs);
    if (!raw) {
        health.failed(raw.error());
        state.account_for_processing(esp_timer_get_time(), Sgp41::kCommandMs * 1000, kRtosTickUs);
        return false;
    }
    // A checked measurement response confirms the mode change even if
    // one or both raw words cannot be used for an index.
    const auto [voc_index, nox_index] = indices.process(raw->voc, raw->nox, sampled_us, g_rtc_voc);
    state.account_for_processing(esp_timer_get_time(), Sgp41::kCommandMs * 1000, kRtosTickUs);
    health.ok();  // Recovery logging can block. The sample is already processed.
    {
        std::lock_guard<std::mutex> lock(g_snapshot_lock);
        const auto compensation = Sgp41::compensation(rh, t, g_settings.sht45 && !sht);
        g_snapshot.set_gas_raw(raw->voc, raw->nox, compensation);
        g_snapshot.set_gas_index(voc_index, nox_index);
    }
    if (voc_index == 0 || nox_index == 0) {
        ESP_LOG_LEVEL_LOCAL(level, kTag, "SGP41: raw VOC %u, NOx %u (one or both indices unavailable)",
                            raw->voc, raw->nox);
    } else {
        ESP_LOG_LEVEL_LOCAL(level, kTag, "SGP41: VOC index %" PRId32 ", NOx index %" PRId32 " (raw %u, %u)",
                            voc_index, nox_index, raw->voc, raw->nox);
    }
    return true;
}

// The light sensor's range as text, e.g. "x0.5 50 ms 1/4".
struct RangeText {
    char text[24];
    explicit RangeText(const VemlRange &r)
    {
        constexpr const char *kGain[] = {"x0.5", "x0.66", "x1", "x2"};
        snprintf(text, sizeof(text), "%s %" PRIu32 " ms%s", kGain[static_cast<int>(r.gain)],
                 integration_ms(r.integration), r.quarter ? " 1/4" : "");
    }
};

// Checks the light sensor's ID and switches it on with the range to start from. `quiet`: no warning
// if it fails (one given up as missing is tried again in silence).
bool init_veml6031(Veml6031 &veml, const VemlRange &range, bool quiet = false)
{
    const esp_log_level_t level = quiet ? ESP_LOG_DEBUG : ESP_LOG_WARN;
    if (auto r = veml.check_id(); !r) {
        ESP_LOG_LEVEL_LOCAL(level, kTag, "VEML6031X00: ID check failed: %s", to_string(r.error()));
        return false;
    }
    if (auto r = veml.start(range); !r) {
        ESP_LOG_LEVEL_LOCAL(level, kTag, "VEML6031X00: start failed: %s", to_string(r.error()));
        return false;
    }
    ESP_LOGI(kTag, "VEML6031X00: on, active force mode, starting at %s", RangeText(range).text);
    return true;
}

enum class MicWait { None, Supply, Conditioning, GasRetry };

// Everything on the sensor bus, set up again after every rail cycle.
struct Bus {
    EspI2cBus bus;

    // The SCD41 is read far less often than every second, so it is stuck after fewer failures
    // (sensors/recovery.h).
    Sht45 sht45{bus};
    Health sht45_health{"SHT45", RailRecovery::kStuckReadings};

    Bmp58x bmp58x{bus};
    Health bmp58x_health{"BMP58x", RailRecovery::kStuckReadings};
    bool bmp58x_ready = false;
    int32_t last_pressure_milli_pa = 0;  // for the SCD41's pressure compensation

    Scd41 scd41{bus, wait_ms};
    Health scd41_health{"SCD41", RailRecovery::kStuckShots};
    SingleShotSchedule scd41_schedule;
    PeriodicWatch scd41_watch;
    unsigned scd41_stop_failures = 0;  // in a row, in follow_load_plan()

    Sgp41 sgp41{bus};
    Health sgp41_health{"SGP41", RailRecovery::kStuckReadings};
    Conditioning conditioning;

    // Revision 2.0's light sensor (only used where board::parts() has it).
    Veml6031 veml6031{bus};
    Health veml6031_health{"VEML6031X00", RailRecovery::kStuckLightReadings};
    Veml6031Range veml6031_range;
    bool veml6031_ready = false;
    LightSchedule veml6031_schedule;

    std::array<const Health *, 5> watched() const
    {
        return {&sht45_health, &bmp58x_health, &scd41_health, &sgp41_health, &veml6031_health};
    }
    std::array<Health *, 5> watched()
    {
        return {&sht45_health, &bmp58x_health, &scd41_health, &sgp41_health, &veml6031_health};
    }
    // Only the sensor task changes this. A running task stays parked after a rail cycle.
    MicWait mic_wait = MicWait::None;
    ProbeRetry supply_retry;
    ProbeRetry gas_retry;
    bool mic_pending() const { return mic_wait != MicWait::None; }
    bool mic_wanted() const { return g_parts.microphone && g_settings.ics43434; }
    bool mic_watched() const { return mic_wanted() && !mic_pending() && mic::running(); }
    // A microphone whose task or I2S channel could not be created: failed for good, like a missing
    // sensor (no rail cycle can bring it back; the status LED shows a sensor fault).
    bool mic_not_started() const { return mic_wanted() && !mic_pending() && !mic::running(); }
    // A sensor, or the bus, that recovery should deal with. The microphone is not on the bus, but on
    // the same rail.
    bool any_stuck() const
    {
        if (!bus.is_open() || (mic_watched() && mic::stuck())) {
            return true;
        }
        const auto all = watched();
        return std::any_of(all.begin(), all.end(), [](const Health *h) { return h->stuck(); });
    }
    // A sensor given up as missing: not for recovery, but not working either.
    bool any_missing() const
    {
        if (mic_wait == MicWait::Supply || mic_not_started() || (mic_watched() && mic::missing())) {
            return true;
        }
        const auto all = watched();
        return std::any_of(all.begin(), all.end(), [](const Health *h) { return h->missing(); });
    }
    // Per sensor: SensorHealth::state(), or Retrying for all on the bus while it is not open (it is
    // recovered like a stuck sensor). The light sensor and the microphone only on a board with them.
    SensorStatus status() const
    {
        const auto or_off = [](bool on, SensorState state) { return on ? state : SensorState::Off; };
        const bool scd41_on = g_settings.scd41 != Scd41Mode::Off;
        const bool open = bus.is_open();
        const auto on_bus = [open](const Health &h) { return open ? h.state() : SensorState::Retrying; };
        SensorStatus s{or_off(g_settings.sht45, on_bus(sht45_health)), or_off(scd41_on, on_bus(scd41_health)),
                       or_off(g_settings.sgp41, on_bus(sgp41_health)), or_off(g_settings.bmp58x, on_bus(bmp58x_health)),
                       std::nullopt, std::nullopt};
        if (g_parts.light_sensor) {
            s.veml6031 = or_off(g_settings.veml6031, on_bus(veml6031_health));
        }
        if (g_parts.microphone) {
            // A microphone whose task or I2S channel could not be created is failed.
            auto state = mic::running() ? mic::state() : SensorState::Failed;
            if (mic_pending()) {
                state = mic_wait == MicWait::Supply ? SensorState::Retrying : SensorState::Unknown;
            }
            s.ics43434 = or_off(g_settings.ics43434, state);
        }
        return s;
    }
    // While the sensor rail is switched off for measuring: every sensor of the board "off".
    SensorStatus all_off() const
    {
        SensorStatus s{SensorState::Off, SensorState::Off, SensorState::Off, SensorState::Off,
                       std::nullopt, std::nullopt};
        if (g_parts.light_sensor) {
            s.veml6031 = SensorState::Off;
        }
        if (g_parts.microphone) {
            s.ics43434 = SensorState::Off;
        }
        return s;
    }
    bool all_working() const
    {
        const auto all = watched();
        return bus.is_open() && !mic_pending() && !mic_not_started() && !(mic_watched() && mic::failing()) &&
               std::all_of(all.begin(), all.end(), [](const Health *h) { return h->failures() == 0; });
    }
};

void release_microphone(Bus &b)
{
    if (!b.mic_pending() || g_heater_shutdown.requested()) {
        return;
    }
    const bool armed = g_cutoff && esp_timer_is_active(g_cutoff);
    if (!b.conditioning.allows_microphone(g_settings.sgp41, armed, board::sensor_cutoff_requested())) {
        return;
    }
    // Keep I2S parked after an inconclusive scan. Only probe when the
    // heater deadline is inactive, never while its response is pending.
    if (b.mic_wait == MicWait::Supply &&
        (!b.bus.is_open() || !b.supply_retry.due(uptime_s(), kRetryInitS) ||
         !known_device_responds(b.bus, expected_devices()))) {
        return;
    }
    const bool cycled = b.mic_wait != MicWait::GasRetry;
    b.mic_wait = MicWait::None;
    if (mic::running()) {
        mic::resume(cycled);
    } else if (!g_mic_start_attempted) {
        g_mic_start_attempted = true;
        if (const auto err = mic::start(g_settings); err != ESP_OK) {
            ESP_LOGE(kTag, "microphone initialization failed: %s", esp_err_to_name(err));
        }
    }
}

void begin_sensor_session(Bus &b, bool responding)
{
    b.gas_retry.reset(uptime_s());
    b.supply_retry.reset(uptime_s());
    if (b.mic_wanted()) {
        b.mic_wait = responding ? MicWait::Conditioning : MicWait::Supply;
        release_microphone(b);
    }
}

bool open_bus(EspI2cBus &bus)
{
    // LP I2C only reaches IO6/7. Rev 2 uses IO11/7 via the standard GPIO matrix.
    const bool low_power = board::revision() == board::Revision::R1_0;
    const uint32_t frequency_hz = sensor_bus_hz(low_power);
    const esp_err_t err = bus.open({
        .port = low_power ? LP_I2C_NUM_0 : I2C_NUM_0,
        .sda = static_cast<gpio_num_t>(board::pins().i2c_sens_sda),
        .scl = static_cast<gpio_num_t>(board::pins().i2c_sens_scl),
        .frequency_hz = frequency_hz,
        .weakest_drive = !low_power,  // revision 1.0 has no microphone line and stays as proven
    });
    if (err != ESP_OK) {
        ESP_LOGE(kTag, "cannot open the sensor bus: %s", esp_err_to_name(err));
        return false;
    }
    ESP_LOGI(kTag, "sensor bus open (%sI2C, IO%d/IO%d, %" PRIu32 " kHz)",
             low_power ? "LP " : "", board::pins().i2c_sens_sda, board::pins().i2c_sens_scl, frequency_hz / 1000);
    const auto scan = scan_bus(bus);
    log_scan(scan);
    const auto expected = expected_devices();
    return !scan.fault && std::any_of(expected.begin(), expected.end(),
                                     [&](auto device) { return scan.found(device.address); });
}

// Sets up the sensors after power-up, as far as they are switched on (sensors/settings.h). The SGP41
// starts with its conditioning again and the SCD41 with a new shot, or its periodic measurement
// again; the gas index algorithms keep what they learned. A sensor switched off is left idle: the
// SCD41 stopped (init_scd41), the SGP41's heater switched off, the SHT45 and BMP58x not touched.
void init_sensors(Bus &b)
{
    if (g_settings.sht45) {
        init_sht45(b.sht45);
    }
    b.bmp58x_ready = g_settings.bmp58x && init_bmp58x(b.bmp58x);
    init_scd41(b.scd41, scd41_asc_periods(g_settings));
    b.scd41_schedule = SingleShotSchedule(g_settings.scd41_interval_s);
    b.scd41_watch = PeriodicWatch(g_settings.scd41 == Scd41Mode::LowPower ? PeriodicWatch::kLowPowerGiveUpTicks
                                                                         : PeriodicWatch::kPeriodicGiveUpTicks);
    init_sgp41(b.sgp41);
    if (!g_settings.sgp41) {
        switch_off_sgp41(b.sgp41);
    }
    b.conditioning = {};
    // Avoid arming a rail cutoff for a physically missing sensor.
    if (g_settings.sgp41 && !b.bus.probe(kSgp41.address)) {
        b.conditioning.failed = true;
    }

    // The light sensor starts at its least sensitive range after every power-up (Vishay's application
    // note 80201), first trigger in the next tick (Vishay's example waits 1 s after switching on).
    b.veml6031_range.restart();
    b.veml6031_schedule.started();
    b.veml6031_ready = false;
    if (g_parts.light_sensor && g_settings.veml6031) {
        b.veml6031_ready = init_veml6031(b.veml6031, b.veml6031_range.current());
    } else if (g_parts.light_sensor) {
        // Shut down after power-up anyway; this covers a restart that skipped the rail cycle.
        if (auto r = b.veml6031.shut_down(); r) {
            ESP_LOGI(kTag, "VEML6031X00: switched off in the settings, shut down");
        } else {
            ESP_LOGW(kTag, "VEML6031X00: not shut down: %s", to_string(r.error()));
        }
    }
}

// The ESP32-C6's own temperature sensor: how warm the main heat source on the board runs, next to
// the SCD41's and BMP58x's own temperatures. Range -10..80 C, the one Espressif gives the smallest
// error for (under 1 C). A failure only costs this value; it is logged once.
class ChipTemperature {
public:
    void start()
    {
        const temperature_sensor_config_t config = TEMPERATURE_SENSOR_CONFIG_DEFAULT(-10, 80);
        esp_err_t err = temperature_sensor_install(&config, &handle_);
        if (err == ESP_OK) {
            err = temperature_sensor_enable(handle_);
        }
        if (err != ESP_OK) {
            ESP_LOGW(kTag, "chip temperature sensor not started: %s", esp_err_to_name(err));
            handle_ = nullptr;
        }
    }

    std::optional<int32_t> read()
    {
        if (handle_ == nullptr) {
            return std::nullopt;
        }
        float celsius = 0;
        if (const esp_err_t err = temperature_sensor_get_celsius(handle_, &celsius); err != ESP_OK) {
            if (!read_failure_logged_) {
                ESP_LOGW(kTag, "chip temperature not read: %s", esp_err_to_name(err));
                read_failure_logged_ = true;
            }
            return std::nullopt;
        }
        return static_cast<int32_t>(celsius * 1000.0f + (celsius >= 0 ? 0.5f : -0.5f));
    }

private:
    temperature_sensor_handle_t handle_ = nullptr;
    bool read_failure_logged_ = false;
};

ChipTemperature g_chip_temperature;
GasWatch g_gas_watch;  // fed on revision 2.0 only, so never silent() elsewhere

// Every sensor of the board "failed", for the status LED and the messages.
void report_all_failed()
{
    g_working = false;
    SensorStatus failed{SensorState::Failed, SensorState::Failed, SensorState::Failed,
                        SensorState::Failed, std::nullopt, std::nullopt};
    if (g_parts.light_sensor) {
        failed.veml6031 = SensorState::Failed;
    }
    if (g_parts.microphone) {
        failed.ics43434 = SensorState::Failed;
    }
    g_status = pack(failed);
}

// The sensor supply is off for good: report it, keep the chip's own temperature and answer rail
// commands with "off". The app and with it MQTT, the portal and updates run on.
[[noreturn]] void stay_off(board::SensorLatch why, bool stored)
{
    constexpr uint32_t kStoreAgainTicks = 600;
    for (uint32_t tick = 1;; ++tick) {
        report_all_failed();
        g_rail.request(false);
        g_rail.complete(false);
        esp_task_wdt_reset();
        vTaskDelay(kTick);
        if (const auto chip_mc = g_chip_temperature.read()) {
            std::lock_guard<std::mutex> lock(g_snapshot_lock);
            g_snapshot.add_chip_temperature(*chip_mc);
        }
        if (!stored && tick % kStoreAgainTicks == 0) {
            stored = board::latch_sensor_rail(why) == ESP_OK;
        }
    }
}

// The supply is off already; keep it so.
[[noreturn]] void latch_off(board::SensorLatch why)
{
    const esp_err_t err = board::latch_sensor_rail(why);
    ESP_LOGE(kTag, "sensor supply switched off (%s) and kept off%s. Check the board, then release it in the setup portal",
             board::to_string(why).data(), err == ESP_OK ? "" : " until the next start only, storage failed");
    stay_off(why, err == ESP_OK);
}

// Leave the actual rail state alone if a transition failed. Do not retry it blindly. Only next to a
// silent gas sensor, whose supply may be shorted, the rail must not stay on. Then the cut-off is
// also recorded, unless the silence was still short; a restart in progress is never recorded.
[[noreturn]] void stop_sensing(const char *reason)
{
    g_rail_fault = true;
    report_all_failed();
    const bool fault = !board::restarting() && !g_heater_shutdown.requested() &&
                       board::revision() == board::Revision::R2_0;
    if (g_gas_watch.silent()) {
        trip_heater_cutoff();
    }
    if (fault && (g_gas_watch.overdue() || (g_heater_lost && board::gas_heater_lost_again()))) {
        ESP_LOGE(kTag, "%s, gas sensor silent", reason);
        latch_off(board::SensorLatch::GasSilent);
    }
    ESP_LOGE(kTag, "%s, sensing suspended until reset", reason);
    for (;;) {
        esp_task_wdt_reset();
        vTaskDelay(kTick);
    }
}

void switch_rail_off(Bus &b)
{
    // The microphone's clocks first: stopped and held low before its supply goes (sensors/microphone.h).
    if (!mic::before_rail_off()) {
        stop_sensing("microphone stop failed");
    }
    if (b.bus.close() != ESP_OK) {
        stop_sensing("sensor bus release failed");
    }
    if (const esp_err_t err = board::set_sensor_rail(false); err != ESP_OK) {
        stop_sensing("sensor rail disable failed");
    }
    if (g_cutoff) {
        esp_timer_stop(g_cutoff);
    }
}

// Switches the sensor rail on and, after the sensors' power-up time, sets everything up again. Every
// sensor has had a power-on reset then: one that never answered has had its one recovery
// (sensors/recovery.h). About 1.5 s.
void switch_rail_on(Bus &b)
{
    if (const esp_err_t err = board::set_sensor_rail(true); err != ESP_OK) {
        stop_sensing("sensor rail enable failed");
    }
    wait_ms(kPowerUpMs);
    esp_task_wdt_reset();
    const bool responding = open_bus(b.bus);
    if (b.bus.is_open()) {
        init_sensors(b);
    }
    begin_sensor_session(b, responding);
    for (Health *h : b.watched()) {
        h->rail_cycled();
    }
    esp_task_wdt_reset();
}

// Recovery: switches the sensor rail off and on, and sets everything up again. Takes about 2.5 s.
bool cycle_rail(Bus &b)
{
    switch_rail_off(b);
    wait_ms(kRailOffMs);
    esp_task_wdt_reset();
    if (!g_rail.wanted()) {
        return false;
    }
    switch_rail_on(b);
    return true;
}

// Logs which sensors are stuck, then cycles the rail.
bool recover(Bus &b, const RailRecovery &recovery)
{
    char names[80] = {};
    std::size_t used = 0;
    for (const Health *h : std::as_const(b).watched()) {
        if (h->stuck() && used < sizeof(names)) {
            used += static_cast<std::size_t>(
                snprintf(names + used, sizeof(names) - used, "%s%s", used > 0 ? ", " : "", h->name()));
        }
    }
    if (b.mic_watched() && mic::stuck() && used < sizeof(names)) {
        used += static_cast<std::size_t>(snprintf(names + used, sizeof(names) - used, "%sICS-43434", used > 0 ? ", " : ""));
    }
    ESP_LOGW(kTag, "recovery %" PRIu32 ": %s not working; switching the sensor rail off and on",
             recovery.count(), b.bus.is_open() ? names : "sensor bus");
    return cycle_rail(b);
}

// One tick of the light sensor: read the measurement triggered in an earlier tick, then trigger the
// next one when its interval is up, or at once when the range changed. Each measurement takes at most
// 480 ms (sensors/veml6031.h); it is read a tick (1 s) after its trigger.
void step_veml6031(Bus &b, uint32_t tick, esp_log_level_t level)
{
    if (!g_parts.light_sensor || !g_settings.veml6031) {
        return;
    }
    if (!b.veml6031_ready) {
        const bool missing = b.veml6031_health.missing();
        if (tick % (missing ? kRetryMissingTicks : kRetryInitTicks) == 0) {
            b.veml6031_range.restart();
            b.veml6031_ready = init_veml6031(b.veml6031, b.veml6031_range.current(), missing);
            b.veml6031_schedule.started();
            if (!b.veml6031_ready) {
                b.veml6031_health.failed(SensorError::NotReady);
            }
        }
        return;
    }
    // Read in the tick after the trigger, trigger every interval (sensors/light_schedule.h).
    if (b.veml6031_schedule.read_due()) {
        const VemlRange range = b.veml6031_range.current();
        const auto raw = b.veml6031.read();
        if (!raw) {
            b.veml6031_health.failed(raw.error());
        } else {
            b.veml6031_health.ok();
            const LightSample sample = to_sample(range, *raw);
            {
                std::lock_guard<std::mutex> lock(g_snapshot_lock);
                g_snapshot.add_light(sample);
            }
            const uint32_t mlx = sample.visible_ulx ? static_cast<uint32_t>((*sample.visible_ulx + 500) / 1000) : 0;
            ESP_LOG_LEVEL_LOCAL(level, kTag, "VEML6031X00: %s lx (counts %u visible, %u IR at %s)",
                                sample.visible_ulx ? Milli(static_cast<int32_t>(mlx)).text : "saturated", raw->als,
                                raw->ir, RangeText(range).text);
            if (b.veml6031_range.update(*raw)) {
                ESP_LOGD(kTag, "VEML6031X00: range %s", RangeText(b.veml6031_range.current()).text);
                b.veml6031_schedule.range_changed();  // measure again at once with the new range
            }
        }
    }
    if (b.veml6031_schedule.trigger_due()) {
        const auto r = b.veml6031.trigger(b.veml6031_range.current());
        if (!r) {
            b.veml6031_health.failed(r.error());
        }
        b.veml6031_schedule.triggered(r.has_value());
    }
}

// Static, not on the task's stack: the drivers, the gas index states and the keeper.
Bus g_bus;
GasIndexTracker g_gas_indices;
RailRecovery g_recovery;

// Once a never-seen sensor has had its one rail recovery, probe it in
// place. A missing part must not interrupt audio or cycle healthy sensors.
void retry_missing_gas(Bus &b)
{
    if (!g_settings.sgp41 || !b.conditioning.failed || g_heater_shutdown.requested()) {
        return;
    }
    const bool armed = esp_timer_is_active(g_cutoff);
    if (!b.conditioning.can_reprobe(b.sgp41_health.missing(), armed, board::sensor_cutoff_requested()) ||
        !b.gas_retry.due(uptime_s(), kRetryMissingS)) {
        return;
    }
    if (!b.bus.probe(kSgp41.address) || !init_sgp41(b.sgp41)) {
        return;
    }
    if (!b.mic_pending() && b.mic_wanted()) {
        if (!mic::before_rail_off()) {
            stop_sensing("microphone stop failed before gas retry");
        }
        b.mic_wait = MicWait::GasRetry;
    }
    // The next tick takes the normal start path, arming a fresh deadline
    // before the first command. A serial number alone never marks health OK.
    b.conditioning = {};
}

// Whether the gas sensor is there this second: it gave a reading, or acknowledges its address (it is
// idle again at the end of the tick). A bus that cannot be opened or hangs counts as silence: a
// shorted supply can pull both lines down through the sensor. Also asked with the sensor switched off
// in the settings: its supply is on all the same.
bool gas_sensor_answers(Bus &b)
{
    if (g_gas_silent_test || !b.bus.is_open()) {
        return false;
    }
    if (g_settings.sgp41 && b.sgp41_health.state() == SensorState::Ok && b.sgp41_health.failures() == 0) {
        return true;
    }
    return b.bus.probe(kSgp41.address).has_value();
}

// One tick's measurements. True if the gas sensor returned a checked measurement.
bool measure(Bus &b, uint32_t tick)
{
    const bool bmp58x_missing = b.bmp58x_health.missing();
    if (g_settings.bmp58x && !b.bmp58x_ready &&
        tick % (bmp58x_missing ? kRetryMissingTicks : kRetryInitTicks) == 0) {
        b.bmp58x_ready = init_bmp58x(b.bmp58x, bmp58x_missing);
        if (!b.bmp58x_ready) {
            b.bmp58x_health.failed(SensorError::NotReady);
        }
    }

    // Start both measurements, wait once for the slower one, then read both.
    const SensorResult<void> sht45_started =
        g_settings.sht45 ? b.sht45.start_measurement() : SensorResult<void>{std::unexpected(SensorError::NotReady)};
    const SensorResult<void> bmp58x_started =
        b.bmp58x_ready ? b.bmp58x.start_measurement() : SensorResult<void>{std::unexpected(SensorError::NotReady)};
    if (g_settings.sht45 || b.bmp58x_ready) {
        wait_ms(kConversionMs);
    }

    const bool info = tick % kLogEveryTicks == 0;
    const esp_log_level_t level = info ? ESP_LOG_INFO : ESP_LOG_DEBUG;

    // This tick's SHT45 reading, kept as a plain value with a flag: read through one result
    // object that either held the reading or the start's error, -Os could not see that the
    // reading is only used where it exists and stopped the build (-Werror=maybe-uninitialized).
    Sht45Reading sht_reading{};
    bool sht_ok = false;
    if (!g_settings.sht45) {
        // Switched off: no reading, and the SGP41 gets the default compensation.
    } else if (!sht45_started) {
        b.sht45_health.failed(sht45_started.error());
    } else if (const SensorResult<Sht45Reading> sht = b.sht45.read_measurement()) {
        sht_reading = *sht;
        sht_ok = true;
        b.sht45_health.ok();
        {
            std::lock_guard<std::mutex> lock(g_snapshot_lock);
            g_snapshot.add_temperature_humidity(sht_reading.temperature_mc, sht_reading.humidity_mpercent);
        }
        ESP_LOG_LEVEL_LOCAL(level, kTag, "SHT45: %s C, %s %%RH",
                            Milli(sht_reading.temperature_mc).text, Milli(sht_reading.humidity_mpercent).text);
    } else {
        b.sht45_health.failed(sht.error());
    }
    if (g_settings.sht45 && !sht_ok) {
        std::lock_guard<std::mutex> lock(g_snapshot_lock);
        g_snapshot.failed_temperature_humidity(b.sht45_health.failures_total());
    }

    if (b.bmp58x_ready) {
        const SensorResult<Bmp58xReading> bmp = bmp58x_started
            ? b.bmp58x.read_measurement() : SensorResult<Bmp58xReading>{std::unexpected(bmp58x_started.error())};
        if (bmp) {
            b.bmp58x_health.ok();
            b.last_pressure_milli_pa = bmp->pressure_milli_pa;
            {
                std::lock_guard<std::mutex> lock(g_snapshot_lock);
                g_snapshot.add_pressure(bmp->pressure_milli_pa, bmp->temperature_mc);
            }
            ESP_LOG_LEVEL_LOCAL(level, kTag, "BMP58x: %s hPa (die %s C)",
                                Milli(bmp->pressure_milli_pa / 100).text, Milli(bmp->temperature_mc).text);
        } else {
            b.bmp58x_health.failed(bmp.error());
            if (bmp.error() == SensorError::Restarted) {
                b.bmp58x_ready = false;  // set up again above, without touching the other sensors
            }
        }
    }

    step_veml6031(b, tick, level);

    // After the SHT45, whose reading of this tick compensates it.
    const bool sampled = g_settings.sgp41 &&
                         step_sgp41(b.sgp41, g_gas_indices, b.sgp41_health, b.conditioning,
                                    sht_ok ? &sht_reading : nullptr, level);

    retry_missing_gas(b);
    release_microphone(b);

    // Last in the tick, so that even the first shot gets the pressure just read.
    switch (g_settings.scd41) {
    case Scd41Mode::Off:
        break;
    case Scd41Mode::SingleShot:
        step_scd41(b.scd41, b.scd41_schedule, b.scd41_health, tick, b.last_pressure_milli_pa);
        break;
    case Scd41Mode::LowPower:
    case Scd41Mode::Periodic:
        step_scd41_periodic(b.scd41, b.scd41_watch, b.scd41_health, tick, b.last_pressure_milli_pa);
        break;
    }
    return sampled;
}

// A weak charger takes the CO2 sensor's current peaks away (board/load_plan.h). Without the long wait after
// the stop command: the gas sensor's heater may be in its timed phase. The next start comes ten ticks later.
// The self-calibration's settings stay as they are until the next start of the unit.
void follow_load_plan(Bus &b, uint32_t tick, bool measuring)
{
    if (const Scd41Mode mode = co2_mode(g_configured, board::loads_off()); mode != g_settings.scd41) {
        // Refused while a single shot runs: again in the next tick, but not for ever with a dead sensor.
        constexpr unsigned kStopTries = 10;
        if (measuring && !b.scd41.stop_periodic_measurement() && ++b.scd41_stop_failures < kStopTries) {
            return;
        }
        b.scd41_stop_failures = 0;
        g_settings.scd41 = mode;
        b.scd41_watch = PeriodicWatch(PeriodicWatch::kLowPowerGiveUpTicks);
        b.scd41_watch.start_failed(tick);
        {
            std::lock_guard<std::mutex> lock(g_snapshot_lock);
            g_snapshot.set_co2_max_age(mode == Scd41Mode::Off ? 0 : co2_max_age_s(g_settings));
        }
        ESP_LOGW(kTag, "SCD41: %s, the charger is too weak", mode == Scd41Mode::Off ? "off" : "only every 30 s");
    }
    const board::LoadMask on = measuring ? co2_loads(g_settings) : board::LoadMask{0};
    board::load_active(on, true);
    board::load_active(static_cast<board::LoadMask>((board::load::kCo2 | board::load::kFastCo2) & ~on), false);
}

void task(void *)
{
    // Watched by the task watchdog: a tick that hangs for 20 s restarts the device (core dump).
    ESP_ERROR_CHECK(esp_task_wdt_add(nullptr));
    if (const auto latch = board::sensor_latch(); latch != board::SensorLatch::None || board::loads_held()) {
        g_chip_temperature.start();
        stay_off(latch, true);
    }
    wait_for_power_up();
    const std::string_view scd41_mode = scd41_mode_name(g_settings.scd41);
    ESP_LOGI(kTag, "settings: SHT45 %s, SCD41 %.*s (a value every %" PRIu32 " s), SGP41 %s, BMP58x %s",
             g_settings.sht45 ? "on" : "off", static_cast<int>(scd41_mode.size()), scd41_mode.data(),
             scd41_period_s(g_settings), g_settings.sgp41 ? "on" : "off", g_settings.bmp58x ? "on" : "off");
    if (g_parts.light_sensor) {
        const std::string_view gain = light_gain_name(g_settings.veml6031_gain);
        const std::string_view time = light_integration_name(g_settings.veml6031_integration);
        ESP_LOGI(kTag, "settings: VEML6031X00 %s (every %u s, gain %.*s, integration time %.*s)",
                 g_settings.veml6031 ? "on" : "off", static_cast<unsigned>(g_settings.veml6031_interval_s),
                 static_cast<int>(gain.size()), gain.data(), static_cast<int>(time.size()), time.data());
    }
    if (g_parts.microphone) {
        ESP_LOGI(kTag, "settings: ICS-43434 %s (%u Hz, offset %s dB)", g_settings.ics43434 ? "on" : "off",
                 static_cast<unsigned>(g_settings.ics43434_rate_hz),
                 format_offset_db(g_settings.ics43434_offset_tenths_db).text);
    }

    const bool responding = open_bus(g_bus.bus);
    // A response is evidence of island power, not proof of the microphone's local supply.
    if (g_bus.bus.is_open()) {
        init_sensors(g_bus);
    }
    begin_sensor_session(g_bus, responding);
    if (rtc_memory_survived() && g_gas_indices.restore(g_rtc_voc, esp_rtc_get_time_us())) {
        ESP_LOGI(kTag, "SGP41: VOC baseline taken over from before the reset");
    } else {
        g_rtc_voc = {};
        ESP_LOGI(kTag, "SGP41: no saved VOC baseline, learning the room (about 3 hours)");
    }
    g_chip_temperature.start();

    TickType_t last_wake = xTaskGetTickCount();
    bool rail_on = true;
    bool heater_confirmed = false;
    for (uint32_t tick = 1;; ++tick) {
        // Keep the first transition timing. For recurring commands allow
        // one tick of rounding per wait so it does not accumulate as drift.
        const bool converting = g_settings.sht45 || g_bus.bmp58x_ready;
        int64_t prep_us = converting ? kConversionMs * 1000 : 0;
        if (g_bus.conditioning.measuring) {
            prep_us += converting ? 2 * kRtosTickUs : kRtosTickUs;
        }
        const auto wake = g_bus.conditioning.raw_wake_us(esp_timer_get_time(), prep_us);
        if (rail_on && g_bus.bus.is_open() && wake) {
            wait_until_us(*wake);
        } else {
            vTaskDelayUntil(&last_wake, kTick);
        }
        // Even without gas sensing, never replay a backlog of bus cycles.
        last_wake = xTaskGetTickCount();
        esp_task_wdt_reset();

        if (board::sensor_cutoff_requested()) {
            stop_sensing("emergency sensor cutoff");
        }
        if (const bool wanted = g_rail.wanted(); wanted != rail_on) {
            rail_on = wanted;
            if (wanted) {
                ESP_LOGI(kTag, "sensor rail on again (measuring command); setting the sensors up");
                switch_rail_on(g_bus);
                g_gas_watch.cycled();
            } else {
                ESP_LOGI(kTag, "sensor rail off (measuring command); sensors paused until it is on again");
                switch_rail_off(g_bus);
            }
            last_wake = xTaskGetTickCount();  // no burst of ticks to catch up afterwards
        }

        if (board::sensor_cutoff_requested()) {
            stop_sensing("emergency sensor cutoff during rail transition");
        }
        g_rail.complete(rail_on);
        follow_load_plan(g_bus, tick, rail_on && g_bus.bus.is_open());
        const bool sampled = rail_on && g_bus.bus.is_open() && measure(g_bus, tick);
        if (board::sensor_cutoff_requested()) {
            stop_sensing("emergency sensor cutoff during measurement");
        }
        if (!sampled) {
            g_gas_indices.missed();
        }
        if (const auto chip_mc = g_chip_temperature.read()) {
            std::lock_guard<std::mutex> lock(g_snapshot_lock);
            g_snapshot.add_chip_temperature(*chip_mc);
        }

        {
            const SensorCounters counters{g_bus.sht45_health.failures_total(), g_bus.scd41_health.failures_total(),
                                          g_bus.sgp41_health.failures_total(), g_bus.bmp58x_health.failures_total(),
                                          g_bus.veml6031_health.failures_total(), g_recovery.count()};
            std::lock_guard<std::mutex> lock(g_snapshot_lock);
            g_snapshot.set_counters(counters);
        }

        if (!rail_on) {
            // Nothing to watch: no sensor fault, no recovery.
            g_working = true;
            g_status = pack(g_bus.all_off());
            continue;
        }
        if (!heater_confirmed && g_bus.conditioning.measuring) {
            heater_confirmed = true;
            board::gas_heater_confirmed();
        }
        const bool stuck = g_bus.any_stuck();
        g_working = !stuck && !g_bus.any_missing();
        g_status = pack(g_bus.status());
        if (board::revision() == board::Revision::R2_0) {
            const auto action = g_gas_watch.feed(gas_sensor_answers(g_bus), uptime_s());
            if (action != GasWatch::Action::None && board::sensor_cutoff_requested()) {
                continue;  // a restart, or the heater deadline: handled at the top of the loop
            }
            if (action == GasWatch::Action::Latch) {
                // Without any sensor it is not the gas sensor's own fault. The test speaks for the gas
                // sensor alone.
                const bool others = g_gas_silent_test || (g_bus.bus.is_open() &&
                                                          known_device_responds(g_bus.bus, expected_devices()));
                switch_rail_off(g_bus);  // records and stays off by itself if a step fails
                latch_off(others ? board::SensorLatch::GasSilent : board::SensorLatch::AllSilent);
            }
            if (action == GasWatch::Action::Cycle) {
                ESP_LOGW(kTag, "gas sensor silent for %" PRIu32 " s; switching the sensor rail off and on once",
                         GasWatch::kSilentReadings);
                g_recovery.cycled(uptime_s());
                rail_on = cycle_rail(g_bus);
                g_gas_watch.cycled();
                last_wake = xTaskGetTickCount();
                continue;
            }
        }
        if (g_recovery.due(uptime_s(), stuck, g_bus.all_working())) {
            rail_on = recover(g_bus, g_recovery);
            g_gas_watch.cycled();
            last_wake = xTaskGetTickCount();  // no burst of ticks to catch up afterwards
        }
    }
}

}  // namespace

bool working() { return g_working && !board::sensor_cutoff_requested(); }

void set_sensor_rail(bool on) { g_rail.request(on); }

void test_gas_silent(bool on)
{
    g_gas_silent_test = on;
    ESP_LOGW(kTag, "test: the gas sensor %s", on ? "counts as silent" : "counts as it answers again");
}

bool sensor_rail_applied(bool actual) { return g_rail.applied(actual); }

bool rail_fault() { return g_rail_fault || board::sensor_cutoff_requested(); }

SensorSnapshot take_snapshot()
{
    SensorSnapshot s;
    {
        std::lock_guard<std::mutex> lock(g_snapshot_lock);
        s = g_snapshot.take(uptime_s());
    }
    if (mic::running() && !board::sensor_cutoff_requested()) {
        const mic::SoundLevels levels = mic::take_levels();
        s.sound_leq_mdb = levels.leq_mdb;
        s.sound_max_mdb = levels.max_mdb;
    }
    s.status = unpack(g_status);
    return s;
}

esp_err_t start_task(const SensorSettings &settings)
{
    g_configured = settings;
    g_settings = settings;
    g_settings.scd41 = co2_mode(settings, board::loads_off());
    g_parts = board::parts(board::revision());
    g_bus.veml6031_range = Veml6031Range(range_setting(settings));
    g_bus.veml6031_schedule = LightSchedule(settings.veml6031_interval_s);
    {
        std::lock_guard<std::mutex> lock(g_snapshot_lock);
        g_snapshot.set_co2_max_age(co2_max_age_s(g_settings));
    }
    if (g_settings.sgp41) {
        esp_timer_create_args_t args{};
        args.callback = board::heater_cutoff_isr;
        args.dispatch_method = ESP_TIMER_ISR;
        args.name = "sgp_cutoff";
        ESP_RETURN_ON_ERROR(esp_timer_create(&args, &g_cutoff), kTag, "heater cutoff");
        ESP_RETURN_ON_ERROR(esp_register_shutdown_handler(stop_conditioning_on_restart), kTag, "heater shutdown");
    }
    const BaseType_t ok = xTaskCreate(task, "sensors", kStackBytes, nullptr, kPriority, nullptr);
    ESP_RETURN_ON_FALSE(ok == pdPASS, ESP_ERR_NO_MEM, kTag, "task create");
    return ESP_OK;
}

}  // namespace sensors
