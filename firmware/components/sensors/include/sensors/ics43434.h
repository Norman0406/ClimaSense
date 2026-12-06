// TDK InvenSense ICS-43434 I2S microphone (revision 2.0): the parts of its driver that need no
// ESP-IDF. Pure, tested on the PC. Written, not run on a board.
//
// The microphone sends 24-bit two's complement samples, MSB first, in a 32-bit slot of a 64-clock
// frame (Philips I2S). With SELECT tied low it uses the left slot, the one after WS falls. Its data
// sheet (TDK DS-000069) gives the SCK range 0.4 to 3.3 MHz: 16 kHz needs 1.024 MHz (the microphone's
// low-power mode, 6.25 to 18.75 kHz), 48 kHz needs 3.072 MHz (high-performance mode). It needs 2^15
// SCK cycles after the clock starts before its output is valid, plus 20 ms for its filters to
// settle (the start-up time in the data sheet); those samples are thrown away after every start.
#pragma once

#include <cstdint>

namespace sensors::mic {

// The 24-bit sample in a 32-bit I2S slot (its low 8 bits are zero or noise).
constexpr int32_t sample_from_slot(int32_t slot) { return slot >> 8; }

inline constexpr uint32_t kSckPerFrame = 64;
inline constexpr uint32_t kStartupSckCycles = 32'768;
inline constexpr uint32_t kStartupSettleMs = 20;

// How long the samples after a start are thrown away: the 2^15 clock cycles and 20 ms above, rounded
// up to the next 10 ms. 60 ms at 16 kHz, 40 ms at 48 kHz.
constexpr uint32_t startup_discard_ms(uint32_t sample_rate_hz)
{
    const uint32_t sck_hz = sample_rate_hz * kSckPerFrame;
    const uint32_t cycles_ms = (kStartupSckCycles * 1000u + sck_hz - 1) / sck_hz;
    return (cycles_ms + kStartupSettleMs + 9) / 10 * 10;
}
constexpr uint32_t startup_discard_samples(uint32_t sample_rate_hz)
{
    return startup_discard_ms(sample_rate_hz) * sample_rate_hz / 1000;
}

// Whether the microphone is there and sending: over a stretch of samples (the first second after a
// start, then every second), its output must move. A missing or unsoldered part leaves SD where R25
// holds it, low: all zeros. A part that hangs sends a constant. A working one never does: its own
// noise (about -90 dBFS, some 4 to 5 bits at 24 bits) changes every sample.
class SignalCheck {
public:
    void add(int32_t sample24)
    {
        min_ = count_ == 0 || sample24 < min_ ? sample24 : min_;
        max_ = count_ == 0 || sample24 > max_ ? sample24 : max_;
        ++count_;
    }
    uint32_t count() const { return count_; }
    // True if the samples so far span more than one step (a constant or a toggle of the last bit
    // counts as no signal).
    bool alive() const { return count_ > 0 && static_cast<int64_t>(max_) - min_ > 1; }
    void restart() { *this = {}; }

private:
    int32_t min_ = 0;
    int32_t max_ = 0;
    uint32_t count_ = 0;
};

}  // namespace sensors::mic
