#include "board/board.h"
#include "board/adc_frame.h"
#include "board/cut_ramp.h"
#include "board/load_interlock.h"
#include "board/start_guard.h"
#include "board/supply_sag.h"
#include "supply_store.h"
#include "usb_lines.h"

#include <algorithm>
#include <atomic>
#include <cinttypes>
#include <cstddef>
#include <cstdio>
#include <ctime>
#include <type_traits>
#include <utility>
#include <mutex>
#include <optional>

#include "driver/gpio.h"
#include "driver/usb_serial_jtag.h"
#include "esp_attr.h"
#include "esp_system.h"
#include "esp_adc/adc_cali.h"
#include "esp_adc/adc_cali_scheme.h"
#include "esp_adc/adc_continuous.h"
#include "esp_attr.h"
#include "esp_check.h"
#include "esp_cpu.h"
#include "esp_log.h"
#include "esp_rom_gpio.h"
#include "esp_rom_sys.h"
#include "esp_timer.h"
#include "nvs.h"
#include "soc/gpio_pins.h"
#include "soc/gpio_reg.h"
#include "soc/gpio_sig_map.h"
#include "soc/io_mux_reg.h"
#include "soc/lp_aon_reg.h"
#include "soc/soc_caps.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

namespace board {

namespace {

constexpr const char *kTag = "board";

// Time for the internal pull (about 45 kOhm) to charge an open pin: a few picofarads settle in
// well under a microsecond; this leaves room for a long trace or a probe on the pin.
constexpr uint32_t kIdSettleUs = 100;

Revision g_revision = Revision::Unknown;
const PinMap *g_pins = &kPinsUnknown;
std::atomic<bool> g_sensor_rail_on{false};
std::atomic<SensorLatch> g_sensor_latch{SensorLatch::None};
// Keep interrupt-side publication to a single native store. GPIO holds
// protect against work already in flight when the interrupt arrives.
uint32_t g_heater_trip = 0;
bool heater_tripped() { return __atomic_load_n(&g_heater_trip, __ATOMIC_ACQUIRE) != 0; }
std::atomic<bool> g_restarting{false};
bool enables_blocked() { return heater_tripped(); }
portMUX_TYPE g_enable_lock = portMUX_INITIALIZER_UNLOCKED;
int64_t g_sensor_rail_on_since_us = 0;
bool g_qwiic_rail_on = false;
std::atomic<bool> g_radar_supply_on{false};
std::mutex g_radar_mutex;  // serialize changes to the switched radar output and the radar's lines
std::atomic<uint8_t> g_radar_pause{0};  // RadarPause bits; changed under g_radar_mutex
bool g_radar_resume = false;            // under g_radar_mutex: on again after the pause
struct RadarListening {
    bool on = false;
    bool pull_up = false;
    bool operator==(const RadarListening &) const = default;
};
std::optional<RadarListening> g_radar_listening;  // under g_radar_mutex; nullopt: the line was released
std::atomic<SourceCurrent> g_source{SourceCurrent::Unknown};
std::atomic<PowerMode> g_mode{PowerMode::Restricted};
std::atomic<bool> g_no_radar{false};
std::atomic<bool> g_host_seen{false};
// No flash writes on a collapsing supply. Only trust retained tags on the matching reset path.
// Older rollback images read the first word. Separate RTC variables can be
// reordered by the compiler, so append diagnostics inside the same allocation.
struct RetainedPower {
    PowerHistory history;
    CcWithdrawal withdrawal;
    // How long the unit has run on its load plan since it last lost its power, and the inverse as a check.
    uint32_t run_s;
    uint32_t run_check;
    uint32_t power_lost;  // kPowerLost: plan_loads() has not counted the last loss of power yet
    uint32_t cutting;     // kCutting: written right before a cut-off
};
constexpr uint32_t kPowerLost = 0x504c4f53;
constexpr uint32_t kCutting = 0x43555421;
static_assert(std::is_trivially_default_constructible_v<RetainedPower> &&
              std::is_trivially_copyable_v<RetainedPower> && std::is_standard_layout_v<RetainedPower>);
static_assert(offsetof(RetainedPower, history) == 0 && offsetof(RetainedPower, withdrawal) == 4);
RTC_NOINIT_ATTR RetainedPower g_retained_power;
char g_previous_cc[160]{};
std::atomic<bool> g_wifi_started{false};
portMUX_TYPE g_cc_lock = portMUX_INITIALIZER_UNLOCKED;
CcDiagnostics g_cc;
std::atomic<PowerHistory> g_recovery{PowerHistory::Clear};
RecoveryWindow g_window;  // owned by the source task, like the two below
QuietTimer g_quiet;
int64_t g_last_poll_us = 0;
std::atomic<SourceCurrent> g_stable{SourceCurrent::Unknown};
adc_continuous_handle_t g_adc = nullptr;
adc_cali_handle_t g_adc_cali = nullptr;
adc_channel_t g_cc_channel{};
// The input current on IO2 (board/input_current.h). Without a calibration handle there is no reading.
adc_cali_handle_t g_input_cali = nullptr;
adc_channel_t g_input_channel{};
InputWatch g_input_watch;  // source task only, like the next one
uint32_t g_input_mean_ma = 0;
struct InputTotals {
    InputStats interval;
    std::optional<uint32_t> highest_mean_ma;
};
InputTotals g_input;  // under g_cc_lock
std::atomic<uint16_t> g_input_limit_ma{kDefaultInputLimitMa};
std::atomic<uint16_t> g_input_set_limit_ma{kDefaultInputLimitMa};  // the setting, while a test limit is active
std::atomic<bool> g_input_test_limit{false};
std::atomic<bool> g_input_window_restart{false};  // a test limit counts ten new seconds
std::atomic<bool> g_cut_off_requested{false};
std::atomic<InputPath> g_input_path{InputPath::Unchecked};
std::atomic<bool> g_clock_set{false};
CutOffRecord g_cut_off;   // the copy of the record in flash
std::mutex g_cut_mutex;   // held from reading g_cut_off to storing its successor
std::atomic<bool> g_loads_held{false};
constexpr const char *kCutOffKey = "cut_off";

constexpr gpio_num_t gpio(int pin) { return static_cast<gpio_num_t>(pin); }
constexpr uint64_t bit(int pin) { return 1ULL << pin; }

// Output with a defined level from the first moment: the level is latched before the
// output driver is enabled, so the pin never glitches to the other state.
esp_err_t config_output(int pin, bool level)
{
    ESP_RETURN_ON_ERROR(gpio_set_level(gpio(pin), level ? 1 : 0), kTag, "set level IO%d", pin);
    gpio_config_t cfg{};
    cfg.pin_bit_mask = bit(pin);
    cfg.mode = GPIO_MODE_OUTPUT;
    cfg.pull_up_en = GPIO_PULLUP_DISABLE;
    cfg.pull_down_en = GPIO_PULLDOWN_DISABLE;
    cfg.intr_type = GPIO_INTR_DISABLE;
    return gpio_config(&cfg);
}

// Driven low without reserving the pin: for lines another driver takes over later. gpio_config()
// reserves every output pin (esp_gpio_reserve() in ESP-IDF 6.1.1's gpio.c), and the I2S driver warns
// "GPIO n is not usable, maybe conflict with others" when it reserves a pin that already is
// (i2s_common.c, i2s_output_gpio_reserve()); gpio_set_direction() does not reserve. The level is
// latched before the output is enabled, so the pin never glitches high.
esp_err_t hold_low_unreserved(int pin)
{
    ESP_RETURN_ON_ERROR(gpio_set_level(gpio(pin), 0), kTag, "set level IO%d", pin);
    ESP_RETURN_ON_ERROR(gpio_set_pull_mode(gpio(pin), GPIO_FLOATING), kTag, "pulls IO%d", pin);
    return gpio_set_direction(gpio(pin), GPIO_MODE_OUTPUT);
}

// Plain inputs without internal pulls: neither drives nor feeds anything.
esp_err_t release_pins(int sda, int scl)
{
    gpio_config_t cfg{};
    cfg.pin_bit_mask = bit(sda) | bit(scl);
    cfg.mode = GPIO_MODE_INPUT;
    cfg.pull_up_en = GPIO_PULLUP_DISABLE;
    cfg.pull_down_en = GPIO_PULLDOWN_DISABLE;
    cfg.intr_type = GPIO_INTR_DISABLE;
    return gpio_config(&cfg);
}

// CC_SENSE: ADC1 at 2.5 dB of attenuation, the chip's range of 0 to 1.3 V with a total error of
// +-12 mV under the Wi-Fi-off conditions of ESP32-C6 v1.6 table 5-6, ATTEN1. The
// thresholds in source_current.h are laid out for this range. Not the next one (6 dB, 0 to 1.9 V,
// +-23 mV, set until 2026-12-12): with it a source at the edge of its class can read as the
// neighbouring one. The same value goes to the channel and to the calibration. Readings in mV
// through the chip's curve-fitting calibration.
constexpr adc_atten_t kCcAtten = ADC_ATTEN_DB_2_5;

esp_err_t calibrate(adc_unit_t unit, adc_channel_t channel, adc_cali_handle_t &handle)
{
    adc_cali_curve_fitting_config_t cfg{};
    cfg.unit_id = unit;
    cfg.chan = channel;
    cfg.atten = kCcAtten;
    cfg.bitwidth = ADC_BITWIDTH_DEFAULT;
    return adc_cali_create_scheme_curve_fitting(&cfg, &handle);
}

// Both channels in one pattern (board/adc_frame.h): the ADC has a single converter. IO2 has the same
// range as CC_SENSE: 2.2 A at the highest gain are 0.73 V.
static_assert(sizeof(adc_digi_output_data_t) == sizeof(uint32_t) && SOC_ADC_DIGI_RESULT_BYTES == sizeof(uint32_t));
constexpr uint32_t kAdcFrameBytes = kAdcFrame * sizeof(uint32_t);

esp_err_t setup_adc()
{
    adc_unit_t unit{};
    ESP_RETURN_ON_ERROR(adc_continuous_io_to_channel(kBoardIdPin, &unit, &g_input_channel), kTag, "input current channel");
    ESP_RETURN_ON_ERROR(adc_continuous_io_to_channel(g_pins->cc_sense, &unit, &g_cc_channel), kTag, "CC_SENSE channel");
    ESP_RETURN_ON_ERROR(calibrate(unit, g_cc_channel, g_adc_cali), kTag, "CC_SENSE calibration");
    if (calibrate(unit, g_input_channel, g_input_cali) != ESP_OK) {
        // The unit still runs: U15's own 2 A limit does not need the processor.
        g_input_cali = nullptr;
        ESP_LOGE(kTag, "input current reading unavailable");
    }
    // Room for four frames, whole ones only, so that a frame is never split. If the task falls behind
    // and they are all full, the driver drops one or more of them for the next one.
    adc_continuous_handle_cfg_t handle_cfg{};
    handle_cfg.max_store_buf_size = 4 * kAdcFrameBytes;
    handle_cfg.conv_frame_size = kAdcFrameBytes;
    handle_cfg.flags.flush_pool = 1;
    ESP_RETURN_ON_ERROR(adc_continuous_new_handle(&handle_cfg, &g_adc), kTag, "ADC");
    std::array<adc_digi_pattern_config_t, 2 * kAdcPatternEach> pattern{};
    for (std::size_t i = 0; i < pattern.size(); ++i) {
        pattern[i].atten = kCcAtten;
        pattern[i].channel = static_cast<uint8_t>(i < kAdcPatternEach ? g_input_channel : g_cc_channel);
        pattern[i].unit = static_cast<uint8_t>(unit);
        pattern[i].bit_width = SOC_ADC_DIGI_MAX_BITWIDTH;
    }
    adc_continuous_config_t cfg{};
    cfg.pattern_num = pattern.size();
    cfg.adc_pattern = pattern.data();
    cfg.sample_freq_hz = kAdcRateHz;
    cfg.conv_mode = ADC_CONV_SINGLE_UNIT_1;
    return adc_continuous_config(g_adc, &cfg);
}

// The next ten milliseconds of readings. nullopt if none came for some 25 ms, or the driver failed.
std::optional<AdcFrame> read_adc()
{
    static std::array<uint32_t, kAdcFrame> words;  // source task only
    uint32_t bytes = 0;
    if (adc_continuous_read(g_adc, reinterpret_cast<uint8_t *>(words.data()), kAdcFrameBytes, &bytes, 30) != ESP_OK) {
        return std::nullopt;
    }
    return parse_adc_frame(std::span(words).first(bytes / sizeof(uint32_t)), g_cc_channel, g_input_channel);
}

// After a missing frame: DMA stops for good if its buffers were ever all full. The delay lets other tasks run
// even if the ADC does not start again.
void restart_adc()
{
    (void)adc_continuous_stop(g_adc);
    (void)adc_continuous_start(g_adc);
    vTaskDelay(1);
}

struct InputReading {
    int mean_mv = 0;
    InputInterval range;
};

std::optional<InputReading> input_reading(const AdcFrame &frame)
{
    int low = 0;
    int high = 0;
    InputReading r;
    if (g_input_cali == nullptr || frame.input_count == 0 ||
        adc_cali_raw_to_voltage(g_input_cali, frame.input_min, &low) != ESP_OK ||
        adc_cali_raw_to_voltage(g_input_cali, frame.input_mean(), &r.mean_mv) != ESP_OK ||
        adc_cali_raw_to_voltage(g_input_cali, frame.input_max, &high) != ESP_OK) {
        return std::nullopt;
    }
    r.range = {input_ma(low), input_ma(r.mean_mv), input_ma(high)};
    return r;
}

// With g_cut_mutex held.
esp_err_t store_cut_off(const CutOffRecord &record)
{
    const esp_err_t err = supply_store::write_record(kCutOffKey, &record, sizeof(record));
    if (err == ESP_OK) {
        g_cut_off = record;
    } else {
        ESP_LOGE(kTag, "record of the cut-off not stored: %s", esp_err_to_name(err));
    }
    return err;
}

// Never average different classes into an apparently valid advertisement.
CcPoll cc_poll(const AdcFrame &frame)
{
    CcPoll poll{};
    for (unsigned i = 0; i < frame.cc_count; ++i) {
        if (adc_cali_raw_to_voltage(g_adc_cali, frame.cc[i], &poll.mv[i]) != ESP_OK) {
            break;
        }
        ++poll.count;
    }
    return poll;
}

SourceTracker g_tracker;  // owned by the watch task

SagWatch g_sag;  // source task only
std::atomic<bool> g_charger_found{false};
std::atomic<LoadMask> g_loads_off{0};
std::atomic<LoadMask> g_loads_active{0};  // without the radar
std::atomic<bool> g_charger_weak{false};
std::atomic<bool> g_sag_loaded{false};  // the loads may be on, on a supply whose sag can be read
std::atomic<int> g_sag_worst{-1};       // in tenths of a per cent; -1: no reading

esp_err_t set_radar_supply_locked(bool on);

// A CPU restart can leave I2S and GPIO running. Use the same latched
// isolation as the heater deadline, even when gas sensing is disabled.
void stop_loads_on_restart()
{
    g_restarting = true;
    portENTER_CRITICAL(&g_enable_lock);
    heater_cutoff_isr(nullptr);
    portEXIT_CRITICAL(&g_enable_lock);
}

[[noreturn]] void shed_and_restart(const CcPoll &poll, bool wifi)
{
    const auto previous = g_mode.exchange(PowerMode::Restricted);
    // Only one retry per power cycle. Never transfer a USB-C grant to a default port.
    g_retained_power.history = on_withdrawal(g_recovery.load(), previous, g_host_seen.load());
    stop_loads_on_restart();
    // Save only after both rails have been commanded off. Format on the next boot.
    g_retained_power.withdrawal = {CcWithdrawal::kTag, poll, wifi, g_host_seen.load(), previous};
    esp_restart();
}

// Raises IO2 as board/cut_ramp.h describes and leaves it high. From RAM and without interrupts, because a
// pulse that lasts some microseconds longer would be a jump. The level is latched high already; only the
// output is switched. Not inlined: it would follow its caller into flash.
void NOINLINE_ATTR IRAM_ATTR raise_board_id_pin(uint32_t cycles_per_us)
{
    constexpr uint32_t kPin = 1U << kBoardIdPin;
    const uint32_t whole = whole_period(cycles_per_us);
    const uint32_t period = whole >> 8U;
    portENTER_CRITICAL(&g_enable_lock);
    uint32_t start = esp_cpu_get_cycle_count();
    for (uint32_t width = first_pulse(cycles_per_us); width < whole; width = next_pulse(width)) {
        REG_WRITE(GPIO_ENABLE_W1TS_REG, kPin);
        const uint32_t on = esp_cpu_get_cycle_count();
        while (esp_cpu_get_cycle_count() - on < (width >> 8U)) {
        }
        REG_WRITE(GPIO_ENABLE_W1TC_REG, kPin);
        while (esp_cpu_get_cycle_count() - start < period) {
        }
        start += period;
    }
    REG_WRITE(GPIO_ENABLE_W1TS_REG, kPin);
    portEXIT_CRITICAL(&g_enable_lock);
}

// Switches the unit off through U15: IO2 high lifts its current signal above the trip point at any
// load, slowly, so that U15 stays off. The loads go off and the record is written first, because nothing
// runs afterwards. IO2 is never driven low: that would raise U15's own limit to 2.4 to 3.0 A. Nothing else
// drives IO2; the board ID is read with the chip's pulls alone (finding F402). With `switch_off` false U15
// is known not to stay off, and the unit only restarts with its loads held off.
[[noreturn]] void cut_off_now(CutReason reason, uint32_t mean_ma, bool switch_off)
{
    stop_loads_on_restart();
    CutOffRecord record;
    esp_err_t stored = ESP_OK;
    {
        std::lock_guard lock(g_cut_mutex);
        record = cut_off(g_cut_off, reason, mean_ma, g_input_limit_ma.load(),
                         g_clock_set ? static_cast<int64_t>(time(nullptr)) : 0);
        record.failed = switch_off ? 0 : CutOffRecord::kStillRunning;
        stored = store_cut_off(record);
    }
    ESP_LOGE(kTag, "input current: %s, mean %" PRIu32 " mA, limit %u mA: %s", to_string(reason).data(), mean_ma,
             static_cast<unsigned>(record.limit_ma),
             switch_off ? "switching the unit off" : "restarting with the loads off");
    if (switch_off) {
        g_retained_power.cutting = kCutting;
        // An input until the first pulse, with the level already high behind it.
        esp_err_t driven = release_pins(kBoardIdPin, kBoardIdPin);
        if (driven == ESP_OK) {
            driven = gpio_set_level(gpio(kBoardIdPin), 1);
        }
        if (driven == ESP_OK) {
            (void)gpio_set_drive_capability(gpio(kBoardIdPin), GPIO_DRIVE_CAP_0);
            raise_board_id_pin(esp_rom_get_cpu_ticks_per_us());
        }
        vTaskDelay(pdMS_TO_TICKS(2000));
        // Still here: U15 did not switch off. Let go of the pin and start again with the loads off.
        (void)release_pins(kBoardIdPin, kBoardIdPin);
        ESP_LOGE(kTag, "the input switch did not switch off (%s); restarting with the loads off",
                 esp_err_to_name(driven));
        record.failed = CutOffRecord::kStillRunning;
        g_retained_power.cutting = 0;
    }
    if (!switch_off && stored == ESP_OK) {
        esp_restart();
    }
    std::lock_guard lock(g_cut_mutex);
    (void)store_cut_off(record);
    esp_restart();
}

void watch_input_once(const std::optional<InputReading> &reading, int64_t now_us)
{
    // IO2 does not reach U15: no reading, and never drive the pin.
    if (faulty(g_input_path)) {
        return;
    }
    if (g_input_cali == nullptr) {
        if (g_cut_off_requested) {
            cut_off_now(CutReason::Command, 0, true);
        }
        return;
    }
    if (g_input_window_restart.exchange(false)) {
        g_input_watch = InputWatch{};
    }
    const auto mean = g_input_watch.feed(reading ? std::optional<int>(reading->mean_mv) : std::nullopt, now_us);
    if (mean) {
        g_input_mean_ma = *mean;
    }
    portENTER_CRITICAL(&g_cc_lock);
    if (reading) {
        g_input.interval.add(reading->range);
    }
    if (mean) {
        g_input.highest_mean_ma = std::max(g_input.highest_mean_ma.value_or(0), *mean);
    }
    portEXIT_CRITICAL(&g_cc_lock);
    if (g_cut_off_requested) {
        cut_off_now(CutReason::Command, g_input_mean_ma, true);
    }
    if (!mean || *mean <= g_input_limit_ma.load() || g_restarting || g_input_window_restart) {
        return;
    }
    if (g_input_test_limit) {
        cut_off_now(CutReason::TestLimit, *mean, true);
    }
    OverLimit action = OverLimit::Nothing;
    {
        std::lock_guard lock(g_cut_mutex);
        action = over_limit(g_cut_off);
    }
    if (action != OverLimit::Nothing) {
        cut_off_now(CutReason::Limit, *mean, action == OverLimit::CutOff);
    }
}

// A supply that sags too far loses the next load here, before the input switch opens. Nothing is written:
// that would stop the processor in the worst moment. tend_load_plan() does it.
void watch_sag_once(const CcPoll &poll, int64_t now_us)
{
    std::optional<int> sum;
    if (poll.reading() == SourceCurrent::Default) {
        sum = poll.mv[0] + poll.mv[1] + poll.mv[2] + poll.mv[3];
    }
    const bool weak = g_sag.feed(sum, g_sag_loaded.load(), now_us);
    g_sag_worst = g_sag.worst_permille().value_or(-1);
    if (!weak || g_restarting) {
        return;
    }
    g_charger_weak = true;
    // With the charger ticked in the portal, somebody has vouched for it: only reported.
    if (!g_charger_found) {
        return;
    }
    const LoadMask active = g_loads_active.load() | (g_radar_supply_on ? load::kRadar : LoadMask{0});
    const LoadMask next = after_sag(g_loads_off.load(), active);
    g_loads_off |= next;
    if (next == load::kRadar) {
        (void)set_radar_supply(false);  // after the mask, which keeps anybody from switching it on again
    }
}

// A suspended host can stop sending frames. Remember any host seen since reset.
void watch_source_once(const CcPoll &poll)
{
    if (usb_serial_jtag_is_connected()) {
        g_host_seen = true;
    }
    const bool wifi = g_wifi_started.load();
    const auto reading = poll.reading();
    // Admission, the recovery window and withdrawal all use the settled class (source_current.h):
    // a charger's messages can spoil single readings.
    const auto now = g_tracker.feed(reading);
    const int64_t now_us = esp_timer_get_time();
    g_stable = g_window.feed(now, now_us);
    g_source = now;
    const auto mode = g_mode.load();
    if (mode != PowerMode::Restricted && !still_powered(mode, now, g_host_seen.load(), g_no_radar.load())) {
        shed_and_restart(poll, wifi);
    }
    if (g_quiet.feed(mode, now_us)) {
        g_recovery = PowerHistory::Clear;
        g_retained_power.history = PowerHistory::Clear;
    }
    const auto gap_ms = g_last_poll_us == 0 ? 0U : static_cast<uint32_t>((now_us - g_last_poll_us) / 1000);
    g_last_poll_us = now_us;
    portENTER_CRITICAL(&g_cc_lock);
    (wifi ? g_cc.wifi : g_cc.startup).record(poll, reading);
    g_cc.longest_gap_ms = std::max(g_cc.longest_gap_ms, gap_ms);
    portEXIT_CRITICAL(&g_cc_lock);
}

// The mean of IO2 in the frame after `skip` others, in mV. The skipped ones cover the settling (up to 12 ms
// if R22 is open) and frames from before the last change that may still be queued.
std::optional<int> input_after(unsigned skip)
{
    for (; skip > 0; --skip) {
        if (!read_adc()) {
            restart_adc();
        }
    }
    const auto frame = read_adc();
    if (!frame) {
        restart_adc();
    }
    const auto reading = frame ? input_reading(*frame) : std::nullopt;
    return reading ? std::optional<int>(reading->mean_mv) : std::nullopt;
}

// Tests the way from IO2 to U15 (board/input_current.h). Only before the first CC reading is judged: until
// then no load can be on, and the pull-up, which lifts U15's signal by some 0.1 V, cannot trip it. Takes
// 0.1 s, 0.25 s if the first try finds a fault.
void check_input_path()
{
    if (g_input_cali == nullptr) {
        return;
    }
    const gpio_num_t pin = gpio(kBoardIdPin);
    InputPath path = InputPath::Unchecked;
    for (int attempt = 0; attempt < 2 && path != InputPath::Ok; ++attempt) {
        if (attempt > 0) {
            // As the board ID left it the first time: C49 empty, also with R22 open.
            (void)gpio_set_pull_mode(pin, GPIO_PULLDOWN_ONLY);
            (void)input_after(5);
            (void)gpio_set_pull_mode(pin, GPIO_FLOATING);
        }
        const auto released = input_after(1);
        const bool pulled_up = gpio_set_pull_mode(pin, GPIO_PULLUP_ONLY) == ESP_OK;
        const auto pulled = input_after(5);
        (void)gpio_set_pull_mode(pin, GPIO_FLOATING);
        if (pulled_up && released && pulled) {
            path = input_path(*released, *pulled);
            ESP_LOGI(kTag, "input current path: %d mV, %d mV with the pull-up: %s", *released, *pulled,
                     to_string(path).data());
        }
    }
    if (faulty(path)) {
        (void)gpio_set_pull_mode(pin, GPIO_PULLDOWN_ONLY);  // a defined level on a pin that may be open
        ESP_LOGE(kTag, "input current path %s: no current reading and no cut-off. Check R22 and C49",
                 to_string(path).data());
    } else {
        (void)input_after(1);  // back at the current's level before the readings count
    }
    g_input_path = path;
}

// Woken by the ADC once per frame, every 10 ms. Frames that queued up while the processor stood still are
// real readings 10 ms apart, so each counts.
void source_task(void *)
{
    // Started here and not in setup_adc(): the driver holds a mutex from start to stop, which only the task
    // that took it may give back.
    if (const esp_err_t err = adc_continuous_start(g_adc); err != ESP_OK) {
        ESP_LOGE(kTag, "ADC not started: %s", esp_err_to_name(err));
    }
    (void)read_adc();  // the first frame after the start may hold conversions from before it had settled
    check_input_path();
    for (;;) {
        const auto frame = read_adc();
        // Without readings the supply is unknown, and the third time in a row revokes the grant.
        const CcPoll poll = frame ? cc_poll(*frame) : CcPoll{};
        watch_source_once(poll);
        watch_sag_once(poll, esp_timer_get_time());
        watch_input_once(frame ? input_reading(*frame) : std::nullopt, esp_timer_get_time());
        if (!frame) {
            restart_adc();
        }
    }
}

// Resets of the processor alone. A crash says nothing about the supply: treated as a new power-on, it
// would clear a lockout or give a second retry (finding F261).
bool processor_reset(esp_reset_reason_t reason)
{
    switch (reason) {
    case ESP_RST_SW:
    case ESP_RST_PANIC:
    case ESP_RST_INT_WDT:
    case ESP_RST_TASK_WDT:
    case ESP_RST_WDT:
    case ESP_RST_CPU_LOCKUP:
        return true;
    default:
        return false;
    }
}

// Never publish a grant if the monitor could not be started.
void start_source_watch()
{
    const auto reason = esp_reset_reason();
    const auto before = g_retained_power.history;
    const bool processor_only = processor_reset(reason);
    if (reason == ESP_RST_POWERON || reason == ESP_RST_BROWNOUT) {
        g_retained_power.power_lost = kPowerLost;
    }
    g_recovery = recovery_state(before, reason == ESP_RST_BROWNOUT, processor_only);
    g_retained_power.history =
        retain_history(before, g_recovery.load(), reason == ESP_RST_BROWNOUT, processor_only);
    const auto saved = g_retained_power.withdrawal;
    g_retained_power.withdrawal.tag = 0;
    if (saved.valid(reason == ESP_RST_SW)) {
        const auto mode = to_string(saved.mode);
        const auto reading = to_string(saved.poll.reading());
        char values[52]{};  // four signed 32-bit readings plus separators
        int used = 0;
        for (unsigned i = 0; i < saved.poll.count; ++i) {
            used += snprintf(values + used, sizeof(values) - used, "%s%d", i ? "," : "", saved.poll.mv[i]);
        }
        snprintf(g_previous_cc, sizeof(g_previous_cc),
                 "%s mode=%.*s host=%u poll=%.*s valid=%u/4 mV=[%s]",
                 saved.wifi ? "wifi" : "startup", static_cast<int>(mode.size()), mode.data(),
                 static_cast<unsigned>(saved.host), static_cast<int>(reading.size()), reading.data(),
                 saved.poll.count, values);
        ESP_LOGW(kTag, "Previous USB withdrawal: %s", g_previous_cc);
    }
    // Off with the pull-down from the board ID: through R22 it would lower the current reading and
    // raise U15's own limit.
    const bool id_released = release_pins(kBoardIdPin, kBoardIdPin) == ESP_OK;
    const bool adc_ready = setup_adc() == ESP_OK;
    if (!id_released) {
        g_input_cali = nullptr;
        ESP_LOGE(kTag, "input current reading unavailable");
    }
    // The stack covers the flash write and the log lines of a cut-off.
    if (!adc_ready ||
        xTaskCreate(source_task, "usb_source", 5120, nullptr, configMAX_PRIORITIES - 2, nullptr) != pdPASS) {
        ESP_LOGE(kTag, "USB source monitor unavailable, staying in programming mode");
        return;
    }
}

// The board ID pin as an input with one of the internal pulls, read once it has settled.
esp_err_t read_id(bool pull_up, bool &high)
{
    gpio_config_t cfg{};
    cfg.pin_bit_mask = bit(kBoardIdPin);
    cfg.mode = GPIO_MODE_INPUT;
    cfg.pull_up_en = pull_up ? GPIO_PULLUP_ENABLE : GPIO_PULLUP_DISABLE;
    cfg.pull_down_en = pull_up ? GPIO_PULLDOWN_DISABLE : GPIO_PULLDOWN_ENABLE;
    cfg.intr_type = GPIO_INTR_DISABLE;
    ESP_RETURN_ON_ERROR(gpio_config(&cfg), kTag, "board ID pin");
    esp_rom_delay_us(kIdSettleUs);
    high = gpio_get_level(gpio(kBoardIdPin)) != 0;
    return ESP_OK;
}

constexpr const char *kSensorLatchKey = "sensors";
constexpr const char *kHeaterLostKey = "gas_heater";
constexpr const char *kStartsKey = "starts";
constexpr const char *kLoadPlanKey = "load_plan";
std::mutex g_plan_mutex;  // protects the next seven
LoadPlan g_load_plan;     // not used without a charger found
uint32_t g_stored_load_plan = encode(kNoPlanYet);
bool g_plan_retry = false;  // retry_loads() was called: the record stays as it is until the restart
uint32_t g_plan_write_after_s = 0;  // after a failed write
uint32_t g_run_before_s = 0;
uint32_t g_plan_since_s = 0;
std::atomic<bool> g_first_refresh_done{false};
StartGuard g_start_guard{0, false};  // set in init()
uint8_t g_stored_starts = 0;         // app task only

// A loss of power or a crash. Deliberate restarts and the USB port's resets (flashing) do not count.
bool counts_as_failed_start(esp_reset_reason_t reason)
{
    switch (reason) {
    case ESP_RST_SW:
    case ESP_RST_USB:
    case ESP_RST_JTAG:
    case ESP_RST_DEEPSLEEP:
        return false;
    default:
        return true;
    }
}

void load_start_guard()
{
    uint8_t stored = 0;
    if (const esp_err_t err = supply_store::read(kStartsKey, stored); err != ESP_OK && err != ESP_ERR_NVS_NOT_FOUND) {
        ESP_LOGW(kTag, "count of failed starts not read: %s", esp_err_to_name(err));
    }
    g_stored_starts = stored;
    g_start_guard = StartGuard(stored, counts_as_failed_start(esp_reset_reason()));
}

void load_sensor_latch()
{
    uint8_t stored = 0;
    const esp_err_t err = supply_store::read(kSensorLatchKey, stored);
    g_sensor_latch = decode_sensor_latch(err == ESP_OK || err == ESP_ERR_NVS_NOT_FOUND, stored);
    if (const auto latch = g_sensor_latch.load(); latch != SensorLatch::None) {
        ESP_LOGE(kTag, "sensor supply kept off: %s. Check the board, then release it in the setup portal",
                 to_string(latch).data());
    }
}

esp_err_t store_sensor_latch(SensorLatch latch)
{
    return supply_store::write(kSensorLatchKey, static_cast<uint8_t>(latch));
}

// What the last cut-off left behind. A power-on after the unit had settled is a replug.
void load_cut_off()
{
    // The chip's memory keeps this through a loss of power only if that was very short: then U15 came back
    // by itself.
    const bool came_back = g_retained_power.cutting == kCutting;
    g_retained_power.cutting = 0;
    CutOffRecord record;
    const esp_err_t err = supply_store::read_record(kCutOffKey, &record, sizeof(record));
    if (err != ESP_OK || !record.valid()) {
        if (err != ESP_ERR_NVS_NOT_FOUND) {
            ESP_LOGE(kTag, "record of the last cut-off not usable (%s), starting without it", esp_err_to_name(err));
        }
        return;
    }
    std::lock_guard lock(g_cut_mutex);
    g_cut_off = record;
    if (came_back && came_back_at_start(record)) {
        ESP_LOGE(kTag, "the input switch did not stay off");
        (void)store_cut_off(record);
    }
    // If that cannot be stored, the loads stay off and the next replug tries again.
    if (release_at_start(record, esp_reset_reason() == ESP_RST_POWERON)) {
        (void)store_cut_off(record);
    }
    g_loads_held = g_cut_off.holds_loads();
    if (g_loads_held) {
        ESP_LOGE(kTag, "the unit switched itself off (%s, %u mA, limit %u mA): loads stay off",
                 to_string(record.reason).data(), static_cast<unsigned>(record.mean_ma),
                 static_cast<unsigned>(record.limit_ma));
    }
}

// Reads the board ID (board/revision.h). The pin is left with the pull-down: a defined level on
// revision 1.0, where nothing else is on IO2. Revision 2.0 lets go of it for the current reading
// (start_source_watch).
esp_err_t detect(Revision &revision)
{
    bool up = false;
    bool down = false;
    ESP_RETURN_ON_ERROR(read_id(true, up), kTag, "pull-up");
    ESP_RETURN_ON_ERROR(read_id(false, down), kTag, "pull-down");
    revision = classify_board_id(up, down);
    ESP_LOGI(kTag, "board ID (IO%d): %s with pull-up, %s with pull-down: revision %.*s", kBoardIdPin,
             up ? "high" : "low", down ? "high" : "low", static_cast<int>(to_string(revision).size()),
             to_string(revision).data());
    return ESP_OK;
}

}  // namespace

esp_err_t init()
{
    Revision revision = Revision::Unknown;
    ESP_RETURN_ON_ERROR(detect(revision), kTag, "board ID");
    Revision repeated = Revision::Unknown;
    ESP_RETURN_ON_ERROR(detect(repeated), kTag, "repeat board ID");
    // Bind this installation before driving any revision-specific outputs.
    nvs_handle_t handle{};
    ESP_RETURN_ON_ERROR(nvs_open("hardware", NVS_READWRITE, &handle), kTag, "hardware identity");
    uint8_t stored = 0;
    esp_err_t err = nvs_get_u8(handle, "revision", &stored);
    const bool fresh = err == ESP_ERR_NVS_NOT_FOUND;
    if (fresh) {
        err = ESP_OK;
    }
    if (err == ESP_OK && ((!fresh && stored == 0) || !valid_identity(revision, repeated, stored))) {
        err = ESP_ERR_INVALID_STATE;
    }
    if (err == ESP_OK && fresh) {
        err = nvs_set_u8(handle, "revision", static_cast<uint8_t>(revision));
        if (err == ESP_OK) {
            err = nvs_commit(handle);
        }
    }
    nvs_close(handle);
    ESP_RETURN_ON_ERROR(err, kTag, "board identity unverified");
    g_revision = revision;
    g_pins = &pin_map(revision);
    if (revision == Revision::R2_0) {
        // Do not reserve the clock pins. I2S takes them after power admission.
        const auto prepare = prepare_rev2_pins(
            [](int pin, bool clock) { return clock ? hold_low_unreserved(pin) : release_pins(pin, pin); },
            [](int pin) { return config_output(pin, false); },
            [](int pin) { return gpio_hold_dis(gpio(pin)); });
        if (prepare != ESP_OK) {
            stop_loads_on_restart();
            return prepare;
        }
        // The panel is powered whenever the board is, also in the modes that never start the display.
        // CS and RST have pull-ups (R20, R8); clock and data would float (finding F298). The SPI
        // driver takes them over when the display starts.
        for (const int pin : {g_pins->epd_sck, g_pins->epd_mosi}) {
            if (const esp_err_t err = hold_low_unreserved(pin); err != ESP_OK) {
                ESP_LOGE(kTag, "display line IO%d not held low: %s", pin, esp_err_to_name(err));
            }
        }
        // The panel's controller may not have noticed a short loss of power, and may still have its high
        // voltages on if that came in a refresh. Not every start has a display to end that.
        if (hold_low_unreserved(g_pins->epd_rst) == ESP_OK) {
            vTaskDelay(pdMS_TO_TICKS(10) + 1);
        }
        if (const esp_err_t err = release_pins(g_pins->epd_rst, g_pins->epd_rst); err != ESP_OK) {
            ESP_LOGE(kTag, "display reset not released: %s", esp_err_to_name(err));
        }
        const auto registered = esp_register_shutdown_handler(stop_loads_on_restart);
        if (registered != ESP_OK) {
            stop_loads_on_restart();
            return registered;
        }
        ESP_LOGI(kTag, "radar 5 V off (RADAR_EN IO%d, serial IO%d/IO%d inputs)", g_pins->radar_en,
                 g_pins->radar_tx, g_pins->radar_rx);
        ESP_LOGI(kTag, "microphone: SCK IO%d and WS IO%d held low, SD IO%d an input", g_pins->mic_sck,
                 g_pins->mic_ws, g_pins->mic_sd);
        load_sensor_latch();
        load_start_guard();
        load_cut_off();
        start_source_watch();
        return ESP_OK;
    }

    // Rev 1 pulls SENS_EN high during reset. End any interrupted heater
    // cycle with the same off interval as a sensor recovery before reuse.
    ESP_RETURN_ON_ERROR(config_output(g_pins->sens_en, false), kTag, "SENS_EN");
    for (int pin : {g_pins->i2c_sens_sda, g_pins->i2c_sens_scl, g_pins->sens_en}) {
        ESP_RETURN_ON_ERROR(gpio_hold_dis(gpio(pin)), kTag, "release sensor pin");
    }
    ESP_RETURN_ON_ERROR(release_pins(g_pins->i2c_sens_sda, g_pins->i2c_sens_scl), kTag, "sensor bus");
    vTaskDelay(pdMS_TO_TICKS(1000) + 1);
    ESP_RETURN_ON_ERROR(set_sensor_rail(true), kTag, "sensor power after reset");
    // Release reset pull-ups that could feed the unpowered Qwiic bus.
    if (g_pins->qwiic_en != kNoPin) {
        ESP_RETURN_ON_ERROR(config_output(g_pins->qwiic_en, false), kTag, "QWIIC_EN");
        ESP_RETURN_ON_ERROR(release_pins(g_pins->i2c_qwiic_sda, g_pins->i2c_qwiic_scl), kTag, "Qwiic bus");
        ESP_LOGI(kTag, "Qwiic rail off (QWIIC_EN IO%d, bus IO%d/IO%d inputs)", g_pins->qwiic_en,
                 g_pins->i2c_qwiic_sda, g_pins->i2c_qwiic_scl);
    }
    g_qwiic_rail_on = false;
    g_radar_supply_on = false;

    if (g_pins->bmp_int != kNoPin) {  // revision 1.0: the BMP580's interrupt line
        gpio_config_t intr{};
        intr.pin_bit_mask = bit(g_pins->bmp_int);
        intr.mode = GPIO_MODE_INPUT;
        intr.pull_up_en = GPIO_PULLUP_DISABLE;
        intr.pull_down_en = GPIO_PULLDOWN_ENABLE;
        intr.intr_type = GPIO_INTR_DISABLE;
        ESP_RETURN_ON_ERROR(gpio_config(&intr), kTag, "BMP_INT");
        ESP_LOGI(kTag, "BMP_INT IO%d with pull-down", g_pins->bmp_int);
    }
    return ESP_OK;
}

Revision revision() { return g_revision; }

const PinMap &pins() { return *g_pins; }

namespace {

// Before a supply that may feed the radar goes off. With g_radar_mutex held.
void drop_radar_pull_up()
{
    if (g_radar_listening && g_radar_listening->pull_up) {
        if (const esp_err_t err = gpio_set_pull_mode(gpio(g_pins->radar_rx), GPIO_PULLDOWN_ONLY); err != ESP_OK) {
            ESP_LOGE(kTag, "radar pull-up: %s", esp_err_to_name(err));
        }
        g_radar_listening->pull_up = false;
    }
}

// The last permission check and the GPIO write must be indivisible with
// respect to a fault. Never wait for the radar mutex in an emergency.
esp_err_t drive_enable(int pin, bool on, std::atomic<bool> &state)
{
    portENTER_CRITICAL(&g_enable_lock);
    const esp_err_t err = on && enables_blocked() ? ESP_ERR_INVALID_STATE : gpio_set_level(gpio(pin), on ? 1 : 0);
    if (err == ESP_OK) {
        if (on && pin == g_pins->sens_en && !state.load()) {
            g_sensor_rail_on_since_us = esp_timer_get_time();
        }
        state = on;
    }
    portEXIT_CRITICAL(&g_enable_lock);
    return err;
}

}  // namespace

// On the single-core C6 the timer interrupt cannot preempt drive_enable's
// critical section. Only use registers, immediates and internal RAM here.
// In particular GPIO_HOLD_MASK is in flash. C6 hold bits match pin numbers.
void IRAM_ATTR heater_cutoff_isr(void *)
{
    __atomic_store_n(&g_heater_trip, 1U, __ATOMIC_RELEASE);
    if (g_revision == Revision::Unknown) {
        return;
    }
    constexpr uint32_t rev1_bus = BIT(kPinsRev1_0.i2c_sens_sda) | BIT(kPinsRev1_0.i2c_sens_scl);
    constexpr uint32_t rev2_signals = [] {
        uint32_t mask = 0;
        for (int pin : kSwitchedSignals) {
            mask |= BIT(pin);
        }
        return mask;
    }();
    // Revisit LP mux selection and hold semantics if the pin assignments change.
    static_assert(rev1_bus == (BIT(6) | BIT(7)) && kPinsRev1_0.sens_en == 18);
    static_assert(rev2_signals == (BIT(0) | BIT(4) | BIT(5) | BIT(7) | BIT(11) | BIT(18) | BIT(19)));
    static_assert(kPinsRev2_0.sens_en == 10 && kPinsRev2_0.radar_en == 3);
    const bool rev2 = g_revision == Revision::R2_0;
    const uint32_t signals = rev2 ? rev2_signals : rev1_bus;
    const uint32_t enables = rev2 ? BIT(kPinsRev2_0.sens_en) | BIT(kPinsRev2_0.radar_en)
                                  : BIT(kPinsRev1_0.sens_en);

    // Force output enables to follow the disabled GPIO bits even for active
    // I2S/UART outputs. Disconnect the Rev 1 LP I2C mux after preparing GPIO.
    constexpr uint32_t clocks = BIT(kPinsRev2_0.mic_sck) | BIT(kPinsRev2_0.mic_ws);
    REG_WRITE(GPIO_ENABLE_W1TC_REG, signals);
    if (rev2) {
        REG_WRITE(GPIO_OUT_W1TC_REG, clocks);
    }
    for (uint32_t pin = 0; pin < 32; ++pin) {
        if (signals & (1U << pin)) {
            REG_WRITE(GPIO_FUNC0_OUT_SEL_CFG_REG + 4 * pin, GPIO_FUNC0_OEN_SEL | SIG_GPIO_OUT_IDX);
            REG_CLR_BIT(IO_MUX_GPIO0_REG + 4 * pin, FUN_PU | FUN_PD);
        }
    }
    if (rev2) {
        // Both clock latches are low and disconnected from I2S. Drive low
        // before U11 loses VDD, including the first cut before any hold.
        REG_WRITE(GPIO_ENABLE_W1TS_REG, clocks);
    } else {
        REG_CLR_BIT(LP_AON_GPIO_MUX_REG, rev1_bus);
    }
    REG_WRITE(GPIO_OUT_W1TC_REG, enables);
    REG_SET_BIT(LP_AON_GPIO_HOLD0_REG, signals | enables);
}

// Every crash (exception, abort, task or interrupt watchdog) ends in ESP-IDF's esp_panic_handler,
// which then writes the core dump for some seconds. The gas sensor's heater must not stay on that
// long, and the timer that would cut it no longer runs. The linker sends the call here
// (--wrap in this component's CMakeLists.txt). Interrupts are off and the flash may be unusable:
// only registers. On revision 2.0 the pads stay latched through the reset until init(). Not on 1.0:
// the release before this one, to which a crash on trial returns, does not release latched pads, and
// its sensors would stay off until somebody cuts the power.
#if CONFIG_BT_LE_CONTROLLER_LOG_WRAP_PANIC_HANDLER_ENABLE
#error "The Bluetooth controller's log would wrap esp_panic_handler as well"
#endif
extern "C" void __real_esp_panic_handler(void *info);
extern "C" void IRAM_ATTR __wrap_esp_panic_handler(void *info)
{
    if (g_revision == Revision::R1_0) {
        REG_WRITE(GPIO_OUT_W1TC_REG, BIT(kPinsRev1_0.sens_en));
    } else {
        heater_cutoff_isr(nullptr);
    }
    __real_esp_panic_handler(info);
}

bool sensor_cutoff_requested() { return heater_tripped(); }

bool inhibit_sensor_rail()
{
    // A failed heater-off command or a software restart during conditioning
    // must not wait for the timer. Use the same hardware path from task context.
    portENTER_CRITICAL(&g_enable_lock);
    heater_cutoff_isr(nullptr);
    portEXIT_CRITICAL(&g_enable_lock);
    if (g_revision == Revision::Unknown) {
        return false;
    }
    const uint32_t rails = BIT(g_pins->sens_en) |
                           (g_pins->radar_en == kNoPin ? 0U : BIT(g_pins->radar_en));
    return (REG_READ(GPIO_OUT_REG) & rails) == 0 && (REG_READ(LP_AON_GPIO_HOLD0_REG) & rails) == rails;
}

esp_err_t set_sensor_rail(bool on)
{
    if (on && enables_blocked()) {
        return ESP_ERR_INVALID_STATE;
    }
    if (g_pins->sens_en == kNoPin) {
        return ESP_ERR_NOT_SUPPORTED;
    }
    if (on && (g_loads_held || g_sensor_latch.load() != SensorLatch::None)) {
        return ESP_ERR_INVALID_STATE;
    }
    if (on && g_pins->cc_sense != kNoPin && !load_power_allowed()) {
        return ESP_ERR_INVALID_STATE;
    }
    // An LD2410S runs from this rail. The lock keeps the radar task from pulling its line up again
    // before the rail is off.
    std::unique_lock radar_lock(g_radar_mutex, std::defer_lock);
    if (!on) {
        ESP_RETURN_ON_ERROR(release_pins(g_pins->i2c_sens_sda, g_pins->i2c_sens_scl), kTag, "release sensor bus");
        radar_lock.lock();
        drop_radar_pull_up();
    }
    ESP_RETURN_ON_ERROR(drive_enable(g_pins->sens_en, on, g_sensor_rail_on), kTag, "SENS_EN");
    ESP_LOGI(kTag, "sensor rail %s", on ? "on" : "off");
    return ESP_OK;
}

bool sensor_rail_on() { return !heater_tripped() && g_sensor_rail_on; }

SensorLatch sensor_latch() { return g_sensor_latch.load(); }

esp_err_t latch_sensor_rail(SensorLatch why)
{
    if (g_revision != Revision::R2_0) {
        return ESP_ERR_NOT_SUPPORTED;
    }
    g_sensor_latch = why;
    // The LD2412's 5 V too, as after the next start: nothing optional runs on a board with a fault.
    if (const esp_err_t err = set_radar_supply(false); err != ESP_OK) {
        ESP_LOGE(kTag, "radar 5 V not switched off: %s", esp_err_to_name(err));
    }
    return store_sensor_latch(why);
}

// The copy in RAM stays: the sensors are set up again by the restart that follows.
esp_err_t clear_sensor_latch()
{
    return g_revision == Revision::R2_0 ? store_sensor_latch(SensorLatch::None) : ESP_ERR_NOT_SUPPORTED;
}

bool gas_heater_lost_again()
{
    if (g_revision != Revision::R2_0) {
        return false;
    }
    uint8_t before = 0;
    (void)supply_store::read(kHeaterLostKey, before);
    if (before == 0) {
        (void)supply_store::write(kHeaterLostKey, 1);
    }
    return before != 0;
}

void gas_heater_confirmed()
{
    uint8_t before = 0;
    if (g_revision == Revision::R2_0 && supply_store::read(kHeaterLostKey, before) == ESP_OK && before != 0) {
        (void)supply_store::write(kHeaterLostKey, 0);
    }
}

std::optional<InputInterval> take_input_current()
{
    portENTER_CRITICAL(&g_cc_lock);
    const auto interval = g_input.interval.take();
    portEXIT_CRITICAL(&g_cc_lock);
    return interval;
}

std::optional<uint32_t> highest_input_current_ma()
{
    portENTER_CRITICAL(&g_cc_lock);
    const auto highest = g_input.highest_mean_ma;
    portEXIT_CRITICAL(&g_cc_lock);
    return highest;
}

InputPath input_path() { return g_input_path; }

void set_input_limit(uint16_t ma)
{
    g_input_set_limit_ma = ma;
    g_input_limit_ma = ma;
}

void test_input_limit(uint16_t ma)
{
    // Both before the limit: a cut-off under it is recorded as a test, and never comes from seconds
    // before the command, so that the command's answer still gets out.
    g_input_test_limit = true;
    g_input_window_restart = true;
    g_input_limit_ma = ma;
    ESP_LOGW(kTag, "test: input current limit %u mA until the next restart", static_cast<unsigned>(ma));
}

void end_input_limit_test()
{
    if (g_input_test_limit) {
        g_input_limit_ma = g_input_set_limit_ma.load();
        g_input_test_limit = false;
        ESP_LOGW(kTag, "test limit of the input current ended");
    }
}

void request_cut_off()
{
    if (g_revision == Revision::R2_0) {
        g_cut_off_requested = true;
    }
}

CutOffRecord last_cut_off()
{
    std::lock_guard lock(g_cut_mutex);
    return g_cut_off;
}

bool loads_held() { return g_loads_held; }

void tend_cut_off(bool clock_set, bool may_restart)
{
    if (g_revision != Revision::R2_0) {
        return;
    }
    g_clock_set = clock_set;
    const auto uptime_s = static_cast<uint32_t>(esp_timer_get_time() / 1'000'000);
    std::lock_guard lock(g_cut_mutex);
    if (g_restarting) {
        return;  // a cut-off has just written its own record
    }
    CutOffRecord record = g_cut_off;
    if (!g_loads_held) {
        if (record.tries > 0 && uptime_s >= CutOffRecord::kNormalRunS) {
            record.tries = 0;
            (void)store_cut_off(record);
        }
        return;
    }
    const auto now_s = clock_set ? std::optional<int64_t>(time(nullptr)) : std::nullopt;
    if (!step_hold(record, uptime_s, now_s, esp_reset_reason() == ESP_RST_POWERON) ||
        (!record.holds_loads() && !may_restart) || store_cut_off(record) != ESP_OK) {
        return;
    }
    if (!record.holds_loads()) {
        ESP_LOGW(kTag, "the unit has been without power since it switched itself off; starting normally");
        vTaskDelay(pdMS_TO_TICKS(500));  // for the log line
        esp_restart();
    }
    ESP_LOGW(kTag, "loads stay off until the next replug or a short press of BOOT");
}

void release_loads()
{
    std::lock_guard lock(g_cut_mutex);
    if (g_restarting) {
        return;
    }
    CutOffRecord record = g_cut_off;
    record.state = CutState::Released;
    if (store_cut_off(record) == ESP_OK) {
        ESP_LOGW(kTag, "loads released at the button; restarting");
        esp_restart();
    }
}

bool restarting() { return g_restarting; }

int64_t sensor_rail_on_since_us() { return g_sensor_rail_on_since_us; }

esp_err_t set_qwiic_rail(bool on)
{
    if (g_pins->qwiic_en == kNoPin) {
        return ESP_ERR_NOT_SUPPORTED;
    }
    if (!on) {
        ESP_RETURN_ON_ERROR(release_pins(g_pins->i2c_qwiic_sda, g_pins->i2c_qwiic_scl), kTag, "release Qwiic bus");
    }
    ESP_RETURN_ON_ERROR(gpio_set_level(gpio(g_pins->qwiic_en), on ? 1 : 0), kTag, "QWIIC_EN");
    g_qwiic_rail_on = on;
    ESP_LOGI(kTag, "Qwiic rail %s", on ? "on" : "off");
    return ESP_OK;
}

bool qwiic_rail_on() { return g_qwiic_rail_on; }

SourceCurrent source_current() { return g_source.load(); }

PowerMode admit_power(bool dedicated, bool no_radar, bool late)
{
    g_no_radar = no_radar;
    const auto history = g_recovery.load();
    const auto mode = history == PowerHistory::Clear && !late
                          ? power_mode(g_source.load(), dedicated, g_host_seen.load(), false, no_radar)
                          : late_mode(history, g_stable.load(), dedicated, g_host_seen.load(), no_radar);
    g_mode = mode;
    // A poll may have withdrawn the source between the initial read and publication.
    if (!still_powered(mode, g_source.load(), g_host_seen.load(), no_radar)) {
        g_mode = PowerMode::Restricted;
        return PowerMode::Restricted;
    }
    return mode;
}

bool locked_out() { return g_recovery.load() == PowerHistory::Lockout; }

uint8_t failed_starts() { return g_start_guard.before(); }

uint32_t start_delay_s() { return g_start_guard.delay_s(); }

namespace {

bool store_starts(uint8_t count)
{
    if (count == g_stored_starts) {
        return true;
    }
    if (const esp_err_t err = supply_store::write(kStartsKey, count); err != ESP_OK) {
        ESP_LOGW(kTag, "count of failed starts not stored: %s", esp_err_to_name(err));
        return false;
    }
    g_stored_starts = count;
    return true;
}

}  // namespace

void start_begins() { (void)store_starts(g_start_guard.started()); }

bool start_settled() { return store_starts(0); }

SourceCurrent stable_source() { return g_stable.load(); }

ChargerSearch find_charger()
{
    // The same grounds on which admit_power() would refuse a dedicated charger afterwards. A unit
    // with its loads held off after a cut-off is searched too: it needs its Wi-Fi to find its way back.
    const auto history = g_recovery.load();
    if (g_revision != Revision::R2_0 || g_host_seen ||
        (history != PowerHistory::Clear && history != PowerHistory::LostDedicated)) {
        return ChargerSearch::No;
    }
    if (g_stable.load() != SourceCurrent::Default) {
        return ChargerSearch::NotYet;
    }
    // Unclear answers get two more tries: some chargers take a moment to join their lines.
    DataLines lines = DataLines::Unclear;
    for (int attempt = 0; attempt < 3 && lines == DataLines::Unclear; ++attempt) {
        if (attempt > 0) {
            vTaskDelay(pdMS_TO_TICKS(1000));
        }
        if (g_host_seen) {
            return ChargerSearch::No;
        }
        lines = probe_usb_lines();
    }
    ESP_LOGI(kTag, "USB data lines: %s", to_string(lines));
    if (lines != DataLines::Joined) {
        return ChargerSearch::No;
    }
    // The port has its lines back. Should it be a computer after all, it gets in touch now.
    vTaskDelay(pdMS_TO_TICKS(3000));
    if (g_host_seen || g_stable.load() != SourceCurrent::Default) {
        return ChargerSearch::No;
    }
    g_charger_found = true;
    return ChargerSearch::Found;
}

bool charger_found() { return g_charger_found; }

namespace {

// With g_plan_mutex held.
bool store_load_plan(const LoadPlan &plan)
{
    g_load_plan = plan;
    const uint32_t packed = encode(plan);
    if (packed == g_stored_load_plan) {
        return true;
    }
    if (const esp_err_t err = supply_store::write_record(kLoadPlanKey, &packed, sizeof(packed)); err != ESP_OK) {
        ESP_LOGW(kTag, "load plan not stored: %s", esp_err_to_name(err));
        return false;
    }
    g_stored_load_plan = packed;
    return true;
}

}  // namespace

LoadMask plan_loads(LoadMask fitted)
{
    // Every start on the default class got here through a charger, found or ticked.
    if (g_source.load() == SourceCurrent::Default) {
        vTaskDelay(pdMS_TO_TICKS(600));  // the voltage without the loads (SagWatch::kBaselinePolls)
        g_sag_loaded = true;
    }
    if (!g_charger_found) {
        return 0;
    }
    std::lock_guard lock(g_plan_mutex);
    uint32_t stored = 0;
    if (supply_store::read_record(kLoadPlanKey, &stored, sizeof(stored)) == ESP_OK) {
        g_stored_load_plan = stored;
    }
    // Not the reason of this reset: a start with the loads held off, or one that waited for a supply, may
    // have ended in a restart since.
    const bool power_lost = g_retained_power.power_lost == kPowerLost;
    (void)store_load_plan(next_start(decode_load_plan(g_stored_load_plan), power_lost, fitted));
    g_retained_power.power_lost = 0;
    g_loads_off = g_load_plan.off();
    g_run_before_s = !power_lost && g_retained_power.run_check == ~g_retained_power.run_s &&
                             g_retained_power.run_s <= LoadPlan::kLastedS
                         ? g_retained_power.run_s
                         : 0;
    const auto without = left_out_text(g_load_plan.off(), false);
    if (without.empty()) {
        ESP_LOGI(kTag, "USB-A charger: trying all loads");
    } else {
        ESP_LOGW(kTag, "USB-A charger: too weak for everything, starting without: %s", without.c_str());
    }
    return g_load_plan.off();
}

LoadMask loads_off() { return g_loads_off; }

void load_active(LoadMask loads, bool on)
{
    if (on) {
        g_loads_active |= loads;
    } else {
        g_loads_active &= static_cast<LoadMask>(~loads);
    }
}

void first_refresh_done() { g_first_refresh_done = true; }

bool charger_weak() { return g_charger_weak || g_loads_off != 0; }

std::string loads_left_out() { return left_out_text(g_loads_off, charger_weak()); }

void tend_load_plan(uint32_t uptime_s)
{
    if (!g_charger_found) {
        return;
    }
    std::lock_guard lock(g_plan_mutex);
    if (g_plan_retry) {
        return;
    }
    LoadPlan plan = g_load_plan;
    if (const LoadMask off = g_loads_off; off != plan.off()) {
        plan = sagged(plan, off);
        g_run_before_s = 0;
        g_plan_since_s = uptime_s;
        ESP_LOGW(kTag, "USB-A charger too weak: its voltage sagged by %d %%; now without: %s", g_sag_worst.load() / 10,
                 left_out_text(off, false).c_str());
    }
    if (g_first_refresh_done && plan.first_refresh) {
        plan = refreshed(plan);
    }
    const uint32_t run = std::min(g_run_before_s + (uptime_s - g_plan_since_s), LoadPlan::kLastedS);
    g_retained_power.run_s = run;
    g_retained_power.run_check = ~run;
    if (run >= LoadPlan::kLastedS) {
        plan = lasted(plan);
    }
    g_load_plan = plan;
    if (uptime_s >= g_plan_write_after_s && !store_load_plan(plan)) {
        g_plan_write_after_s = uptime_s + 600;
    }
}

esp_err_t retry_loads()
{
    std::lock_guard lock(g_plan_mutex);
    const uint32_t packed = encode(LoadPlan{});
    const esp_err_t err = supply_store::write_record(kLoadPlanKey, &packed, sizeof(packed));
    if (err == ESP_OK) {
        g_plan_retry = true;
        g_retained_power.run_check = g_retained_power.run_s;  // the day starts anew
    }
    return err;
}

std::optional<int> supply_sag_permille()
{
    const int worst = g_sag_worst.load();
    return worst < 0 ? std::nullopt : std::optional<int>(worst);
}

void mark_wifi_start() { g_wifi_started = true; }

CcDiagnostics cc_diagnostics()
{
    portENTER_CRITICAL(&g_cc_lock);
    const auto snapshot = g_cc;
    portEXIT_CRITICAL(&g_cc_lock);
    return snapshot;
}

std::string_view previous_cc_withdrawal() { return g_previous_cc; }

PowerMode active_power() { return g_mode.load(); }

bool load_power_allowed()
{
    return permits_loads(g_mode.load(), g_source.load(), g_host_seen.load(), g_no_radar.load(), false);
}

bool radar_power_allowed()
{
    return !enables_blocked() && !g_loads_held && (g_loads_off & load::kRadar) == 0 &&
           permits_loads(g_mode.load(), g_source.load(), g_host_seen.load(), g_no_radar.load(), true);
}

namespace {

// With g_radar_mutex held.
esp_err_t radar_on_locked()
{
    if (!radar_power_allowed()) {
        ESP_LOGW(kTag, "radar 5 V denied by USB power policy");
        return ESP_ERR_INVALID_STATE;
    }
    if (g_sensor_latch.load() != SensorLatch::None) {
        ESP_LOGW(kTag, "radar 5 V denied: the sensor supply is held off after a fault");
        return ESP_ERR_INVALID_STATE;
    }
    if (g_radar_pause != 0) {
        g_radar_resume = true;
        return ESP_OK;
    }
    return set_radar_supply_locked(true);
}

}  // namespace

esp_err_t set_radar_supply(bool on)
{
    if (g_pins->radar_en == kNoPin) {
        return ESP_ERR_NOT_SUPPORTED;
    }
    std::lock_guard lock(g_radar_mutex);
    if (on) {
        return radar_on_locked();
    }
    g_radar_resume = false;
    return set_radar_supply_locked(false);
}

void pause_radar_supply(RadarPause why, bool pause)
{
    if (g_pins->radar_en == kNoPin) {
        return;
    }
    std::lock_guard lock(g_radar_mutex);
    const uint8_t before = g_radar_pause;
    const auto mask = static_cast<uint8_t>(why);
    const auto after = static_cast<uint8_t>(pause ? before | mask : before & ~mask);
    g_radar_pause = after;
    if (before == 0 && after != 0 && g_radar_supply_on) {
        g_radar_resume = true;
        if (const esp_err_t err = set_radar_supply_locked(false); err != ESP_OK) {
            ESP_LOGE(kTag, "radar 5 V not switched off: %s", esp_err_to_name(err));
        }
    } else if (before != 0 && after == 0 && std::exchange(g_radar_resume, false)) {
        (void)radar_on_locked();  // if it is still allowed
    }
}

bool radar_supply_paused() { return g_radar_pause != 0; }

namespace {

esp_err_t set_radar_supply_locked(bool on)
{
    if (!on) {
        drop_radar_pull_up();
        ESP_RETURN_ON_ERROR(release_pins(g_pins->radar_tx, g_pins->radar_tx), kTag, "release radar serial");
    }
    ESP_RETURN_ON_ERROR(drive_enable(g_pins->radar_en, on, g_radar_supply_on), kTag, "RADAR_EN");
    ESP_LOGI(kTag, "radar 5 V %s", on ? "on" : "off");
    return ESP_OK;
}

}  // namespace

bool radar_supply_on() { return !heater_tripped() && g_radar_supply_on; }

bool no_radar() { return g_no_radar; }

esp_err_t listen_radar(bool on, RadarFeed feed)
{
    if (g_pins->radar_rx == kNoPin) {
        return ESP_ERR_NOT_SUPPORTED;
    }
    std::lock_guard lock(g_radar_mutex);
    if (enables_blocked()) {
        return ESP_ERR_INVALID_STATE;
    }
    const bool sensors = g_sensor_rail_on;
    const bool five_volts = g_radar_supply_on;
    const RadarListening wanted{on, feed == RadarFeed::SensorSupply ? sensors
                                    : feed == RadarFeed::FiveVolts  ? five_volts
                                                                    : sensors && five_volts};
    if (g_radar_listening == wanted) {
        return ESP_OK;
    }
    if (!g_radar_listening) {
        ESP_RETURN_ON_ERROR(release_pins(g_pins->radar_rx, g_pins->radar_rx), kTag, "radar receive line");
    }
    ESP_RETURN_ON_ERROR(gpio_set_pull_mode(gpio(g_pins->radar_rx), wanted.pull_up ? GPIO_PULLUP_ONLY : GPIO_PULLDOWN_ONLY),
                        kTag, "radar pull");
    esp_rom_gpio_connect_in_signal(on ? static_cast<uint32_t>(g_pins->radar_rx) : GPIO_MATRIX_CONST_ONE_INPUT,
                                   U1RXD_IN_IDX, false);
    g_radar_listening = wanted;
    return ESP_OK;
}

esp_err_t drive_radar_tx(bool on)
{
    if (g_pins->radar_tx == kNoPin) {
        return ESP_ERR_NOT_SUPPORTED;
    }
    std::lock_guard lock(g_radar_mutex);
    if (!on) {
        return release_pins(g_pins->radar_tx, g_pins->radar_tx);
    }
    // If the heater cut-off strikes after this check, its pad hold keeps the line as it left it.
    if (enables_blocked() || (!g_radar_supply_on && !g_no_radar)) {
        return ESP_ERR_INVALID_STATE;
    }
    // High before the output is enabled: the serial line's idle level.
    ESP_RETURN_ON_ERROR(gpio_set_level(gpio(g_pins->radar_tx), 1), kTag, "radar transmit level");
    ESP_RETURN_ON_ERROR(gpio_output_enable(gpio(g_pins->radar_tx)), kTag, "radar transmit line");
    esp_rom_gpio_connect_out_signal(static_cast<uint32_t>(g_pins->radar_tx), U1TXD_OUT_IDX, false, false);
    return ESP_OK;
}

esp_err_t probe_radar_wire(RadarWireLevels &levels)
{
    if (g_pins->radar_tx == kNoPin) {
        return ESP_ERR_NOT_SUPPORTED;
    }
    std::lock_guard lock(g_radar_mutex);
    if (enables_blocked() || g_radar_supply_on || !g_no_radar) {
        return ESP_ERR_INVALID_STATE;
    }
    g_radar_listening.reset();
    const gpio_num_t tx = gpio(g_pins->radar_tx);
    const gpio_num_t rx = gpio(g_pins->radar_rx);
    // The chip's pulls are about 45 kOhm: 100 us settle a wire of some hundred picofarads.
    const auto settle = [] { esp_rom_delay_us(100); };
    const auto measure = [&]() -> esp_err_t {
        ESP_RETURN_ON_ERROR(release_pins(g_pins->radar_tx, g_pins->radar_rx), kTag, "radar lines");
        for (const bool up : {true, false}) {
            const auto pull = up ? GPIO_PULLUP_ONLY : GPIO_PULLDOWN_ONLY;
            ESP_RETURN_ON_ERROR(gpio_set_pull_mode(tx, pull), kTag, "radar pulls");
            ESP_RETURN_ON_ERROR(gpio_set_pull_mode(rx, pull), kTag, "radar pulls");
            settle();
            (up ? levels.tx_pulled_up : levels.tx_pulled_down) = gpio_get_level(tx) != 0;
            (up ? levels.rx_pulled_up : levels.rx_pulled_down) = gpio_get_level(rx) != 0;
        }
        if (stuck(levels)) {
            return ESP_OK;  // never drive against a short
        }
        ESP_RETURN_ON_ERROR(gpio_set_pull_mode(tx, GPIO_FLOATING), kTag, "radar pulls");
        for (const bool high : {false, true}) {
            ESP_RETURN_ON_ERROR(gpio_set_pull_mode(rx, high ? GPIO_PULLDOWN_ONLY : GPIO_PULLUP_ONLY), kTag, "radar pulls");
            ESP_RETURN_ON_ERROR(gpio_set_level(tx, high ? 1 : 0), kTag, "radar transmit level");
            ESP_RETURN_ON_ERROR(gpio_output_enable(tx), kTag, "radar transmit line");
            settle();
            (high ? levels.rx_at_tx_high : levels.rx_at_tx_low) = gpio_get_level(rx) != 0;
        }
        return ESP_OK;
    };
    const esp_err_t err = measure();
    const esp_err_t released = release_pins(g_pins->radar_tx, g_pins->radar_rx);
    return err != ESP_OK ? err : released;
}

}  // namespace board
