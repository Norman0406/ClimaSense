// The cause of a crash named from the CPU's mcause register, for a core dump that carries no
// panic reason (release 0.11.0's stack overflow was reported as "unknown"). Pure, tested on the PC.
#pragma once

#include <cstdint>
#include <string_view>

namespace diagnostics {

// ESP-IDF's own wording (components/esp_system/port/arch/riscv/panic_arch.c, ESP-IDF 6.1.1):
// RISC-V exception codes 0 to 15, and the interrupts the ESP32-C6 panics on (soc.h): 24 interrupt
// watchdog, 25 cache error, 26 memory protection, 27 assist debug, which the hardware stack guard
// uses. The interrupt bit (bit 31) is ignored. Empty for any other value.
std::string_view crash_cause_name(uint32_t mcause);

}  // namespace diagnostics
