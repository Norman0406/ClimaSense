// When the e-paper panel is refreshed, and how. Pure, tested on the PC.
//
//   nothing shown yet, or after a failed refresh      full
//   a full refresh asked for (request_full())         full, at once, also for the screen shown
//   the wanted screen is the one shown                nothing
//   another kind of screen (values, setup, ...)       full, at once
//   the same kind with other content                  partial, at the earliest one refresh interval
//                                                     after the last refresh; full instead if the
//                                                     last full refresh is kFullIntervalS or longer ago
//
// A partial refresh does not flash, but each one leaves a faint trace of the old picture; a full
// refresh clears them and flashes black and white for about 3 s. The panel's specification
// recommends a full refresh after five partial ones. That would flash every few minutes; an hour
// is the usual compromise and what docs/hardware/next-revision.md planned. How much ghosting an
// hour of partial refreshes leaves is NOT YET SEEN ON A PANEL: shorten kFullIntervalS if it shows.
//
// New values come with every state message (every 15 s by default), so the refresh interval is
// what limits the panel's wear. It is a setting (settings::DeviceSettings::display_refresh_s, 10 to
// 3600 s): at the default of 60 s at most 1440 refreshes a day, and none while the shown digits
// stay as they are (at night in a quiet room). The panel's life is given as 1 000 000 refreshes or
// 5 years.
#pragma once

#include <cstdint>
#include <optional>

#include "display/screen.h"

namespace display {

enum class Refresh : uint8_t { None, Partial, Full };

class RefreshPolicy {
public:
    static constexpr uint32_t kFullIntervalS = 3600;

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
        if (wanted == *shown_) {
            return {Refresh::None, 0};
        }
        if (wanted.kind != shown_->kind) {
            return {Refresh::Full, 0};
        }
        const uint32_t since_refresh = now_s - last_refresh_s_;
        if (since_refresh < refresh_interval_s_) {
            return {Refresh::None, refresh_interval_s_ - since_refresh};
        }
        return {now_s - last_full_s_ >= kFullIntervalS ? Refresh::Full : Refresh::Partial, 0};
    }

    // The panel now shows `screen`, after a refresh of that kind.
    void done(const Screen &screen, Refresh refresh, uint32_t now_s)
    {
        shown_ = screen;
        last_refresh_s_ = now_s;
        if (refresh == Refresh::Full) {
            last_full_s_ = now_s;
            full_requested_ = false;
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
    bool full_requested_ = false;
};

}  // namespace display
