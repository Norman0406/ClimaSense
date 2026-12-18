// The e-paper display (revision 2.0): a task of its own that draws the wanted screen
// (display/screen.h) and refreshes the panel when the picture changes (display/refresh_policy.h).
// The panel's controller sleeps between refreshes, so the display draws current only while it
// changes (about 10 mW for 0.4 to 3 s).
//
// NOT RUN ON A BOARD: no revision 2.0 board exists yet.
#pragma once

#include "esp_err.h"

#include "display/screen.h"

namespace display {

struct Settings {
    // New values change the panel at most once in this many seconds (display/refresh_policy.h).
    uint16_t refresh_interval_s = 60;
};

// Only the supervised build starts the task, after local confirmation.
// A missing panel stops the attempt before activation. Never hot-plug it.
esp_err_t start(const Settings &settings);

// Release startup retries only after the admitted sensor and radio startup sequence.
void runtime_ready();

// The screen to show from now on. Returns at once; the task refreshes the panel as soon as the
// refresh rules allow, and only the latest screen counts. Does nothing before start() or on a
// board without a display. Thread-safe.
void show(const Screen &screen);

// A full refresh of the screen shown, as soon as the task gets to it, whatever the refresh interval:
// for measuring the display's current (settings/rail_command.h; firmware/README.md, "Measuring the
// rails"). Does nothing before start() or without a working display. Thread-safe.
void refresh_full();

// False before start and after an unsuccessful qualification attempt.
bool working();

// A missing panel times out before activation and does not block startup.
// PowerUnknown can also replace Ready after any subsequent refresh and
// remains latched for this boot.
enum class Startup { Pending, Ready, PowerUnknown };
Startup startup();

}  // namespace display
