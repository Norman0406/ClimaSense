#include "display/display.h"

#include <atomic>
#include <cinttypes>
#include <mutex>

#include "esp_check.h"
#include "esp_log.h"
#include "esp_timer.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#include "board/board.h"
#include "display/canvas.h"
#include "display/recovery.h"
#include "display/refresh_policy.h"
#include "display/ssd1680.h"
#include "esp_panel_bus.h"
#include "sensors/sensor_task.h"

namespace display {

namespace {

constexpr const char *kTag = "display";
constexpr uint32_t kStackBytes = 4096;  // drawing, log formatting, two screens; the pictures are static
// Above the app task (priority 1), below the sensor task: a refresh is never urgent.
constexpr UBaseType_t kPriority = 2;
// After a failed refresh the next attempt comes this much later; after kMaxFailures in a row the
// panel counts as missing.
constexpr int kMaxFailures = 3;

EspPanelBus g_bus;
Ssd1680 g_panel(g_bus);
Canvas g_canvas;      // the picture being drawn and sent
Frame g_shown_frame;  // the picture on the panel, which a partial refresh starts from
Settings g_settings;  // set by start(), before the task exists

// The handover from show(): the latest screen asked for.
std::mutex g_lock;
Screen g_wanted;
bool g_has_wanted = false;
int64_t g_runtime_us = -1;  // protected by g_lock

TaskHandle_t g_task = nullptr;
std::atomic<bool> g_working{false};
std::atomic<Startup> g_startup{Startup::Pending};
std::atomic<bool> g_full_requested{false};  // refresh_full()

uint32_t uptime_s() { return static_cast<uint32_t>(esp_timer_get_time() / 1'000'000); }

const char *to_string(ScreenKind kind)
{
    switch (kind) {
    case ScreenKind::Start:  return "start";
    case ScreenKind::Values: return "values";
    case ScreenKind::Setup:  return "setup";
    case ScreenKind::Update: return "update";
    }
    return "?";
}

// The app requests an orderly stop. Supervise it here, independently of
// both the app and sensor task. No more SPI transactions after this fault.
void supervise_shutdown(int64_t started)
{
    for (;;) {
        const auto action = shutdown_action(esp_timer_get_time() - started, sensors::rail_fault(),
                                            sensors::sensor_rail_applied(false), board::sensor_rail_on(),
                                            board::radar_supply_on());
        if (action == ShutdownAction::Complete) {
            return;
        }
        if (action == ShutdownAction::Isolate) {
            if (!board::inhibit_sensor_rail(board::CutoffReason::PanelFault)) {
                ESP_LOGE(kTag, "optional supply isolation failed, retrying");
                do {
                    vTaskDelay(pdMS_TO_TICKS(100));
                } while (!board::inhibit_sensor_rail(board::CutoffReason::PanelFault));
            }
            ESP_LOGE(kTag, "optional supplies forced off until reset");
            return;
        }
        vTaskDelay(pdMS_TO_TICKS(20));
    }
}

void task(void *)
{
    RefreshPolicy policy(g_settings.refresh_interval_s);
    RetryGate retry;
    TickType_t wait = portMAX_DELAY;
    int failures = 0;
    for (;;) {
        ulTaskNotifyTake(pdTRUE, wait);
        wait = portMAX_DELAY;
        Screen wanted;
        {
            std::lock_guard<std::mutex> lock(g_lock);
            if (!g_has_wanted) {
                continue;
            }
            const int64_t remaining = retry.wait_us(esp_timer_get_time(), g_runtime_us);
            if (remaining != 0) {
                if (remaining > 0) {
                    const auto ms = static_cast<uint32_t>((remaining + 999) / 1000);
                    wait = pdMS_TO_TICKS(ms) + 1;
                }
                continue;
            }
            wanted = g_wanted;
        }
        if (g_full_requested.exchange(false)) {
            policy.request_full();
        }
        const RefreshPolicy::Decision decision = policy.decide(wanted, uptime_s());
        if (decision.refresh == Refresh::None) {
            if (decision.retry_in_s > 0) {
                // Bound the millisecond-to-tick multiplication on 32-bit targets.
                const uint32_t seconds = decision.retry_in_s > 3600 ? 3600 : decision.retry_in_s;
                wait = pdMS_TO_TICKS(seconds * 1000);
            }
            continue;
        }

        render(wanted, g_canvas);
        const bool full = decision.refresh == Refresh::Full;
        const int64_t started = esp_timer_get_time();
        const PanelResult result =
            full ? g_panel.show_full(g_canvas.frame()) : g_panel.show_partial(g_canvas.frame(), g_shown_frame);
        // All update sources, including manual refresh and retries, converge here.
        if (!result && result.error() == PanelError::PowerUnknown) {
            const int64_t fault_at = esp_timer_get_time();
            board::block_load_enables();
            g_working = false;
            const auto previous = g_startup.exchange(Startup::PowerUnknown);
            if (previous == Startup::Ready) {
                supervise_shutdown(fault_at);
            }
            ESP_LOGE(kTag, "panel shutdown uncertain, no further refresh until reset");
            for (;;) {
                ulTaskNotifyTake(pdTRUE, portMAX_DELAY);
            }
        }
        // A failed pre-activation sequence must not look like a successful
        // qualification or queue another attempt.
        if (!result && g_startup == Startup::Pending) {
            g_working = false;
            ESP_LOGE(kTag, "panel setup failed: %s", to_string(result.error()));
            g_startup = Startup::Ready;
            vTaskSuspend(nullptr);
        }
        g_startup = Startup::Ready;
        const auto took_ms = static_cast<uint32_t>((esp_timer_get_time() - started) / 1000);
        if (result) {
            failures = 0;
            g_shown_frame = g_canvas.frame();
            policy.done(wanted, decision.refresh, uptime_s());
            ESP_LOGI(kTag, "%s screen, %s refresh, %" PRIu32 " ms", to_string(wanted.kind), full ? "full" : "partial",
                     took_ms);
#ifdef CONFIG_CLIMASENSE_PANEL_QUALIFICATION
            vTaskSuspend(nullptr);
#endif
            // In case another screen was asked for meanwhile, or is waiting for its turn.
            xTaskNotifyGive(g_task);
            continue;
        }

        policy.failed();
        ++failures;
        if (failures >= kMaxFailures) {
            ESP_LOGE(kTag, "panel: %s again (%d times in a row): no panel plugged in? Display left alone until restart",
                     to_string(result.error()), failures);
            g_working = false;
            for (;;) {
                ulTaskNotifyTake(pdTRUE, portMAX_DELAY);  // nothing more to do; the task stays, idle
            }
        }
        retry.failed(esp_timer_get_time());
        ESP_LOGW(kTag, "panel: %s after %" PRIu32 " ms; retry after at least 60 s", to_string(result.error()), took_ms);
        // Re-enter the gate to calculate the wait even without another notification.
        wait = 0;
    }
}

}  // namespace

esp_err_t start(const Settings &settings)
{
    const board::PinMap &pins = board::pins();
    if (pins.epd_cs == board::kNoPin) {
        return ESP_ERR_NOT_SUPPORTED;
    }
    ESP_RETURN_ON_FALSE(g_task == nullptr, ESP_ERR_INVALID_STATE, kTag, "started twice");
    ESP_RETURN_ON_ERROR(g_bus.open(pins), kTag, "panel lines");
    g_settings = settings;
    g_working = true;
    // Share the caller's priority during startup. On the single-core C6 a
    // higher-priority SPI polling loop could starve the caller's timeout.
    static_assert(configUSE_TIME_SLICING && configUSE_PREEMPTION);
    const BaseType_t ok = xTaskCreate(task, "display", kStackBytes, nullptr, uxTaskPriorityGet(nullptr), &g_task);
    if (ok != pdPASS) {
        g_working = false;
        g_task = nullptr;
        ESP_LOGE(kTag, "task create");
        return ESP_ERR_NO_MEM;
    }
    ESP_LOGI(kTag, "panel on SPI (SCK IO%d, MOSI IO%d, CS IO%d), booster EN# IO%d, RES IO%d, BUSY IO%d; refreshed at most every %u s",
             pins.epd_sck, pins.epd_mosi, pins.epd_cs, pins.epd_en_n, pins.epd_rst, pins.epd_busy,
             static_cast<unsigned>(settings.refresh_interval_s));
    return ESP_OK;
}

void runtime_ready()
{
    if (g_task) {
        {
            std::lock_guard<std::mutex> lock(g_lock);
            g_runtime_us = esp_timer_get_time();
        }
        vTaskPrioritySet(g_task, kPriority);
        xTaskNotifyGive(g_task);
    }
}

void show(const Screen &screen)
{
    if (!g_working) {
        return;
    }
    {
        std::lock_guard<std::mutex> lock(g_lock);
        if (g_has_wanted && g_wanted == screen) {
            return;
        }
        g_wanted = screen;
        g_has_wanted = true;
    }
    xTaskNotifyGive(g_task);
}

void refresh_full()
{
    if (!g_working) {
        return;
    }
    g_full_requested = true;
    xTaskNotifyGive(g_task);
}

bool working() { return g_working; }
Startup startup() { return g_startup.load(); }

}  // namespace display
