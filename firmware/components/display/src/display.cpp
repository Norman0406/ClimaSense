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

namespace display {

namespace {

constexpr const char *kTag = "display";
constexpr uint32_t kStackBytes = 4096;  // drawing, log formatting, two screens; the pictures are static
// Above the app task (priority 1), below the sensor task: a refresh is never urgent.
constexpr UBaseType_t kPriority = 2;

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
std::atomic<bool> g_panel_worked{false};
std::atomic<Startup> g_startup{Startup::Pending};
std::atomic<const char *> g_fault{""};  // a string literal
std::atomic<bool> g_full_requested{false};  // refresh_full()
std::atomic<bool> g_allowed{true};          // allow_refresh()
std::atomic<bool> g_waiting{false};
std::atomic<bool> g_refreshing{false};
constexpr int64_t kLongestWaitUs = 20'000'000;

// The panel was never driven, but nobody would notice from outside that the display is missing.
void not_started()
{
    g_fault = "display could not be started";
    g_startup = Startup::PowerUnknown;
}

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

void task(void *)
{
    RefreshPolicy policy(g_settings.refresh_interval_s);
    RetryGate retry;
    TickType_t wait = portMAX_DELAY;
    int64_t waiting_since_us = 0;
    PanelHealth health(g_settings.panel_expected);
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
            g_waiting = false;
            if (decision.retry_in_s > 0) {
                // Bound the millisecond-to-tick multiplication on 32-bit targets.
                const uint32_t seconds = decision.retry_in_s > 3600 ? 3600 : decision.retry_in_s;
                wait = pdMS_TO_TICKS(seconds * 1000);
            }
            continue;
        }

        if (!g_allowed) {
            const int64_t now_us = esp_timer_get_time();
            if (!g_waiting) {
                g_waiting = true;
                waiting_since_us = now_us;
            }
            if (now_us - waiting_since_us < kLongestWaitUs) {
                wait = pdMS_TO_TICKS(100);
                continue;
            }
        }
        g_refreshing = true;  // before g_waiting ends: the app keeps the tag scan off
        g_waiting = false;
        render(wanted, g_canvas);
        const bool full = decision.refresh == Refresh::Full;
        const int64_t started = esp_timer_get_time();
        const PanelResult result =
            full ? g_panel.show_full(g_canvas.frame()) : g_panel.show_partial(g_canvas.frame(), g_shown_frame);
        g_refreshing = false;
        // All update sources, including manual refresh and retries, converge here.
        // Only the display is given up: the rest of the board carries on (docs/decisions.md,
        // "Rev 2.0 display circuit by the maker's reference").
        if (!result && result.error() == PanelError::PowerUnknown) {
            g_working = false;
            g_fault = g_panel.failed_step();
            g_startup = Startup::PowerUnknown;
            ESP_LOGE(kTag, "panel: %s during a %s refresh after %" PRIu32 " ms; no further refresh. Unplug the unit and find the cause",
                     g_panel.failed_step(), full ? "full" : "partial",
                     static_cast<uint32_t>((esp_timer_get_time() - started) / 1000));
            for (;;) {
                ulTaskNotifyTake(pdTRUE, portMAX_DELAY);
            }
        }
        g_startup = Startup::Ready;
        const auto took_ms = static_cast<uint32_t>((esp_timer_get_time() - started) / 1000);
        if (g_panel.answered()) {
            health.answered();
        }
        if (result) {
            health.worked();
            g_panel_worked = true;
            g_shown_frame = g_canvas.frame();
            policy.done(wanted, decision.refresh, uptime_s());
            ESP_LOGI(kTag, "%s screen, %s refresh, %" PRIu32 " ms", to_string(wanted.kind), full ? "full" : "partial",
                     took_ms);
            // In case another screen was asked for meanwhile, or is waiting for its turn.
            xTaskNotifyGive(g_task);
            continue;
        }

        policy.failed();
        if (health.failed()) {
            const std::string_view fault = health.fault();
            ESP_LOGE(kTag, "panel: %s again (%d times in a row): %s Display left alone until restart",
                     to_string(result.error()), health.failures(),
                     fault.empty() ? "no panel plugged in?" : "a panel is fitted. Unplug the unit and find the cause.");
            g_working = false;
            if (!fault.empty()) {
                g_fault = fault.data();
                g_startup = Startup::PowerUnknown;
            }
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
    if (const esp_err_t err = g_bus.open(pins); err != ESP_OK) {
        ESP_LOGE(kTag, "panel lines: %s", esp_err_to_name(err));
        not_started();
        return err;
    }
    g_settings = settings;
    g_working = true;
    const BaseType_t ok = xTaskCreate(task, "display", kStackBytes, nullptr, kPriority, &g_task);
    if (ok != pdPASS) {
        g_working = false;
        g_task = nullptr;
        ESP_LOGE(kTag, "task create");
        not_started();
        return ESP_ERR_NO_MEM;
    }
    ESP_LOGI(kTag, "panel on SPI (SCK IO%d, MOSI IO%d, CS IO%d), D/C IO%d, RES IO%d, BUSY IO%d; refreshed at most every %u s",
             pins.epd_sck, pins.epd_mosi, pins.epd_cs, pins.epd_dc, pins.epd_rst, pins.epd_busy,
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

void allow_refresh(bool now) { g_allowed = now; }
bool refresh_waiting() { return g_waiting; }
bool refreshing() { return g_refreshing; }

bool working() { return g_working; }
bool panel_worked() { return g_panel_worked; }
Startup startup() { return g_startup.load(); }
std::string_view fault() { return g_fault.load(); }

}  // namespace display
