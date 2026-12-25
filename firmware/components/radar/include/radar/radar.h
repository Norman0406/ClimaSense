// The reader for the radar module on connector J6 (revision 2.0): finds out which of the two modules
// is fitted, reads its reports and switches the LD2412's Bluetooth off. Written on 2026-12-25 from
// Hi-Link's protocol documents, not run: neither a board nor a module was at hand.
#pragma once

#include <optional>

#include "board/radar_wire.h"
#include "esp_err.h"
#include "radar/tracker.h"

namespace radar {

// Starts the radar task. Call once, only with a supply that allows a radar, after the sensor supply
// has been switched on. Where the load plan leaves the 5 V out, only the LD2410S can be found. The task switches the LD2412's 5 V on for five seconds if no LD2410S reports,
// and leaves it on if an LD2412 does.
esp_err_t start();

// nullopt if the task was not started.
std::optional<Reading> reading();

// The wire test of J6 (board/radar_wire.h), with no module fitted and "Radar installed" off.
// Takes about 50 ms. NotRun if the lines are not free. App task only.
board::RadarWire wire_test();

}  // namespace radar
