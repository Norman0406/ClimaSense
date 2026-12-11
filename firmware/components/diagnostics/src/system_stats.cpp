#include "diagnostics/system_stats.h"

#include <algorithm>

namespace diagnostics {

std::string_view TaskStack::name_view() const
{
    const auto end = std::find(name.begin(), name.end(), '\0');
    return {name.data(), static_cast<std::size_t>(end - name.begin())};
}

std::array<char, kTaskNameSize> task_field_name(std::string_view name)
{
    std::array<char, kTaskNameSize> out{};
    if (name.empty()) {
        name = "unnamed";
    }
    const std::size_t length = std::min(name.size(), kTaskNameSize - 1);
    for (std::size_t i = 0; i < length; ++i) {
        const char c = name[i];
        if (c >= 'A' && c <= 'Z') {
            out[i] = static_cast<char>(c - 'A' + 'a');
        } else if ((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9')) {
            out[i] = c;
        } else {
            out[i] = '_';
        }
    }
    return out;
}

bool SystemStats::add_task(std::string_view name, uint32_t free_bytes)
{
    const std::array<char, kTaskNameSize> field = task_field_name(name);
    for (std::size_t i = 0; i < task_count; ++i) {
        if (tasks[i].name == field) {
            tasks[i].free_bytes = std::min(tasks[i].free_bytes, free_bytes);
            return true;
        }
    }
    if (task_count == tasks.size()) {
        return false;
    }
    tasks[task_count++] = TaskStack{field, free_bytes};
    return true;
}

std::optional<uint32_t> SystemStats::stack_min_free_bytes() const
{
    if (task_count == 0) {
        return std::nullopt;
    }
    uint32_t least = tasks[0].free_bytes;
    for (std::size_t i = 1; i < task_count; ++i) {
        least = std::min(least, tasks[i].free_bytes);
    }
    return least;
}

std::optional<uint16_t> CpuLoad::sample(uint64_t idle, uint64_t total)
{
    const bool usable = has_last_ && total > last_total_ && idle >= last_idle_;
    const uint64_t elapsed = total - last_total_;
    // The idle task cannot have run for longer than the time that passed: a guard, not a case seen.
    const uint64_t idled = std::min(idle - last_idle_, elapsed);
    has_last_ = true;
    last_idle_ = idle;
    last_total_ = total;
    if (!usable) {
        return std::nullopt;
    }
    const uint64_t busy = elapsed - idled;
    return static_cast<uint16_t>((busy * 1000 + elapsed / 2) / elapsed);
}

}  // namespace diagnostics
