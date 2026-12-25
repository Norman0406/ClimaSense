// The e-paper display (revision 2.0): a task of its own that draws the wanted screen
// (display/screen.h) and refreshes the panel when the picture changes (display/refresh_policy.h).
// The panel's controller sleeps between refreshes, so the display draws current only while it
// changes (about 10 mW for 0.4 to 3 s).
//
// NOT RUN ON A BOARD: no revision 2.0 board exists yet.
#pragma once

#include <string_view>

#include "esp_err.h"

#include "display/screen.h"

namespace display {

struct Settings {
    // New values change the panel at most once in this many seconds (display/refresh_policy.h).
    uint16_t refresh_interval_s = 180;
    // A panel has worked on this unit before (settings::load_panel_remembered): one that does not
    // answer is then a fault, not a panel that is not plugged in.
    bool panel_expected = false;
};

// Sets up the panel's lines and starts the task. Call once, after board::init().
// ESP_ERR_NOT_SUPPORTED on a board without a display (revision 1.0, or one not known); nothing is
// touched then. The panel itself is first addressed when the first screen is shown: a board whose
// panel is not plugged in logs that after three attempts and leaves the display alone until the
// next start (the panel must not be plugged in with power on).
esp_err_t start(const Settings &settings);

// Release startup retries only after the admitted sensor and radio startup sequence.
void runtime_ready();

// The screen to show from now on. Returns at once; the task refreshes the panel as soon as the
// refresh rules allow, and only the latest screen counts. Does nothing before start() or on a
// board without a display. Thread-safe.
void show(const Screen &screen);

// A full refresh of the screen shown, whatever the refresh interval, but no sooner than 180 s after the
// last full one (RefreshPolicy::kForcedIntervalS); asked for earlier, it follows then:
// for measuring the display's current (settings/rail_command.h; firmware/README.md, "Measuring the
// rails"). Does nothing before start() or without a working display. Thread-safe.
void refresh_full();

// The app decides when a refresh may start (quiet_for_refresh() in display/refresh_policy.h). Until the
// first call every refresh may. One that has waited for 20 s starts anyway. Thread-safe.
void allow_refresh(bool now);
bool refresh_waiting();  // a refresh is due and waits for allow_refresh(true)
bool refreshing();       // it is running

// True on a board with a display whose panel has not been given up (a refresh that did not end, or three setup attempts failed in a
// row): false before start(), on a board without display lines, and from then on with no panel
// plugged in, which is known about two minutes after the start, and on a charger that cannot carry the
// display (board/load_plan.h). Settings that only make sense
// with a display are offered while this is true. Thread-safe.
bool working();

// The first refresh attempt: Pending until it has ended, however it ended. A missing panel
// times out before activation and counts as Ready. PowerUnknown is a refresh that was started
// and whose end the controller did not confirm (BUSY), or after which its supply did not come up
// (Ssd1680's supply check): the display is given up, the rest of the
// board carries on, and the status LED shows a display fault. It can also replace Ready after
// any later refresh and stays for this boot, also when a panel that has answered since the start stops
// answering (PanelHealth in display/recovery.h), when a panel that is expected never answers
// (Settings::panel_expected), or when start() fails on a board with a display.
enum class Startup { Pending, Ready, PowerUnknown };
Startup startup();

// True once a refresh has succeeded since the start, with the controller's chip ID read back: a panel
// is fitted for certain, which the app then remembers. Thread-safe.
bool panel_worked();

// With PowerUnknown: what failed, for the diagnostic message; empty otherwise. Thread-safe.
std::string_view fault();

}  // namespace display
