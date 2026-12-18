#pragma once

#include <cstdint>

namespace display {

// The cutoff releases an active booster and latches out a delayed enable.
// Do this before logging or returning, even if the display task never resumes.
template <typename Pending, typename Clock, typename Wait, typename Cutoff>
bool wait_for_startup(int64_t deadline_us, Pending pending, Clock now, Wait wait, Cutoff cutoff)
{
    while (pending()) {
        if (now() >= deadline_us) {
            cutoff();
            return false;
        }
        wait();
    }
    return true;
}

// Task notifications only change the requested picture. They cannot shorten
// the retry deadline. A failed first attempt waits for application startup too.
class RetryGate {
public:
    static constexpr int64_t kDelayUs = 60'000'000;

    void failed(int64_t now_us) { retry_at_ = now_us + kDelayUs; }

    // Negative means wait for the application's startup notification.
    int64_t wait_us(int64_t now_us, int64_t runtime_us) const
    {
        if (retry_at_ == 0) {
            return 0;
        }
        if (runtime_us < 0) {
            return -1;
        }
        const auto after_start = runtime_us + kDelayUs;
        const auto deadline = retry_at_ > after_start ? retry_at_ : after_start;
        return now_us < deadline ? deadline - now_us : 0;
    }

private:
    int64_t retry_at_ = 0;
};

enum class ShutdownAction { Wait, Complete, Isolate };

// Allow the 1 s sensor task one tick to notice the request and one to
// release the bus and microphone. A failed owner cannot make progress.
constexpr ShutdownAction shutdown_action(int64_t elapsed_us, bool owner_failed, bool acknowledged_off,
                                         bool sensors_on, bool radar_on)
{
    if (owner_failed) {
        return ShutdownAction::Isolate;
    }
    if (acknowledged_off && !sensors_on && !radar_on) {
        return ShutdownAction::Complete;
    }
    return elapsed_us >= 2'000'000 ? ShutdownAction::Isolate : ShutdownAction::Wait;
}

}  // namespace display
