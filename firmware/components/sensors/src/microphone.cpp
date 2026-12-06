#include "sensors/microphone.h"

#include <array>
#include <atomic>
#include <cinttypes>
#include <cstdint>
#include <mutex>

#include "driver/gpio.h"
#include "driver/i2s_std.h"
#include "esp_attr.h"
#include "esp_check.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "freertos/task.h"

#include "board/board.h"
#include "sensors/a_weighting.h"
#include "sensors/ics43434.h"
#include "sensors/recovery.h"
#include "sensors/sound_level.h"

namespace sensors::mic {

namespace {

constexpr const char *kTag = "mic";

// Below the sensor task (5), above the app task (1).
constexpr UBaseType_t kPriority = 2;
constexpr uint32_t kStackBytes = 4096;
// DMA: six buffers of 10 ms each (160 frames at 16 kHz, 480 at 48 kHz, 4 bytes per frame in mono).
constexpr uint32_t kDmaBuffers = 6;
constexpr uint32_t kBufferMs = 10;
constexpr uint32_t kMaxBufferFrames = 48'000 * kBufferMs / 1000;
// A read waits at most this long for a buffer; it comes every 10 ms while the clock runs.
constexpr uint32_t kReadTimeoutMs = 50;
// A microphone that worked and then gives no signal for this many seconds is stuck (sensors/recovery.h).
constexpr uint32_t kStuckSeconds = 10;
// A missing microphone is tried again this often (as a missing sensor is).
constexpr uint32_t kRetryMissingMs = 300'000;
// How long before_rail_off() waits for the task to stop the clocks.
constexpr uint32_t kStopWaitMs = 500;

// Shared with the other tasks.
std::mutex g_levels_lock;
LevelWindow g_levels;
std::atomic<uint8_t> g_health{0};  // see pack_health()
std::atomic<bool> g_stop_requested{false};
std::atomic<bool> g_running{false};
std::atomic<uint32_t> g_overruns{0};
SemaphoreHandle_t g_stopped = nullptr;  // given by the task once the clocks are held low
TaskHandle_t g_task = nullptr;

SensorSettings g_settings;
i2s_chan_handle_t g_rx = nullptr;
i2s_std_gpio_config_t g_gpio{};

// State in bits 0-3, then stuck, missing, failing.
uint8_t pack_health(const SensorHealth &h)
{
    return static_cast<uint8_t>(static_cast<uint8_t>(h.state()) | (h.stuck() ? 0x10 : 0) | (h.missing() ? 0x20 : 0) |
                                (h.failures() > 0 ? 0x40 : 0));
}

// ISR: a DMA buffer was overwritten before the task read it (the task was held up for over 60 ms).
bool IRAM_ATTR on_overflow(i2s_chan_handle_t, i2s_event_data_t *, void *)
{
    g_overruns.fetch_add(1, std::memory_order_relaxed);
    return false;
}

esp_err_t create_channel(uint32_t rate_hz)
{
    i2s_chan_config_t chan = I2S_CHANNEL_DEFAULT_CONFIG(I2S_NUM_0, I2S_ROLE_MASTER);
    chan.dma_desc_num = kDmaBuffers;
    chan.dma_frame_num = rate_hz * kBufferMs / 1000;
    ESP_RETURN_ON_ERROR(i2s_new_channel(&chan, nullptr, &g_rx), kTag, "new channel");

    const board::PinMap &pins = board::pins();
    g_gpio = {};
    g_gpio.mclk = I2S_GPIO_UNUSED;  // the ICS-43434 needs no master clock
    g_gpio.bclk = static_cast<gpio_num_t>(pins.mic_sck);
    g_gpio.ws = static_cast<gpio_num_t>(pins.mic_ws);
    g_gpio.dout = I2S_GPIO_UNUSED;
    g_gpio.din = static_cast<gpio_num_t>(pins.mic_sd);

    i2s_std_config_t std{};
    std.clk_cfg = I2S_STD_CLK_DEFAULT_CONFIG(rate_hz);  // PLL_F160M on the C6; BCLK = 64 fs
    std.slot_cfg = I2S_STD_PHILIPS_SLOT_DEFAULT_CONFIG(I2S_DATA_BIT_WIDTH_32BIT, I2S_SLOT_MODE_MONO);
    // The C6's default for mono is both slots; the microphone (SELECT low) is in the left one, the
    // slot after WS falls.
    std.slot_cfg.slot_mask = I2S_STD_SLOT_LEFT;
    std.gpio_cfg = g_gpio;
    ESP_RETURN_ON_ERROR(i2s_channel_init_std_mode(g_rx, &std), kTag, "standard mode");

    const i2s_event_callbacks_t callbacks{.on_recv = nullptr,
                                          .on_recv_q_ovf = on_overflow,
                                          .on_sent = nullptr,
                                          .on_send_q_ovf = nullptr};
    ESP_RETURN_ON_ERROR(i2s_channel_register_event_callback(g_rx, &callbacks, nullptr), kTag, "callbacks");
    return ESP_OK;
}

// Stops the clock and holds SCK and WS low as plain outputs. The level is set before the direction, so
// the pins go low at once; gpio_reset_pin() is not used, it would switch the pull-up on.
void stop_clocks()
{
    if (const esp_err_t err = i2s_channel_disable(g_rx); err != ESP_OK && err != ESP_ERR_INVALID_STATE) {
        ESP_LOGW(kTag, "channel not stopped: %s", esp_err_to_name(err));
    }
    for (const gpio_num_t pin : {g_gpio.bclk, g_gpio.ws}) {
        gpio_set_level(pin, 0);
        gpio_set_direction(pin, GPIO_MODE_OUTPUT);
    }
}

// Attaches the pins to the I2S peripheral again and starts the clock.
//
// SCK and WS at drive strength 1 (about 10 mA instead of the default 20 mA): the lines are some 90 mm
// long and have no series resistors (docs/hardware/rev-2.0.md, "lower their drive strength"), as the
// display's lines. Not weaker without a scope on the pad: the ICS-43434 allows at most 25 ns rise and
// fall time on SCK (DS-000069, table 5). The drive bits sit in the pad's IO_MUX register, which neither
// the I2S driver nor gpio_set_direction() writes in ESP-IDF 6.1.1; they are set again at every start
// anyway, so they hold after every rail cycle whatever the drivers do.
esp_err_t start_clocks()
{
    ESP_RETURN_ON_ERROR(i2s_channel_reconfig_std_gpio(g_rx, &g_gpio), kTag, "pins");
    for (const gpio_num_t pin : {g_gpio.bclk, g_gpio.ws}) {
        ESP_RETURN_ON_ERROR(gpio_set_drive_capability(pin, GPIO_DRIVE_CAP_1), kTag, "drive strength IO%d", pin);
    }
    ESP_RETURN_ON_ERROR(i2s_channel_enable(g_rx), kTag, "enable");
    return ESP_OK;
}

class Runner {
public:
    explicit Runner(uint32_t rate_hz)
        : rate_hz_(rate_hz), filter_(design_a_weighting(rate_hz)), meter_(rate_hz)
    {
    }

    void run()
    {
        for (;;) {
            if (const esp_err_t err = start_clocks(); err != ESP_OK) {
                ESP_LOGW(kTag, "ICS-43434: clock not started: %s", esp_err_to_name(err));
                health_.failed();
                publish_health();
            } else {
                measure();
            }
            // The clocks are stopped and held low from here: for a rail cycle, or because the microphone
            // is missing (then it is tried again after 5 minutes, or after the next rail cycle).
            stop_clocks();
            if (!g_stop_requested.load()) {
                ulTaskNotifyTake(pdTRUE, pdMS_TO_TICKS(kRetryMissingMs));
            }
            if (g_stop_requested.load()) {
                xSemaphoreGive(g_stopped);
                while (g_stop_requested.load()) {  // until after_rail_on()
                    ulTaskNotifyTake(pdTRUE, portMAX_DELAY);
                }
                health_.rail_cycled();
                if (health_.missing() && !missing_logged_) {
                    missing_logged_ = true;
                    ESP_LOGE(kTag, "ICS-43434: no signal since start, not even after switching the sensor rail; "
                                   "a missing or unsoldered part? Tried again every 5 minutes");
                }
            }
            publish_health();
        }
    }

private:
    // Runs until a rail cycle is asked for, or the microphone counts as missing after at least one
    // second of trying.
    void measure()
    {
        const bool quiet = health_.missing();  // a retry of a missing microphone logs nothing
        filter_.reset();
        meter_.restart();
        check_.restart();
        uint32_t discard = startup_discard_samples(rate_hz_);
        bool counting = false;  // blocks go into the levels only once a second had signal
        uint32_t seconds = 0;
        uint32_t silent_ms = 0;  // time without any buffer while the clock should run
        uint32_t overruns_seen = g_overruns.load();
        for (;;) {
            if (g_stop_requested.load()) {
                return;
            }
            size_t bytes = 0;
            const esp_err_t err = i2s_channel_read(g_rx, buffer_.data(), sizeof(buffer_), &bytes, kReadTimeoutMs);
            if (err != ESP_OK && err != ESP_ERR_TIMEOUT) {
                ESP_LOGW(kTag, "read failed: %s", esp_err_to_name(err));
            }
            const std::size_t frames = bytes / sizeof(int32_t);
            for (std::size_t i = 0; i < frames; ++i) {
                const int32_t sample = sample_from_slot(buffer_[i]);
                if (discard > 0) {
                    --discard;
                    continue;
                }
                check_.add(sample);
                if (meter_.add(filter_.process(sample)) && counting) {
                    std::lock_guard<std::mutex> lock(g_levels_lock);
                    g_levels.add_block(meter_.block_mean_square());
                }
            }
            bool second = false;
            bool alive = false;
            if (frames == 0) {
                // No buffer at all: the I2S peripheral does not run. A second of that counts as a second
                // without signal.
                silent_ms += kReadTimeoutMs;
                if (silent_ms >= 1000) {
                    silent_ms = 0;
                    check_.restart();
                    second = true;
                }
            } else {
                silent_ms = 0;
                if (check_.count() >= rate_hz_) {
                    alive = check_.alive();
                    check_.restart();
                    second = true;
                }
            }
            if (second) {
                ++seconds;
                second_done(alive, quiet);
                counting = alive;
            }
            if (const uint32_t o = g_overruns.load(); o != overruns_seen) {
                ESP_LOGW(kTag, "%" PRIu32 " DMA buffers lost (the task was held up)", o - overruns_seen);
                overruns_seen = o;
            }
            if (health_.missing() && seconds > 0) {
                return;
            }
        }
    }

    void second_done(bool alive, bool quiet)
    {
        if (alive) {
            if (health_.failures() > 0 || !health_.ever_worked()) {
                ESP_LOGI(kTag, "ICS-43434: signal at %" PRIu32 " Hz", rate_hz_);
            }
            health_.ok();
            missing_logged_ = false;
        } else {
            if (health_.failures() == 0 && !quiet) {
                ESP_LOGW(kTag, "ICS-43434: no signal (all samples the same)");
            }
            health_.failed();
        }
        publish_health();
    }

    void publish_health() { g_health = pack_health(health_); }

    uint32_t rate_hz_;
    AWeighting filter_;
    BlockMeter meter_;
    SignalCheck check_;
    SensorHealth health_{kStuckSeconds};
    bool missing_logged_ = false;
    std::array<int32_t, kMaxBufferFrames> buffer_{};
};

void task(void *arg)
{
    static_cast<Runner *>(arg)->run();
}

}  // namespace

esp_err_t start(const SensorSettings &settings)
{
    if (g_running) {
        return ESP_ERR_INVALID_STATE;
    }
    const board::PinMap &pins = board::pins();
    ESP_RETURN_ON_FALSE(pins.mic_sd != board::kNoPin, ESP_ERR_NOT_SUPPORTED, kTag, "no microphone on this board");
    ESP_RETURN_ON_FALSE(valid_mic_rate(settings.ics43434_rate_hz), ESP_ERR_INVALID_ARG, kTag, "sample rate");
    g_settings = settings;
    g_stopped = xSemaphoreCreateBinary();
    ESP_RETURN_ON_FALSE(g_stopped != nullptr, ESP_ERR_NO_MEM, kTag, "semaphore");
    ESP_RETURN_ON_ERROR(create_channel(settings.ics43434_rate_hz), kTag, "I2S");
    // The runner lives as long as the device: the task never ends.
    static Runner runner(settings.ics43434_rate_hz);
    const BaseType_t ok = xTaskCreate(task, "mic", kStackBytes, &runner, kPriority, &g_task);
    ESP_RETURN_ON_FALSE(ok == pdPASS, ESP_ERR_NO_MEM, kTag, "task create");
    g_running = true;
    ESP_LOGI(kTag, "ICS-43434: %u Hz, calibration offset %s dB; only levels leave the microphone task",
             static_cast<unsigned>(settings.ics43434_rate_hz), format_offset_db(settings.ics43434_offset_tenths_db).text);
    return ESP_OK;
}

bool running() { return g_running; }

void before_rail_off()
{
    if (!g_running) {
        return;
    }
    xSemaphoreTake(g_stopped, 0);  // a stale give from before
    g_stop_requested = true;
    // The task gives it once it has stopped (within one read, 50 ms), or, if the clocks are already
    // stopped for a missing microphone, as soon as this notification wakes it.
    xTaskNotifyGive(g_task);
    if (xSemaphoreTake(g_stopped, pdMS_TO_TICKS(kStopWaitMs)) != pdTRUE) {
        ESP_LOGW(kTag, "clocks not confirmed stopped before the sensor rail goes off");
    }
}

void after_rail_on()
{
    if (!g_running) {
        return;
    }
    g_stop_requested = false;
    xTaskNotifyGive(g_task);
}

SensorState state()
{
    if (!g_running) {
        return SensorState::Unknown;
    }
    return static_cast<SensorState>(g_health.load() & 0x0F);
}
bool stuck() { return (g_health.load() & 0x10) != 0; }
bool missing() { return (g_health.load() & 0x20) != 0; }
bool failing() { return (g_health.load() & 0x40) != 0; }

SoundLevels take_levels()
{
    std::lock_guard<std::mutex> lock(g_levels_lock);
    return g_levels.take(g_settings.ics43434_offset_tenths_db);
}

}  // namespace sensors::mic
