// A token bucket: up to `burst` events at once, then one more per `refill_s` seconds. Pure, tested
// on the PC. Keeps a fault that logs in a loop from flooding the broker with log messages, while a
// burst (a start, a reconnect) still goes out in full.
#pragma once

#include <cstdint>

namespace telemetry {

class RateLimiter {
public:
    RateLimiter(uint32_t burst, uint32_t refill_s) : burst_(burst), refill_s_(refill_s) {}

    // True if one more event may go out now.
    bool allow(uint32_t now_s)
    {
        if (!started_) {
            started_ = true;
            tokens_ = burst_;
            last_s_ = now_s;
        }
        const uint32_t earned = (now_s - last_s_) / refill_s_;
        if (earned > 0) {
            tokens_ = earned >= burst_ - tokens_ ? burst_ : tokens_ + earned;
            last_s_ += earned * refill_s_;
        }
        if (tokens_ == burst_) {
            last_s_ = now_s;  // a full bucket saves up nothing more
        }
        if (tokens_ == 0) {
            return false;
        }
        --tokens_;
        return true;
    }

private:
    uint32_t burst_;
    uint32_t refill_s_;
    bool started_ = false;
    uint32_t tokens_ = 0;
    uint32_t last_s_ = 0;
};

}  // namespace telemetry
