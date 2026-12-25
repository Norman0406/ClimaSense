// When a silent gas sensor costs the sensor supply for good (revision 2.0). Pure, tested on the PC.
//
// Called once a second with whether the gas sensor (SGP41) acknowledged its address or gave a
// reading in that second. The probe comes after the second's measurement, never inside the 50 ms or
// so in which a command keeps the sensor busy, so its normal pauses do not count. Ten silent
// seconds in a row ask for one power cycle, which brings back a sensor that only hung. If it is
// still silent for five seconds after that, or falls silent again before it has answered for ten
// minutes, the supply is to stay off until somebody has looked (board/sensor_latch.h).
//
// That also covers a short on the whole sensor supply, where no sensor answers: the gas sensor is
// then silent like the others. The regulator (U3) must not be left to its thermal shutdown (155 C),
// which lies above the 150 C its junction is rated for (finding F306).
#pragma once

#include <cstdint>

namespace sensors {

class GasWatch {
public:
    static constexpr uint32_t kSilentReadings = 10;
    static constexpr uint32_t kSilentAfterCycle = 5;
    static constexpr uint32_t kSettledS = 600;

    enum class Action { None, Cycle, Latch };

    Action feed(bool answered, uint32_t now_s)
    {
        if (answered) {
            if (!answering_) {
                answering_ = true;
                answering_since_s_ = now_s;
            }
            silent_ = 0;
            fresh_ = false;
            if (cycled_ && now_s - answering_since_s_ >= kSettledS) {
                cycled_ = false;
            }
            return Action::None;
        }
        answering_ = false;
        if (silent_ < limit()) {
            ++silent_;
        }
        if (silent_ < limit()) {
            return Action::None;
        }
        return cycled_ ? Action::Latch : Action::Cycle;
    }

    // Call after every power cycle of the sensors, whoever asked for it: one that met a silent gas
    // sensor was its one chance.
    void cycled()
    {
        if (silent_ > 0) {
            cycled_ = true;
            fresh_ = true;
            silent_ = 0;
        }
    }

    // Silent at the last look, or not heard since the last power cycle.
    bool silent() const { return silent_ > 0 || fresh_; }
    // Silent for long enough to act on.
    bool overdue() const { return silent_ >= limit(); }

private:
    uint32_t limit() const { return fresh_ ? kSilentAfterCycle : kSilentReadings; }

    uint32_t silent_ = 0;
    bool answering_ = false;
    uint32_t answering_since_s_ = 0;
    bool cycled_ = false;  // its power cycle is spent
    bool fresh_ = false;   // not heard since that cycle
};

}  // namespace sensors
