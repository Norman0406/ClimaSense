#include "board/board.h"
#include "board/load_interlock.h"

#include <atomic>
#include <cstddef>
#include <cstdio>
#include <type_traits>
#include <mutex>

#include "driver/gpio.h"
#include "driver/usb_serial_jtag.h"
#include "esp_attr.h"
#include "esp_system.h"
#include "esp_adc/adc_cali.h"
#include "esp_adc/adc_cali_scheme.h"
#include "esp_adc/adc_oneshot.h"
#include "esp_check.h"
#include "esp_log.h"
#include "esp_rom_sys.h"
#include "esp_timer.h"
#include "nvs.h"
#include "soc/gpio_reg.h"
#include "soc/gpio_sig_map.h"
#include "soc/io_mux_reg.h"
#include "soc/lp_aon_reg.h"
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
LoadInterlock g_loads;
// Keep interrupt-side publication to a single native store. GPIO holds
// protect against work already in flight when the interrupt arrives.
uint32_t g_heater_trip = 0;
bool heater_tripped() { return __atomic_load_n(&g_heater_trip, __ATOMIC_ACQUIRE) != 0; }
bool enables_blocked() { return heater_tripped() || g_loads.blocked(); }
portMUX_TYPE g_enable_lock = portMUX_INITIALIZER_UNLOCKED;
int64_t g_sensor_rail_on_since_us = 0;
bool g_qwiic_rail_on = false;
std::atomic<bool> g_radar_supply_on{false};
std::mutex g_radar_mutex;  // serialize changes to the switched radar output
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
};
static_assert(std::is_trivially_default_constructible_v<RetainedPower> &&
              std::is_trivially_copyable_v<RetainedPower> && std::is_standard_layout_v<RetainedPower>);
static_assert(offsetof(RetainedPower, history) == 0 && offsetof(RetainedPower, withdrawal) == 4);
RTC_NOINIT_ATTR RetainedPower g_retained_power;
char g_previous_cc[160]{};
std::atomic<bool> g_wifi_started{false};
portMUX_TYPE g_cc_lock = portMUX_INITIALIZER_UNLOCKED;
CcDiagnostics g_cc;
PowerHistory g_recovery = PowerHistory::Clear;
RecoveryWindow g_window;  // owned by the source task
std::atomic<SourceCurrent> g_stable{SourceCurrent::Unknown};
adc_oneshot_unit_handle_t g_adc = nullptr;
adc_cali_handle_t g_adc_cali = nullptr;
adc_channel_t g_cc_channel{};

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

esp_err_t setup_cc_adc()
{
    adc_unit_t unit{};
    ESP_RETURN_ON_ERROR(adc_oneshot_io_to_channel(g_pins->cc_sense, &unit, &g_cc_channel), kTag, "CC_SENSE channel");
    adc_oneshot_unit_init_cfg_t unit_cfg{};
    unit_cfg.unit_id = unit;
    ESP_RETURN_ON_ERROR(adc_oneshot_new_unit(&unit_cfg, &g_adc), kTag, "ADC unit");
    adc_oneshot_chan_cfg_t chan_cfg{};
    chan_cfg.atten = kCcAtten;
    chan_cfg.bitwidth = ADC_BITWIDTH_DEFAULT;
    ESP_RETURN_ON_ERROR(adc_oneshot_config_channel(g_adc, g_cc_channel, &chan_cfg), kTag, "ADC channel");
    adc_cali_curve_fitting_config_t cali_cfg{};
    cali_cfg.unit_id = unit;
    cali_cfg.chan = g_cc_channel;
    cali_cfg.atten = kCcAtten;
    cali_cfg.bitwidth = ADC_BITWIDTH_DEFAULT;
    return adc_cali_create_scheme_curve_fitting(&cali_cfg, &g_adc_cali);
}

// Never average different classes into an apparently valid advertisement.
CcPoll read_cc()
{
    CcPoll poll{};
    for (int &mv : poll.mv) {
        int raw = 0;
        if (adc_oneshot_read(g_adc, g_cc_channel, &raw) != ESP_OK ||
            adc_cali_raw_to_voltage(g_adc_cali, raw, &mv) != ESP_OK) {
            break;
        }
        ++poll.count;
    }
    return poll;
}

SourceTracker g_tracker;  // owned by the watch task
constexpr TickType_t kSourcePeriod = pdMS_TO_TICKS(10) > 0 ? pdMS_TO_TICKS(10) : 1;

esp_err_t set_radar_supply_locked(bool on);

// Rev 2.0 only. Isolate peripheral outputs before removing their supplies.
// Hold the pads against in-flight drivers and restart handlers. Do not wait
// on a peripheral mutex, print diagnostics or abandon the other rail on error.
constexpr int kSwitchedSignals[] = {
    kPinsRev2_0.i2c_sens_sda, kPinsRev2_0.i2c_sens_scl,
    kPinsRev2_0.mic_sck, kPinsRev2_0.mic_ws, kPinsRev2_0.mic_sd,
    kPinsRev2_0.radar_tx, kPinsRev2_0.radar_rx,
};

[[noreturn]] void shed_and_restart(const CcPoll &poll, bool wifi)
{
    const auto previous = g_mode.exchange(PowerMode::Restricted);
    // Only one retry per power cycle. Never transfer a USB-C grant to a default port.
    g_retained_power.history = on_withdrawal(g_recovery, previous, g_host_seen.load());
    for (int pin : kSwitchedSignals) {
        gpio_set_direction(gpio(pin), GPIO_MODE_INPUT);
        gpio_set_pull_mode(gpio(pin), GPIO_FLOATING);
        gpio_hold_en(gpio(pin));
    }
    gpio_set_level(gpio(g_pins->radar_en), 0);
    gpio_set_level(gpio(g_pins->sens_en), 0);
    gpio_hold_en(gpio(g_pins->radar_en));
    gpio_hold_en(gpio(g_pins->sens_en));
    // Save only after both rails have been commanded off. Format on the next boot.
    g_retained_power.withdrawal = {CcWithdrawal::kTag, poll, wifi, g_host_seen.load(), previous};
    esp_restart();
}

// A suspended host can stop sending frames. Remember any host seen since reset.
void watch_source_once()
{
    if (usb_serial_jtag_is_connected()) {
        g_host_seen = true;
    }
    const bool wifi = g_wifi_started.load();
    const auto poll = read_cc();
    const auto reading = poll.reading();
    const auto now = qualified_source(g_tracker.feed(reading), reading);
    g_stable = g_window.feed(now == reading ? now : SourceCurrent::Unknown, esp_timer_get_time());
    g_source = now;
    const auto mode = g_mode.load();
    // Qualification is debounced. Withdrawal acts on the first unsafe poll.
    if (mode != PowerMode::Restricted && !still_powered(mode, now, g_host_seen.load(), g_no_radar.load())) {
        shed_and_restart(poll, wifi);
    }
    portENTER_CRITICAL(&g_cc_lock);
    (wifi ? g_cc.wifi : g_cc.startup).record(poll, reading);
    portEXIT_CRITICAL(&g_cc_lock);
}

void source_task(void *)
{
    for (;;) {
        // Do not count a burst of catch-up polls as independent samples after a stall.
        vTaskDelay(kSourcePeriod);
        watch_source_once();
    }
}

// Never publish a grant if the monitor could not be started.
void start_source_watch()
{
    const auto reason = esp_reset_reason();
    g_recovery = recovery_state(g_retained_power.history, reason == ESP_RST_BROWNOUT, reason == ESP_RST_SW);
    g_retained_power.history = retain_history(g_recovery, reason == ESP_RST_BROWNOUT);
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
    if (setup_cc_adc() != ESP_OK ||
        xTaskCreate(source_task, "usb_source", 3072, nullptr, configMAX_PRIORITIES - 2, nullptr) != pdPASS) {
        ESP_LOGE(kTag, "USB source monitor unavailable, staying in programming mode");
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

// Reads the board ID (board/revision.h). The pin is left with the pull-down: no current through
// R22 on revision 2.0, a defined level on revision 1.0, where nothing else is on IO2.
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
    // Rev 2.0 must qualify the source before enabling the sensors and 3.3 V radar.
    const bool switched = g_pins->cc_sense != kNoPin;
    ESP_RETURN_ON_ERROR(config_output(g_pins->sens_en, false), kTag, "SENS_EN");
    if (!switched) {
        // Release any emergency holds left by the gas conditioning deadline.
        for (int pin : {g_pins->i2c_sens_sda, g_pins->i2c_sens_scl, g_pins->sens_en}) {
            ESP_RETURN_ON_ERROR(gpio_hold_dis(gpio(pin)), kTag, "release sensor pin");
        }
    }
    ESP_RETURN_ON_ERROR(release_pins(g_pins->i2c_sens_sda, g_pins->i2c_sens_scl), kTag, "sensor bus");
    if (!switched) {
        // Rev 1 pulls SENS_EN high during reset. End any interrupted heater
        // cycle with the same off interval as a sensor recovery before reuse.
        vTaskDelay(pdMS_TO_TICKS(1000) + 1);
        ESP_RETURN_ON_ERROR(set_sensor_rail(true), kTag, "sensor power after reset");
    }
    // The Qwiic bus's pins (revision 1.0) and the radar's serial lines (2.0) as plain inputs, as
    // set_qwiic_rail(false) and set_radar_supply(false) leave them. They are among IO18 to IO23, which
    // the chip pulls up while it is held in reset (about 45 kOhm; ESP32-C6 datasheet, table 2-1:
    // "At Reset" WPU, "After Reset" input only; docs/hardware/schematic.md). Whatever the ROM and the
    // bootloader leave on them, they are set here: a pull-up or a high output would feed the switched
    // off Qwiic rail through its 4.7 kOhm bus pull-ups, or the LD2412 while its 5 V is off, and a rail
    // current measured as a difference (settings/rail_command.h) would be off by that.
    if (g_pins->qwiic_en != kNoPin) {
        ESP_RETURN_ON_ERROR(config_output(g_pins->qwiic_en, false), kTag, "QWIIC_EN");
        ESP_RETURN_ON_ERROR(release_pins(g_pins->i2c_qwiic_sda, g_pins->i2c_qwiic_scl), kTag, "Qwiic bus");
        ESP_LOGI(kTag, "Qwiic rail off (QWIIC_EN IO%d, bus IO%d/IO%d inputs)", g_pins->qwiic_en,
                 g_pins->i2c_qwiic_sda, g_pins->i2c_qwiic_scl);
    }
    if (g_pins->radar_en != kNoPin) {
        ESP_RETURN_ON_ERROR(config_output(g_pins->radar_en, false), kTag, "RADAR_EN");
        ESP_RETURN_ON_ERROR(release_pins(g_pins->radar_tx, g_pins->radar_rx), kTag, "radar serial");
        ESP_LOGI(kTag, "radar 5 V off (RADAR_EN IO%d, serial IO%d/IO%d inputs)", g_pins->radar_en,
                 g_pins->radar_tx, g_pins->radar_rx);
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
    if (g_pins->mic_sd != kNoPin) {
        // Revision 2.0's microphone: its clocks held low until the microphone driver takes them (they
        // must not run while the sensor rail is off), its data line a plain input (R25 holds it low).
        // Not reserved, so that the I2S driver can take them without a warning.
        ESP_RETURN_ON_ERROR(hold_low_unreserved(g_pins->mic_sck), kTag, "MIC_SCK");
        ESP_RETURN_ON_ERROR(hold_low_unreserved(g_pins->mic_ws), kTag, "MIC_WS");
        ESP_RETURN_ON_ERROR(release_pins(g_pins->mic_sd, g_pins->mic_sd), kTag, "MIC_SD");
        ESP_LOGI(kTag, "microphone: SCK IO%d and WS IO%d held low, SD IO%d an input", g_pins->mic_sck,
                 g_pins->mic_ws, g_pins->mic_sd);
    }

    if (switched) {
        // Release any retained holds only after configuring safe boot levels.
        for (int pin : kSwitchedSignals) {
            ESP_RETURN_ON_ERROR(gpio_hold_dis(gpio(pin)), kTag, "release signal");
        }
        ESP_RETURN_ON_ERROR(gpio_hold_dis(gpio(g_pins->sens_en)), kTag, "release sensor enable");
        ESP_RETURN_ON_ERROR(gpio_hold_dis(gpio(g_pins->radar_en)), kTag, "release radar enable");
        start_source_watch();
    }
    return ESP_OK;
}

Revision revision() { return g_revision; }

const PinMap &pins() { return *g_pins; }

void block_load_enables()
{
    portENTER_CRITICAL(&g_enable_lock);
    g_loads.block();
    portEXIT_CRITICAL(&g_enable_lock);
}

namespace {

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

bool isolate_pin(int pin)
{
    if (pin == kNoPin) {
        return true;
    }
    // On this single-core target no task may reconfigure the pad between
    // making it high impedance and holding that configuration.
    portENTER_CRITICAL(&g_enable_lock);
    const bool ok = gpio_set_direction(gpio(pin), GPIO_MODE_INPUT) == ESP_OK &&
                    gpio_set_pull_mode(gpio(pin), GPIO_FLOATING) == ESP_OK && gpio_hold_en(gpio(pin)) == ESP_OK;
    portEXIT_CRITICAL(&g_enable_lock);
    return ok;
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
    REG_WRITE(GPIO_ENABLE_W1TC_REG, signals);
    for (uint32_t pin = 0; pin < 32; ++pin) {
        if (signals & (1U << pin)) {
            REG_WRITE(GPIO_FUNC0_OUT_SEL_CFG_REG + 4 * pin, GPIO_FUNC0_OEN_SEL | SIG_GPIO_OUT_IDX);
            REG_CLR_BIT(IO_MUX_GPIO0_REG + 4 * pin, FUN_PU | FUN_PD);
        }
    }
    if (!rev2) {
        REG_CLR_BIT(LP_AON_GPIO_MUX_REG, rev1_bus);
    }
    REG_WRITE(GPIO_OUT_W1TC_REG, enables);
    REG_SET_BIT(LP_AON_GPIO_HOLD0_REG, signals | enables);
}

bool sensor_cutoff_requested() { return heater_tripped() || g_loads.forced(); }

bool inhibit_sensor_rail(CutoffReason reason)
{
    // A failed heater-off command or a software restart during conditioning
    // must not wait for the timer. Use the same hardware path from task context.
    portENTER_CRITICAL(&g_enable_lock);
    if (reason == CutoffReason::HeaterDeadline) {
        heater_cutoff_isr(nullptr);
        portEXIT_CRITICAL(&g_enable_lock);
        if (g_revision == Revision::Unknown) {
            return false;
        }
        const uint32_t rails = BIT(g_pins->sens_en) |
                               (g_pins->radar_en == kNoPin ? 0U : BIT(g_pins->radar_en));
        return (REG_READ(GPIO_OUT_REG) & rails) == 0 && (REG_READ(LP_AON_GPIO_HOLD0_REG) & rails) == rails;
    }
    g_loads.force();
    portEXIT_CRITICAL(&g_enable_lock);
    bool isolated = true;
    for (int pin : {g_pins->i2c_sens_sda, g_pins->i2c_sens_scl, g_pins->mic_sck,
                    g_pins->mic_ws, g_pins->mic_sd}) {
        isolated = isolate_pin(pin) && isolated;
    }
    // The 3.3 V radar shares SENS_EN. Its serial lines must be safe for
    // either supply.
    const bool tx = isolate_pin(g_pins->radar_tx);
    const bool rx = isolate_pin(g_pins->radar_rx);
    bool radar_off = g_pins->radar_en == kNoPin;
    if (!radar_off && tx && rx) {
        radar_off = drive_enable(g_pins->radar_en, false, g_radar_supply_on) == ESP_OK &&
                    gpio_hold_en(gpio(g_pins->radar_en)) == ESP_OK;
    }
    if (!(isolated && tx && rx)) {
        return false;
    }
    return drive_enable(g_pins->sens_en, false, g_sensor_rail_on) == ESP_OK &&
           gpio_hold_en(gpio(g_pins->sens_en)) == ESP_OK && radar_off && isolated && tx && rx;
}

esp_err_t set_sensor_rail(bool on)
{
    if (on && enables_blocked()) {
        return ESP_ERR_INVALID_STATE;
    }
    if (g_pins->sens_en == kNoPin) {
        return ESP_ERR_NOT_SUPPORTED;
    }
    if (on && g_pins->cc_sense != kNoPin && !load_power_allowed()) {
        return ESP_ERR_INVALID_STATE;
    }
    if (!on) {
        ESP_RETURN_ON_ERROR(release_pins(g_pins->i2c_sens_sda, g_pins->i2c_sens_scl), kTag, "release sensor bus");
    }
    ESP_RETURN_ON_ERROR(drive_enable(g_pins->sens_en, on, g_sensor_rail_on), kTag, "SENS_EN");
    ESP_LOGI(kTag, "sensor rail %s", on ? "on" : "off");
    return ESP_OK;
}

bool sensor_rail_on() { return !heater_tripped() && g_sensor_rail_on; }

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

PowerMode admit_power(bool dedicated, bool no_radar)
{
    g_no_radar = no_radar;
    const auto mode = g_recovery == PowerHistory::Clear
                          ? power_mode(g_source.load(), dedicated, g_host_seen.load(), false, no_radar)
                          : restored_mode(g_recovery, g_stable.load(), dedicated, g_host_seen.load(), no_radar);
    g_mode = mode;
    // A poll may have withdrawn the source between the initial read and publication.
    if (!still_powered(mode, g_source.load(), g_host_seen.load(), no_radar)) {
        g_mode = PowerMode::Restricted;
        return PowerMode::Restricted;
    }
    return mode;
}

bool awaiting_restoration()
{
    return g_recovery == PowerHistory::LostGrant || g_recovery == PowerHistory::LostDedicated;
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
    return !enables_blocked() &&
           permits_loads(g_mode.load(), g_source.load(), g_host_seen.load(), g_no_radar.load(), true);
}

esp_err_t set_radar_supply(bool on)
{
    if (g_pins->radar_en == kNoPin) {
        return ESP_ERR_NOT_SUPPORTED;
    }
    std::lock_guard lock(g_radar_mutex);
    if (on && !radar_power_allowed()) {
        ESP_LOGW(kTag, "radar 5 V denied by USB power policy");
        return ESP_ERR_INVALID_STATE;
    }
    return set_radar_supply_locked(on);
}

namespace {

esp_err_t set_radar_supply_locked(bool on)
{
    if (!on) {
        ESP_RETURN_ON_ERROR(release_pins(g_pins->radar_tx, g_pins->radar_rx), kTag, "release radar serial");
    }
    ESP_RETURN_ON_ERROR(drive_enable(g_pins->radar_en, on, g_radar_supply_on), kTag, "RADAR_EN");
    ESP_LOGI(kTag, "radar 5 V %s", on ? "on" : "off");
    return ESP_OK;
}

}  // namespace

bool radar_supply_on() { return !heater_tripped() && g_radar_supply_on; }

}  // namespace board
