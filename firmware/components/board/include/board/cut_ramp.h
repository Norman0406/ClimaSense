// How IO2 goes high when the unit switches itself off (revision 2.0). Pure, tested on the PC.
//
// The input switch (U15) has two thresholds on its current signal: above the first (about 0.61 V) for 0.5
// to 1.5 ms it switches off and stays off; above the second (twice that) it switches off at once and comes
// back by itself (TPS25947 data sheet, figure 7-3). IO2 high adds 0.87 V through R22 and R42, the load 0.22 V
// per ampere. At once, that jumps past the second threshold from about 1.6 A on (finding F446). So the signal
// has to rise slowly enough to stay between the two for longer than the timer.
//
// C49 sits on IO2 itself, so an ordinary PWM would discharge it again. Instead the pin is only ever driven
// high, for a short pulse every 20 us, and is an input in between. The pulses grow by 1/256 each time, from
// 0.05 us to the whole period in 31 ms. The first ones lift the signal within some 2 ms by 0.03 to 0.6 V,
// depending on the driver's strength and on the time the instructions take. From then on, growing by a
// factor and not by a fixed step keeps the rise below some 45 mV per ms whatever that strength is.
#pragma once

#include <cstdint>

namespace board {

inline constexpr uint32_t kRampPeriodUs = 20;

// Pulse widths in 1/256 of a processor cycle. Inlined, because the pulses run from RAM.
[[gnu::always_inline]] constexpr uint32_t first_pulse(uint32_t cycles_per_us) { return (cycles_per_us << 8U) / 20U; }
[[gnu::always_inline]] constexpr uint32_t next_pulse(uint32_t width) { return width + (width >> 8U); }
[[gnu::always_inline]] constexpr uint32_t whole_period(uint32_t cycles_per_us)
{
    return (cycles_per_us * kRampPeriodUs) << 8U;
}

}  // namespace board
