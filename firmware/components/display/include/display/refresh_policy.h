// When the e-paper panel is refreshed, and how. Pure, tested on the PC.
//
// Five partial updates maximum before a full one. Keep the hourly full update
// for changing content. For a static picture wake once per day, allowing one
// refresh interval for scheduling and retries before the 24-hour limit.
#pragma once

#include <algorithm>
#include <cstdint>
#include <optional>

#include "display/screen.h"

namespace display {

enum class Refresh : uint8_t { None, Partial, Full };

// Whether a refresh may start now: after a message has gone out, and early enough to end before the next
// one (a full refresh takes some 3.5 s with the supply check). With short intervals in their first half.
constexpr bool quiet_for_refresh(uint32_t since_message_ms, uint32_t interval_ms)
{
    constexpr uint32_t kAfterMs = 500;
    constexpr uint32_t kRefreshMs = 4500;
    return since_message_ms >= kAfterMs &&
           since_message_ms + std::min(kRefreshMs, interval_ms / 2) <= interval_ms;
}

class RefreshPolicy {
public:
    static constexpr uint32_t kFullIntervalS = 3600;

    static constexpr uint32_t kStaticIntervalS = 24 * 3600 - kFullIntervalS;
    static constexpr unsigned kMaxPartials = 5;
    // The panel's maker asks for at least 180 s between refreshes. A full refresh asked for by command
    // waits for that after the last full one, however often it is asked for.
    static constexpr uint32_t kForcedIntervalS = 180;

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
        const Decision ordinary = decide_ordinary(wanted, now_s);
        if (!full_requested_ || ordinary.refresh != Refresh::None) {
            return ordinary;  // a request still standing after a partial refresh gets its turn later
        }
        const uint32_t since_full = now_s - last_full_s_;
        if (since_full >= kForcedIntervalS) {
            return {Refresh::Full, 0};
        }
        const uint32_t left = kForcedIntervalS - since_full;
        return {Refresh::None, ordinary.retry_in_s > 0 ? std::min(ordinary.retry_in_s, left) : left};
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

    // A full refresh as soon as kForcedIntervalS allows, whatever the refresh interval and even if the
    // screen is the one shown: for measuring the display's current (settings/rail_command.h).
    void request_full() { full_requested_ = true; }

    // A refresh failed: what the panel shows is not known, so the next one is a full refresh.
    void failed() { shown_.reset(); }

    const std::optional<Screen> &shown() const { return shown_; }

private:
    // Without a full refresh asked for by command.
    Decision decide_ordinary(const Screen &wanted, uint32_t now_s) const
    {
        if (!shown_) {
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

    uint32_t refresh_interval_s_;
    std::optional<Screen> shown_;
    uint32_t last_refresh_s_ = 0;
    uint32_t last_full_s_ = 0;
    unsigned partials_ = 0;
    bool full_requested_ = false;
};

}  // namespace display
