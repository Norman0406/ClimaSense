// What the firmware itself uses of the chip: heap, each task's stack and the CPU load. The record
// that the state message carries (telemetry/payload.h) and the arithmetic behind it. Pure, tested
// on the PC; diagnostics::sample_system() (diagnostics.h) fills it on the device.
#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <string_view>

namespace diagnostics {

// Room for every task, FreeRTOS's and ESP-IDF's own included. The firmware starts up to eight
// itself (setup portal and update included); how many ESP-IDF adds is not counted on a board yet.
// With more tasks than this, FreeRTOS lists none and the sample says so in the log.
inline constexpr std::size_t kMaxTasks = 32;
// FreeRTOS's limit for a task's name, with its end mark (configMAX_TASK_NAME_LEN, ESP-IDF's default).
inline constexpr std::size_t kTaskNameSize = 16;

// One task's stack: the least it has had free since the task started.
struct TaskStack {
    std::array<char, kTaskNameSize> name{};  // as in the field's name: a to z, 0 to 9 and '_', ends with 0
    uint32_t free_bytes = 0;

    std::string_view name_view() const;
};

struct SystemStats {
    uint32_t heap_free_bytes = 0;           // now
    uint32_t heap_min_free_bytes = 0;       // the least since start
    uint32_t heap_largest_block_bytes = 0;  // the largest piece that can be allocated now
    // Share of the time since the last sample in which a task other than the idle task ran, in
    // tenths of a percent. Empty in the first sample after start.
    std::optional<uint16_t> cpu_load_permille;
    std::array<TaskStack, kMaxTasks> tasks{};
    std::size_t task_count = 0;

    // Adds a task under its name as a field's name (task_field_name). Two tasks whose names come
    // out the same share one entry, with the smaller value. With the table full, a further name is
    // dropped: false.
    bool add_task(std::string_view name, uint32_t free_bytes);

    // The smallest free_bytes of all tasks; empty without tasks.
    std::optional<uint32_t> stack_min_free_bytes() const;
};

// A task's name as part of a JSON key and a Prometheus metric name: lower case, everything but a
// letter or a digit as '_', at most 15 characters: "Tmr Svc" -> "tmr_svc", "IDLE" -> "idle". An
// empty name is "unnamed".
std::array<char, kTaskNameSize> task_field_name(std::string_view name);

// CPU load from FreeRTOS's run-time counters (microseconds, 64 bit, so they never wrap): what the
// idle task did not get of the time between two samples.
class CpuLoad {
public:
    // `idle` is the idle task's run time so far, `total` the time since start. Tenths of a percent,
    // 0 to 1000. Empty for the first sample, and when no time has passed or a counter ran backwards
    // (then the next sample starts from this one).
    std::optional<uint16_t> sample(uint64_t idle, uint64_t total);

private:
    bool has_last_ = false;
    uint64_t last_idle_ = 0;
    uint64_t last_total_ = 0;
};

}  // namespace diagnostics
