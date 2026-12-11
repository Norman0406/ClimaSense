// diagnostics::sample_system(): heap, task stacks and CPU load from ESP-IDF and FreeRTOS.
#include "diagnostics/diagnostics.h"

#include <cstring>

#include "esp_heap_caps.h"
#include "esp_log.h"
#include "esp_system.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "sdkconfig.h"

#if !defined(CONFIG_FREERTOS_GENERATE_RUN_TIME_STATS) || !defined(CONFIG_FREERTOS_RUN_TIME_COUNTER_TYPE_U64)
#error "sdkconfig is older than sdkconfig.defaults (FreeRTOS run-time stats): delete it or run idf.py fullclean"
#endif

namespace diagnostics {

namespace {

constexpr const char *kTag = "diagnostics";

// Static: about 1.5 KB, too much for the caller's stack. Only the app task samples.
TaskStatus_t g_tasks[kMaxTasks];
CpuLoad g_cpu_load;
bool g_too_many_logged = false;

}  // namespace

void sample_system(SystemStats &out)
{
    out = {};
    out.heap_free_bytes = esp_get_free_heap_size();
    out.heap_min_free_bytes = esp_get_minimum_free_heap_size();
    out.heap_largest_block_bytes = static_cast<uint32_t>(heap_caps_get_largest_free_block(MALLOC_CAP_DEFAULT));

    // One walk over all tasks gives each one's stack mark and run time. A task's name is read from
    // the task itself, which is gone once a task that ended is cleared away: the scheduler stays
    // stopped until the names are copied, so that none can be. Interrupts stay on. FreeRTOS finds a
    // stack's mark by counting its untouched bytes, so the stop lasts as long as counting the unused
    // stack of all tasks takes (estimated at a millisecond or two, not measured).
    configRUN_TIME_COUNTER_TYPE total = 0;
    configRUN_TIME_COUNTER_TYPE idle = 0;
    const TaskHandle_t idle_task = xTaskGetIdleTaskHandle();
    vTaskSuspendAll();
    const UBaseType_t count = uxTaskGetSystemState(g_tasks, kMaxTasks, &total);
    for (UBaseType_t i = 0; i < count; ++i) {
        const TaskStatus_t &task = g_tasks[i];
        const char *name = task.pcTaskName != nullptr ? task.pcTaskName : "";
        // In bytes: ESP-IDF's stacks are counted in bytes, not words.
        out.add_task({name, strnlen(name, configMAX_TASK_NAME_LEN)}, task.usStackHighWaterMark);
        if (task.xHandle == idle_task) {
            idle = task.ulRunTimeCounter;
        }
    }
    xTaskResumeAll();

    if (count == 0) {
        // More tasks than the table holds: FreeRTOS then lists none.
        if (!g_too_many_logged) {
            g_too_many_logged = true;
            ESP_LOGW(kTag, "%u tasks, room for %u: task stacks and CPU load are not reported",
                     static_cast<unsigned>(uxTaskGetNumberOfTasks()), static_cast<unsigned>(kMaxTasks));
        }
        return;
    }
    out.cpu_load_permille = g_cpu_load.sample(idle, total);
}

}  // namespace diagnostics
