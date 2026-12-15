// When the e-paper panel is refreshed, and how. Pure, tested on the PC.
//
// Five partial updates maximum before a full one. Keep the hourly full update
// for changing content. For a static picture wake once per day, allowing one
// refresh interval for scheduling and retries before the 24-hour limit.
#pragma once

#include <cstdint>
#include <optional>

#include "display/screen.h"

namespace display {

enum class Refresh : uint8_t { None, Partial, Full };

class RefreshPolicy {
public:
    static constexpr uint32_t kFullIntervalS = 3600;

    static constexpr uint32_t kStaticIntervalS = 24 * 3600 - kFullIntervalS;
    static constexpr unsigned kMaxPartials = 5;

    // `refresh_interval_s`: the least time between two refreshes of the same kind of screen.
    explicit RefreshPolicy(uint32_t refresh_interval_s) : refresh_interval_s_(refresh_interval_s) {}

    struct Decision {
        Refresh refresh = Refresh::None;
        // With None: in how many seconds to ask again because the wanted screen is waiting for
        // the refresh interval to pass; 0 if there is nothing to wait for.
        uint32_t retry_in_s = 0;
    };

    // What to do now to get `wanted` onto the panel.
    Decision decide(const Screen &wanted, uint32_t now_s) const
    {
        if (!shown_ || full_requested_) {
            return {Refresh::Full, 0};
        }
        const uint32_t since_full = now_s - last_full_s_;
        if (since_full >= kStaticIntervalS) {
            return {Refresh::Full, 0};
        }
        if (wanted == *shown_) {
            return {Refresh::None, kStaticIntervalS - since_full};
        }
        if (wanted.kind != shown_->kind) {
            return {Refresh::Full, 0};
        }
        const uint32_t since_refresh = now_s - last_refresh_s_;
        if (since_refresh < refresh_interval_s_) {
            return {Refresh::None, refresh_interval_s_ - since_refresh};
        }
        return {partials_ >= kMaxPartials || since_full >= kFullIntervalS ? Refresh::Full : Refresh::Partial, 0};
    }

    // The panel now shows `screen`, after a refresh of that kind.
    void done(const Screen &screen, Refresh refresh, uint32_t now_s)
    {
        shown_ = screen;
        last_refresh_s_ = now_s;
        if (refresh == Refresh::Full) {
            last_full_s_ = now_s;
            full_requested_ = false;
            partials_ = 0;
        } else if (refresh == Refresh::Partial) {
            ++partials_;
        }
    }

    // The next refresh is a full one, at once, whatever the refresh interval and even if the screen
    // is the one shown: for measuring the display's current (settings/rail_command.h).
    void request_full() { full_requested_ = true; }

    // A refresh failed: what the panel shows is not known, so the next one is a full refresh.
    void failed() { shown_.reset(); }

    const std::optional<Screen> &shown() const { return shown_; }

private:
    uint32_t refresh_interval_s_;
    std::optional<Screen> shown_;
    uint32_t last_refresh_s_ = 0;
    uint32_t last_full_s_ = 0;
    unsigned partials_ = 0;
    bool full_requested_ = false;
};

}  // namespace display
