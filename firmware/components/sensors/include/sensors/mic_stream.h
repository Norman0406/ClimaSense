// The microphone task's rules (ICS-43434, revision 2.0), without ESP-IDF: what becomes of each buffer
// of samples, when a second counts as working, and how the microphone's health follows. The task in
// src/microphone.cpp only reads the I2S channel, waits and hands over; everything it decides is here,
// tested on the PC (test/host/test_sound.cpp). Written, not run on a board.
#pragma once

#include <array>
#include <cstddef>
#include <cstdint>
#include <span>

#include "sensors/a_weighting.h"
#include "sensors/ics43434.h"
#include "sensors/recovery.h"
#include "sensors/sound_level.h"

namespace sensors::mic {

// One run of the clocks, from a start to a stop: the samples after the start-up time go through the
// A-weighting into 125 ms blocks (sensors/sound_level.h), and every second of samples is checked for
// signal (SignalCheck). A second's blocks are kept back until the second is over and handed out only
// if it had signal, so that the second in which a microphone falls silent adds no blocks of zeros to
// the level. The first second after every start is the signal check only: its blocks are not handed
// out, so the filter's start from rest never shows in a level. A second is one sample rate's worth
// of samples, counted at the end of each buffer (1 s plus at most one buffer).
class MicStream {
public:
    // More than a second can hold: 8 blocks, or 9 when the second is longer by one buffer.
    static constexpr std::size_t kMaxBlocksPerSecond = 16;

    explicit MicStream(uint32_t sample_rate_hz)
        : rate_hz_(sample_rate_hz), filter_(design_a_weighting(sample_rate_hz)), meter_(sample_rate_hz)
    {
        restart();
    }

    // The clocks (re)started: the start-up samples are thrown away again, and the filter, the block,
    // the signal check and the second start from scratch.
    void restart()
    {
        filter_.reset();
        meter_.restart();
        check_.restart();
        discard_ = startup_discard_samples(rate_hz_);
        first_second_ = true;
        silent_ms_ = 0;
        clear_second();
    }

    // A buffer of 32-bit I2S slots. True when it ended a second: second_alive() and blocks() then tell
    // about that second, until the next call.
    bool add(std::span<const int32_t> slots)
    {
        if (ended_) {
            clear_second();
        }
        silent_ms_ = 0;
        for (const int32_t slot : slots) {
            const int32_t sample = sample_from_slot(slot);
            if (discard_ > 0) {
                --discard_;
                continue;
            }
            check_.add(sample);
            if (meter_.add(filter_.process(sample)) && count_ < pending_.size()) {
                pending_[count_++] = meter_.block_mean_square();
            }
        }
        if (check_.count() < rate_hz_) {
            return false;
        }
        end_second(check_.alive());
        return true;
    }

    // No buffer came for this long (a read that timed out: the clock does not run). True when a whole
    // second has passed like that; it counts as a second without signal, and the blocks begun in it
    // are dropped.
    bool idle(uint32_t ms)
    {
        if (ended_) {
            clear_second();
        }
        silent_ms_ += ms;
        if (silent_ms_ < 1000) {
            return false;
        }
        silent_ms_ = 0;
        end_second(false);
        return true;
    }

    // The second just ended had signal.
    bool second_alive() const { return alive_; }
    // The blocks of the second just ended, for the level window: its mean squares if it had signal and
    // was not the first after a start, else none.
    std::span<const double> blocks() const
    {
        return {pending_.data(), ended_ && alive_ && counted_ ? count_ : 0};
    }

private:
    void end_second(bool alive)
    {
        ended_ = true;
        alive_ = alive;
        counted_ = !first_second_;
        first_second_ = false;
        check_.restart();
    }
    void clear_second()
    {
        count_ = 0;
        ended_ = false;
        alive_ = false;
        counted_ = false;
    }

    uint32_t rate_hz_;
    AWeighting filter_;
    BlockMeter meter_;
    SignalCheck check_;
    uint32_t discard_ = 0;
    uint32_t silent_ms_ = 0;
    bool first_second_ = true;
    std::array<double, kMaxBlocksPerSecond> pending_{};
    std::size_t count_ = 0;
    bool ended_ = false;
    bool alive_ = false;
    bool counted_ = false;
};

// The microphone's health (sensors/recovery.h's SensorHealth, by the same rules as the sensors on the
// bus) and what the task logs about it. A second without signal is a failed reading; after 10 of them
// in a row a microphone that worked is stuck, and the sensor task cycles the rail. One that never gave
// a signal gets that one rail cycle and is then missing: its run ends after its first second, its
// clocks stay stopped, and it is tried again every 5 minutes and after every rail cycle, quietly.
class MicHealth {
public:
    static constexpr uint32_t kStuckSeconds = 10;
    static constexpr uint32_t kRetryMissingMs = 300'000;

    enum class Note : uint8_t {
        None,
        Signal,    // signal (again): log at INFO
        NoSignal,  // the first second without signal: log a warning
        Missing,   // given up as missing after a rail cycle: log an error, once
    };

    // A run starts (the clocks were started). A retry of a missing microphone logs nothing.
    void run_started()
    {
        quiet_ = health_.missing();
        seconds_ = 0;
    }
    // The clocks could not be started: a failed reading.
    void start_failed() { health_.failed(); }

    // One second of the run is over.
    Note second(bool alive)
    {
        ++seconds_;
        if (alive) {
            const bool news = health_.failures() > 0 || !health_.ever_worked();
            health_.ok();
            missing_noted_ = false;
            return news ? Note::Signal : Note::None;
        }
        const bool first = health_.failures() == 0 && !quiet_;
        health_.failed();
        return first ? Note::NoSignal : Note::None;
    }

    // Whether the run should end now: the microphone is missing and has had its second of trying.
    bool give_up() const { return health_.missing() && seconds_ > 0; }

    // The sensor rail was switched off and on again.
    Note rail_cycled()
    {
        health_.rail_cycled();
        if (health_.missing() && !missing_noted_) {
            missing_noted_ = true;
            return Note::Missing;
        }
        return Note::None;
    }

    const SensorHealth &health() const { return health_; }

private:
    SensorHealth health_{kStuckSeconds};
    uint32_t seconds_ = 0;
    bool quiet_ = false;
    bool missing_noted_ = false;
};

// The health as one byte, for an atomic shared with the sensor task: the state in bits 0 to 3, then
// stuck, missing and failing (a failed second since the last good one).
struct HealthBits {
    SensorState state = SensorState::Unknown;
    bool stuck = false;
    bool missing = false;
    bool failing = false;
    friend constexpr bool operator==(const HealthBits &, const HealthBits &) = default;
};

constexpr uint8_t pack_health(const SensorHealth &h)
{
    return static_cast<uint8_t>(static_cast<uint8_t>(h.state()) | (h.stuck() ? 0x10 : 0) | (h.missing() ? 0x20 : 0) |
                                (h.failures() > 0 ? 0x40 : 0));
}

constexpr HealthBits unpack_health(uint8_t bits)
{
    return {static_cast<SensorState>(bits & 0x0F), (bits & 0x10) != 0, (bits & 0x20) != 0, (bits & 0x40) != 0};
}

}  // namespace sensors::mic
