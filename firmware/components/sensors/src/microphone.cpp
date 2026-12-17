#include "sensors/microphone.h"

#include <array>
#include <atomic>
#include <cinttypes>
#include <cstdint>
#include <mutex>
#include <span>

#include "driver/gpio.h"
#include "driver/i2s_std.h"
#include "esp_attr.h"
#include "esp_check.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/semphr.h"
#include "freertos/task.h"

#include "board/board.h"
#include "sensors/mic_stream.h"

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
// How long before_rail_off() waits for the task to stop the clocks.
constexpr uint32_t kStopWaitMs = 500;

// Shared with the other tasks.
std::mutex g_levels_lock;
LevelWindow g_levels;
std::atomic<uint8_t> g_health{0};  // pack_health() (sensors/mic_stream.h)
std::atomic<bool> g_stop_requested{false};
std::atomic<bool> g_rail_cycled{false};
std::atomic<bool> g_running{false};
std::atomic<uint32_t> g_overruns{0};
SemaphoreHandle_t g_stopped = nullptr;  // given by the task once the clocks are held low
TaskHandle_t g_task = nullptr;

SensorSettings g_settings;
i2s_chan_handle_t g_rx = nullptr;
i2s_std_gpio_config_t g_gpio{};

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

bool disable_channel()
{
    if (const esp_err_t err = i2s_channel_disable(g_rx); err != ESP_OK && err != ESP_ERR_INVALID_STATE) {
        ESP_LOGW(kTag, "channel not stopped: %s", esp_err_to_name(err));
        return false;
    }
    return true;
}

// The board owns the held pads during a forced cutoff. Stop DMA without
// reconfiguring the pins or waiting for the sensor task to request a stop.
void park_if_cutoff(bool stopped = false)
{
    if (!board::sensor_cutoff_requested()) {
        return;
    }
    while (!stopped && !disable_channel()) {
        vTaskDelay(pdMS_TO_TICKS(kStopWaitMs));
    }
    for (;;) {
        ulTaskNotifyTake(pdTRUE, portMAX_DELAY);
    }
}

// Normal rail cycle only. Set the level before the direction so SCK and WS
// go low at once. A GPIO reset would switch the pull-up on.
bool stop_clocks()
{
    bool safe = disable_channel();
    if (board::sensor_cutoff_requested()) {
        return false;
    }
    for (const gpio_num_t pin : {g_gpio.bclk, g_gpio.ws}) {
        if (gpio_set_level(pin, 0) != ESP_OK) {
            safe = false;
        }
        if (gpio_set_direction(pin, GPIO_MODE_OUTPUT) != ESP_OK) {
            safe = false;
        }
    }
    return safe;
}

// Attaches the pins to the I2S peripheral again and starts the clock.
//
// SCK and WS at drive strength 1 (about 10 mA instead of the default 20 mA): the lines are some 110 mm
// long, with 100 ohm in series at the module on revision 2.0 (R29, R30; 33 ohm on the drawings of
// 2026-12-09 to 2026-12-12, no board was built with those), sized for this strength: about 60 to
// 66 ohm of pin (an assumption: Espressif states 16.5 ohm, for strength 3 alone) plus 100 ohm is at or
// above the lines' 100 to 146 ohm, so the edge arrives at the microphone once and stays at 3.3 V
// (docs/hardware/rev-2.0.md, "Microphone and light sensor"). Never stronger: at strength 3 the edge
// can pass the microphone's V_DD + 0.3 V (DS-000069, table 6), and on the bottom layer WS runs 65 mm
// beside the sensor bus's SDA and SCK 64 mm beside SD, 0.2 mm apart: the risk review of 2026-12-09
// estimated the crosstalk, with 33 ohm, at about 0.2 V (0.4 V at an open end) at this strength
// against the C6's 0.83 V margin, and at about 0.6 V (1.2 V) at the default strength. Not weaker
// without a scope on the pad: the ICS-43434 allows at most 25 ns rise and fall time on SCK
// (DS-000069, table 5), and the edge takes up to 10 ns as it is. The drive bits sit in the pad's
// IO_MUX register, which neither the I2S driver nor gpio_set_direction() writes in ESP-IDF 6.1.1; they
// are set again at every start anyway, so they hold after every rail cycle whatever the drivers do.
esp_err_t start_clocks()
{
    ESP_RETURN_ON_ERROR(i2s_channel_reconfig_std_gpio(g_rx, &g_gpio), kTag, "pins");
    for (const gpio_num_t pin : {g_gpio.bclk, g_gpio.ws}) {
        ESP_RETURN_ON_ERROR(gpio_set_drive_capability(pin, GPIO_DRIVE_CAP_1), kTag, "drive strength IO%d", pin);
    }
    if (board::sensor_cutoff_requested()) {
        return ESP_ERR_INVALID_STATE;
    }
    ESP_RETURN_ON_ERROR(i2s_channel_enable(g_rx), kTag, "enable");
    return ESP_OK;
}

// The task's loop: reads the channel, waits and hands over. What it decides is in MicStream and
// MicHealth (sensors/mic_stream.h), tested on the PC.
class Runner {
public:
    explicit Runner(uint32_t rate_hz) : rate_hz_(rate_hz), frames_(rate_hz * kBufferMs / 1000), stream_(rate_hz) {}

    void run()
    {
        for (;;) {
            park_if_cutoff();
            if (const esp_err_t err = start_clocks(); err != ESP_OK) {
                ESP_LOGW(kTag, "ICS-43434: clock not started: %s", esp_err_to_name(err));
                health_.start_failed();
                publish_health();
            } else {
                measure();
            }
            // The clocks are stopped and held low from here: for a rail cycle, or because the microphone
            // is missing (then it is tried again after 5 minutes, or after the next rail cycle).
            park_if_cutoff();
            const bool safe = stop_clocks();
            park_if_cutoff(safe);
            if (!g_stop_requested.load()) {
                // If stopping failed, keep checking for an emergency even
                // while the sensor owner is unable to send a notification.
                const auto start = xTaskGetTickCount();
                const auto retry = pdMS_TO_TICKS(MicHealth::kRetryMissingMs);
                while (!g_stop_requested.load() && xTaskGetTickCount() - start < retry) {
                    ulTaskNotifyTake(pdTRUE, safe ? retry : pdMS_TO_TICKS(kStopWaitMs));
                    park_if_cutoff(safe);
                }
            }
            if (g_stop_requested.load()) {
                while (g_stop_requested.load()) {  // until resume()
                    // Resume and another stop can arrive before this task runs.
                    // Acknowledge again if the clocks are still parked.
                    if (safe) {
                        xSemaphoreGive(g_stopped);
                    }
                    ulTaskNotifyTake(pdTRUE, safe ? portMAX_DELAY : pdMS_TO_TICKS(kStopWaitMs));
                    park_if_cutoff(safe);
                }
                if (g_rail_cycled.exchange(false)) {
                    log(health_.rail_cycled());
                }
            }
            publish_health();
        }
    }

private:
    // Runs until a rail cycle is asked for, or the microphone counts as missing after at least one
    // second of trying. One DMA buffer (10 ms) is read at a time.
    void measure()
    {
        health_.run_started();
        stream_.restart();
        uint32_t overruns_seen = g_overruns.load();
        for (;;) {
            if (g_stop_requested.load() || board::sensor_cutoff_requested()) {
                return;
            }
            size_t bytes = 0;
            const esp_err_t err =
                i2s_channel_read(g_rx, buffer_.data(), frames_ * sizeof(int32_t), &bytes, kReadTimeoutMs);
            if (board::sensor_cutoff_requested()) {
                return;  // discard a buffer completed across isolation
            }
            if (err != ESP_OK && err != ESP_ERR_TIMEOUT) {
                ESP_LOGW(kTag, "read failed: %s", esp_err_to_name(err));
            }
            const std::size_t frames = bytes / sizeof(int32_t);
            const bool second = frames == 0 ? stream_.idle(kReadTimeoutMs)
                                            : stream_.add(std::span<const int32_t>(buffer_.data(), frames));
            if (second) {
                if (const auto blocks = stream_.blocks(); !blocks.empty()) {
                    std::lock_guard<std::mutex> lock(g_levels_lock);
                    for (const double block : blocks) {
                        g_levels.add_block(block);
                    }
                }
                log(health_.second(stream_.second_alive()));
                publish_health();
            }
            if (const uint32_t o = g_overruns.load(); o != overruns_seen) {
                ESP_LOGW(kTag, "%" PRIu32 " DMA buffers lost (the task was held up)", o - overruns_seen);
                overruns_seen = o;
            }
            if (health_.give_up()) {
                return;
            }
        }
    }

    void log(MicHealth::Note note) const
    {
        switch (note) {
        case MicHealth::Note::None:
            break;
        case MicHealth::Note::Signal:
            ESP_LOGI(kTag, "ICS-43434: signal at %" PRIu32 " Hz", rate_hz_);
            break;
        case MicHealth::Note::NoSignal:
            ESP_LOGW(kTag, "ICS-43434: no signal (all samples the same)");
            break;
        case MicHealth::Note::Missing:
            ESP_LOGE(kTag, "ICS-43434: no signal since start, not even after switching the sensor rail; "
                           "a missing or unsoldered part? Tried again every 5 minutes");
            break;
        }
    }

    void publish_health() { g_health = pack_health(health_.health()); }

    uint32_t rate_hz_;
    uint32_t frames_;  // one DMA buffer
    MicStream stream_;
    MicHealth health_;
    std::array<int32_t, kMaxBufferFrames> buffer_{};
};

void task(void *arg)
{
    static_cast<Runner *>(arg)->run();
}

}  // namespace

esp_err_t start(const SensorSettings &settings)
{
    if (g_running || board::sensor_cutoff_requested()) {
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

bool before_rail_off()
{
    if (board::sensor_cutoff_requested()) {
        return false;
    }
    if (!g_running) {
        // A partially initialized channel may have claimed the pins.
        return g_rx == nullptr || stop_clocks();
    }
    xSemaphoreTake(g_stopped, 0);  // a stale give from before
    g_stop_requested = true;
    // The task gives it once it has stopped (within one read, 50 ms), or, if the clocks are already
    // stopped for a missing microphone, as soon as this notification wakes it.
    xTaskNotifyGive(g_task);
    if (xSemaphoreTake(g_stopped, pdMS_TO_TICKS(kStopWaitMs)) != pdTRUE) {
        ESP_LOGE(kTag, "clock shutdown unconfirmed, keep sensor power on");
        return false;
    }
    return true;
}

void resume(bool rail_cycled)
{
    if (!g_running || board::sensor_cutoff_requested()) {
        return;
    }
    // A pause to recondition a returning gas sensor is not a microphone recovery.
    if (rail_cycled) {
        g_rail_cycled = true;
    }
    g_health = 0;  // Unknown until the parked task publishes health again.
    g_stop_requested = false;
    xTaskNotifyGive(g_task);
}

SensorState state()
{
    if (!g_running) {
        return SensorState::Unknown;
    }
    return unpack_health(g_health.load()).state;
}
bool stuck() { return unpack_health(g_health.load()).stuck; }
bool missing() { return unpack_health(g_health.load()).missing; }
bool failing() { return unpack_health(g_health.load()).failing; }

SoundLevels take_levels()
{
    std::lock_guard<std::mutex> lock(g_levels_lock);
    return g_levels.take(g_settings.ics43434_offset_tenths_db);
}

}  // namespace sensors::mic
