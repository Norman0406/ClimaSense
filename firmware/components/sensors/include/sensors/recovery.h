// When the sensor task switches the sensor rail off and on to recover a hung sensor or bus
// (docs/firmware/architecture.md). Pure, tested on the PC.
//
// A sensor counts as stuck after kStuckReadings failed readings in a row (kStuckShots for the
// SCD41, which brings a value far less often: every 30 s in low-power mode, the default, where a failure
// is counted per 90 s without one), and the bus when it could not be opened. The first
// recovery comes at once; each further one waits for a pause that doubles, from 2 minutes up to
// 4 hours, so that a sensor that is broken for good does not cost the others a restart every few
// seconds. Once every sensor has worked for an hour, the pause starts at 2 minutes again.
#pragma once

#include <algorithm>
#include <atomic>
#include <cstdint>

namespace sensors {

// The app serializes commands. Only the sensor task can acknowledge one,
// after it has finished switching and initializing the rail.
class RailRequest {
public:
    void request(bool on) { state_ = on ? Enable : Disable; }
    bool wanted() const { return (state_.load() & 1u) != 0; }
    void complete(bool on)
    {
        unsigned expected = on ? Enable : Disable;
        state_.compare_exchange_strong(expected, on ? On : Off);
    }
    bool applied(bool actual) const { return state_.load() == (actual ? On : Off); }

private:
    enum : unsigned { Off = 0, On = 1, Disable = 2, Enable = 3 };
    std::atomic<unsigned> state_{On};
};

// A sensor as the state message reports it (`<sensor>_state`, the names in state_name()).
enum class SensorState : uint8_t {
    Unknown,   // no reading and no failure yet: just started, or no sensor task (unknown board)
    Ok,        // gives readings
    Retrying,  // failing, but not given up: stuck and waiting for a rail cycle, never read so
               // far, or the sensor bus does not open
    Failed,    // given up as missing after its one recovery; still tried now and then
    Off,       // switched off in the settings (sensors/settings.h): not read, not recovered
};

constexpr const char *state_name(SensorState s)
{
    switch (s) {
    case SensorState::Ok:
        return "ok";
    case SensorState::Retrying:
        return "retrying";
    case SensorState::Failed:
        return "failed";
    case SensorState::Off:
        return "off";
    case SensorState::Unknown:
        break;
    }
    return "unknown";
}

// One sensor's failed readings as recovery sees them. A sensor that has never given a reading
// since start may simply not be there (not fitted, or not soldered: the BMP580 of board 2,
// 2026-11-30). Switching the rail off and on cannot bring such a part, and every cycle restarts
// the other sensors, so it gets one recovery, in case it only hung at power-up, and is then
// missing: no longer stuck, but still not working. A sensor that has worked and then fails is
// stuck after `stuck_after` failures in a row, as often as that happens.
class SensorHealth {
public:
    explicit constexpr SensorHealth(uint32_t stuck_after) : stuck_after_(stuck_after) {}

    void ok()
    {
        failures_ = 0;
        ever_worked_ = true;
    }
    void failed()
    {
        ++failures_;
        ++failures_total_;
    }
    // Call after every rail cycle. It counts as this sensor's one recovery only if it was failing:
    // a cycle at start (the bus would not open, say) comes before any sensor could give a reading.
    void rail_cycled()
    {
        if (!ever_worked_ && failures_ > 0) {
            recovery_tried_ = true;
        }
    }

    // Failed readings in a row.
    uint32_t failures() const { return failures_; }
    // All failed readings since start: only ever grows, for the state message's counter.
    uint32_t failures_total() const { return failures_total_; }
    bool ever_worked() const { return ever_worked_; }
    bool stuck() const { return failures_ >= stuck_after_ && (ever_worked_ || !recovery_tried_); }
    bool missing() const { return !ever_worked_ && recovery_tried_; }
    // Its state for the state message. One that has given a reading is Ok until it is stuck: a
    // single failed reading does not matter. One that never has is Retrying from its first failure,
    // not only once stuck: a BMP58x that never answers is retried every 10 s, so it is stuck only
    // after about 100 s (board 2, 2026-12-02).
    SensorState state() const
    {
        if (missing()) {
            return SensorState::Failed;
        }
        if (ever_worked_) {
            return stuck() ? SensorState::Retrying : SensorState::Ok;
        }
        return failures_ == 0 ? SensorState::Unknown : SensorState::Retrying;
    }

private:
    uint32_t stuck_after_;
    uint32_t failures_ = 0;
    uint32_t failures_total_ = 0;
    bool ever_worked_ = false;
    bool recovery_tried_ = false;
};

// An address retry never spends a rail recovery. Use elapsed seconds so a
// backlog of sensor ticks cannot issue a burst of probes.
class ProbeRetry {
public:
    void reset(uint32_t now_s) { last_s_ = now_s; }
    bool due(uint32_t now_s, uint32_t interval_s)
    {
        if (now_s - last_s_ < interval_s) {
            return false;
        }
        reset(now_s);
        return true;
    }

private:
    uint32_t last_s_ = 0;
};

class RailRecovery {
public:
    static constexpr uint32_t kStuckReadings = 10;  // SHT45, BMP58x, SGP41: 10 s at 1 Hz
    static constexpr uint32_t kStuckShots = 2;      // SCD41: two shots, up to 10 minutes
    // VEML6031X00: three readings, 15 s at its default interval of 5 s; less than the SHT45's 10 because
    // it is read less often, more than one because a single reading can miss its data-ready flag.
    static constexpr uint32_t kStuckLightReadings = 3;
    static constexpr uint32_t kFirstPauseS = 2 * 60;
    static constexpr uint32_t kMaxPauseS = 4 * 3600;
    static constexpr uint32_t kSettledS = 3600;

    // Call once a tick. `stuck`: a sensor or the bus counts as stuck. `all_working`: no sensor
    // is failing at the moment. True: recover now.
    bool due(uint32_t now_s, bool stuck, bool all_working)
    {
        if (!all_working) {
            working_ = false;
        } else if (!working_) {
            working_ = true;
            working_since_s_ = now_s;
        } else if (now_s - working_since_s_ >= kSettledS) {
            pause_s_ = kFirstPauseS;
        }

        if (!stuck || (count_ > 0 && static_cast<int32_t>(now_s - next_allowed_s_) < 0)) {
            return false;
        }
        cycled(now_s);
        return true;
    }

    // Counts a power cycle made for another reason than due(), so that a sensor that still counts as
    // stuck right after it does not ask for the next one at once.
    void cycled(uint32_t now_s)
    {
        ++count_;
        next_allowed_s_ = now_s + pause_s_;
        pause_s_ = std::min(pause_s_ * 2, kMaxPauseS);
    }

    // Recoveries since start.
    uint32_t count() const { return count_; }
    // The earliest time (in the caller's seconds) of the next recovery, valid once count() > 0.
    uint32_t next_allowed_s() const { return next_allowed_s_; }

private:
    uint32_t count_ = 0;
    uint32_t next_allowed_s_ = 0;
    uint32_t pause_s_ = kFirstPauseS;
    bool working_ = false;
    uint32_t working_since_s_ = 0;
};

}  // namespace sensors
