// When the light sensor (VEML6031X00, revision 2.0) is triggered and read, on the sensor task's 1 s
// tick. Pure, tested on the PC (test/host/test_veml6031.cpp). Written, not run on a board.
//
// One measurement in active force mode: triggered in one tick, read in the next (1 s later, longer
// than the 480 ms Vishay allows for the longest integration time, 400 ms). A new measurement is
// triggered every `interval_s` ticks, the first one tick after the sensor was switched on (Vishay's
// example waits 1 s after switching on). When a reading changed the range, the next measurement is
// triggered in the same tick, so that the range settles in a few seconds instead of a few intervals.
// A trigger that fails is not read; the next one comes an interval later, like after a good one.
#pragma once

#include <cstdint>

namespace sensors {

class LightSchedule {
public:
    explicit constexpr LightSchedule(uint32_t interval_s = 5) : interval_s_(interval_s < 1 ? 1 : interval_s) {}

    // The sensor was switched on (at start, after a rail cycle, or on a retry): nothing to read, the
    // first trigger in the next tick.
    void started()
    {
        pending_ = false;
        countdown_ = 1;
    }

    // First in a tick: true if a measurement was triggered in the last tick and is to be read now.
    bool read_due()
    {
        const bool due = pending_;
        pending_ = false;
        return due;
    }

    // The reading just made changed the range: trigger again in this tick.
    void range_changed() { countdown_ = 0; }

    // After the read: true if a measurement is to be triggered in this tick.
    bool trigger_due()
    {
        if (countdown_ > 0) {
            --countdown_;
        }
        return countdown_ == 0;
    }

    // The trigger was sent (ok: read it in the next tick) or failed. The next one an interval later.
    void triggered(bool ok)
    {
        pending_ = ok;
        countdown_ = interval_s_;
    }

private:
    uint32_t interval_s_;
    uint32_t countdown_ = 1;  // ticks until the next trigger
    bool pending_ = false;    // triggered, to be read in the next tick
};

}  // namespace sensors
