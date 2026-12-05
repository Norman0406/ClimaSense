// When to start an SCD41 single shot and when to look for its result, tick by tick (1 s ticks
// of the sensor task); and, for the periodic modes, when a value is overdue. Pure logic, tested on
// the PC.
//
// A shot is started every interval (15 s by default, set in the settings; measured from start
// to start). Its result
// is looked for from kFirstPollTicks after the start (the 5 s the measurement takes) on every
// tick, until it is read or kGiveUpTicks have passed. Nothing blocks: the other sensors keep
// their 1 s rhythm meanwhile.
#pragma once

#include <cstdint>

namespace sensors {

class SingleShotSchedule {
public:
    static constexpr uint32_t kIntervalTicks = 300;  // 5 minutes when none is given (the tests)
    static constexpr uint32_t kFirstPollTicks = 6;   // 5 s measurement, plus one tick of margin
    static constexpr uint32_t kGiveUpTicks = 10;     // no result by then: counts as failed
    static constexpr uint32_t kRetryTicks = 10;      // after a start that failed

    enum class Step : uint8_t {
        Wait,    // nothing to do this tick
        Start,   // start a shot; then call started() or start_failed()
        Poll,    // check for the result; call done() once it is read or failed
        GiveUp,  // no result in time: count a failure and call done()
    };

    explicit constexpr SingleShotSchedule(uint32_t interval_ticks = kIntervalTicks) : interval_ticks_(interval_ticks) {}

    // What to do in this tick. The first call (any tick) gives Start.
    Step next(uint32_t tick) const
    {
        if (measuring_) {
            const uint32_t since = tick - started_tick_;
            if (since >= kGiveUpTicks) {
                return Step::GiveUp;
            }
            return since >= kFirstPollTicks ? Step::Poll : Step::Wait;
        }
        if (!scheduled_ || static_cast<int32_t>(tick - next_start_) >= 0) {
            return Step::Start;
        }
        return Step::Wait;
    }

    void started(uint32_t tick)
    {
        measuring_ = true;
        started_tick_ = tick;
        scheduled_ = true;
        next_start_ = tick + interval_ticks_;
    }

    void start_failed(uint32_t tick)
    {
        scheduled_ = true;
        next_start_ = tick + kRetryTicks;
    }

    void done() { measuring_ = false; }

    bool measuring() const { return measuring_; }

private:
    uint32_t interval_ticks_;
    bool scheduled_ = false;
    bool measuring_ = false;
    uint32_t started_tick_ = 0;
    uint32_t next_start_ = 0;
};

// The SCD41 in periodic or low-power periodic mode (sensors/settings.h): it measures by itself, the
// task looks for a new value every tick. A failure is counted when no value came for `give_up_ticks`
// (three of the sensor's intervals), and the wait starts again.
class PeriodicWatch {
public:
    static constexpr uint32_t kPeriodicGiveUpTicks = 15;   // a value every 5 s
    static constexpr uint32_t kLowPowerGiveUpTicks = 90;   // a value every 30 s
    static constexpr uint32_t kRetryTicks = 10;            // after a start command that failed

    explicit constexpr PeriodicWatch(uint32_t give_up_ticks = kPeriodicGiveUpTicks) : give_up_ticks_(give_up_ticks) {}

    // Whether to send the start command in this tick: before the first start, and kRetryTicks after
    // one that failed.
    bool start_due(uint32_t tick) const
    {
        return !running_ && (!retry_scheduled_ || static_cast<int32_t>(tick - retry_at_) >= 0);
    }
    void started(uint32_t tick)
    {
        running_ = true;
        last_value_tick_ = tick;
    }
    void start_failed(uint32_t tick)
    {
        retry_scheduled_ = true;
        retry_at_ = tick + kRetryTicks;
    }
    bool running() const { return running_; }

    void got_value(uint32_t tick) { last_value_tick_ = tick; }

    // True once per `give_up_ticks` without a value: count a failure.
    bool overdue(uint32_t tick)
    {
        if (running_ && tick - last_value_tick_ >= give_up_ticks_) {
            last_value_tick_ = tick;
            return true;
        }
        return false;
    }

private:
    uint32_t give_up_ticks_;
    bool running_ = false;
    bool retry_scheduled_ = false;
    uint32_t retry_at_ = 0;
    uint32_t last_value_tick_ = 0;
};

}  // namespace sensors
