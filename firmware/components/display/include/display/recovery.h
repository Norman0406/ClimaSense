#pragma once

#include <cstdint>

namespace display {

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

}  // namespace display
