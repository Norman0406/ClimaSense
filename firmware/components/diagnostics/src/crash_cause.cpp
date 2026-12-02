#include "diagnostics/crash_cause.h"

#include <array>

namespace diagnostics {

std::string_view crash_cause_name(uint32_t mcause)
{
    static constexpr std::array<std::string_view, 16> kExceptions = {
        "Instruction address misaligned",
        "Instruction access fault",
        "Illegal instruction",
        "Breakpoint",
        "Load address misaligned",
        "Load access fault",
        "Store address misaligned",
        "Store access fault",
        "Environment call from U-mode",
        "Environment call from S-mode",
        {},
        "Environment call from M-mode",
        "Instruction page fault",
        "Load page fault",
        {},
        "Store page fault",
    };
    const uint32_t code = mcause & 0x7FFF'FFFFu;
    if (code < kExceptions.size()) {
        return kExceptions[code];
    }
    switch (code) {
    case 24:
        return "Interrupt wdt timeout";
    case 25:
        return "Cache error";
    case 26:
        return "Memory protection fault";
    case 27:
        return "Stack protection fault (stack overflow)";
    default:
        return {};
    }
}

}  // namespace diagnostics
