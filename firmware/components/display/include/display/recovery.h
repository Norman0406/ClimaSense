#pragma once

#include <cstdint>
#include <string_view>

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

// Counts the refreshes that failed before the panel was driven: its controller did not answer. After three
// in a row the display is left alone. If the panel has never answered since the start, it is most likely
// not plugged in, which is no fault, unless a panel has worked on this unit before (`expected`, stored in
// settings::save_panel_remembered). If it has, something broke: a loose ribbon, or a fault behind the
// fuse (F1) that silences the controller as well and goes on heating.
class PanelHealth {
public:
    static constexpr int kMaxFailures = 3;

    explicit PanelHealth(bool expected = false) : expected_(expected) {}

    // The controller answered a reset (Ssd1680::answered), whether or not the refresh succeeded.
    void answered() { has_answered_ = true; }
    // A refresh succeeded.
    void worked()
    {
        failures_ = 0;
        has_answered_ = true;
    }
    // True if the display is to be given up.
    bool failed() { return ++failures_ >= kMaxFailures; }
    int failures() const { return failures_; }
    // After giving up: what to report; empty if there is no fault.
    std::string_view fault() const
    {
        if (has_answered_) {
            return "panel stopped answering";
        }
        return expected_ ? std::string_view("panel does not answer, but one worked here before") : std::string_view();
    }

private:
    int failures_ = 0;
    bool has_answered_ = false;
    bool expected_;
};

}  // namespace display
