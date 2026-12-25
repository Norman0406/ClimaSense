// The sensor task: sole owner of the sensor I2C bus, runs on a fixed 1 s tick
// (docs/firmware/architecture.md).
#pragma once

#include "esp_err.h"

#include "sensors/settings.h"
#include "sensors/snapshot.h"

namespace sensors {

// Starts the task with the sensors as set in `settings`. Call once, after board::init().
// Waits for the sensors' power-up time, opens the bus on the board-specific I2C controller, logs an
// address scan, then every second reads the SHT45, BMP58x and SGP41 (VOC and NOx index) and takes each
// value of the SCD41's periodic measurement (every 30 s, or every 5 s; or a single shot at the interval set). A sensor switched off is
// left idle and reported as "off". A sensor that keeps failing is recovered by switching the sensor
// rail off and on (sensors/recovery.h); the VOC algorithm's learned state is kept across
// software resets (sensors/voc_baseline.h).
esp_err_t start_task(const SensorSettings &settings);

// False while a sensor, or the bus, keeps failing (the rule that triggers a recovery). Thread-safe.
bool working();

// The readings since the last call, condensed (sensors/snapshot.h); starts the next window.
// Called by the app task once per publish interval. Thread-safe.
SensorSnapshot take_snapshot();

// Switches the sensor rail off or on for measuring its current (settings/rail_command.h). The task does
// it at its next tick, within a second. Off: it stops the microphone's clocks, closes the bus and
// switches the rail off, then reads only the chip's own temperature, reports every sensor as "off",
// counts no sensor fault and recovers nothing. On: it switches the rail on and, after the sensors'
// power-up time, sets them up again as after a recovery (the SGP41 conditions again, the SCD41
// starts a new shot; gaps over ten minutes reset the gas algorithms). Not stored: the rail is on after
// every start. Thread-safe.
void set_sensor_rail(bool on);
// True after the sensor task has applied the request and the GPIO agrees.
bool sensor_rail_applied(bool actual);
// Test of the gas sensor's supply cut-off (sensors/gas_watch.h, revision 2.0): while on, the gas
// sensor counts as silent. Not stored, but the cut-off it causes is. Thread-safe.
void test_gas_silent(bool on);
// Latched when the sensor task can no longer perform rail commands safely.
bool rail_fault();

}  // namespace sensors
