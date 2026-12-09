// Board bring-up: which board this is, and the switchable supply rails.
#pragma once

#include <cstdint>

#include "esp_err.h"

#include "board/pins.h"
#include "board/revision.h"
#include "board/source_current.h"

namespace board {

// Call once at start-up, before any other pin is used (the LED, the button and the sensor bus
// take their pins from pins()). Reads the board ID (board/revision.h) and then, on a known board,
// drives SENS_EN high (sensor rail on: on revision 1.0 its pull-up already holds it on, on 2.0 it
// is off until here, held low by its pull-down since 2026-12-09), on revision 1.0 QWIIC_EN low
// (Qwiic rail off, its bus pins plain inputs without the pull-ups they have from reset), on revision
// 2.0 RADAR_EN low (the LD2412's 5 V off, the radar's serial lines plain inputs likewise) and, on revision 1.0,
// puts the internal pull-down on the BMP580 interrupt line, which floats until the BMP580 is set
// up; on revision 2.0 it holds the microphone's SCK and WS low and makes its
// SD a plain input, until the microphone driver (sensors/microphone.h) takes them. On a board it does not know it touches nothing but the board ID pin: the rails stay
// as their pull resistors hold them, and pins() has only the LED and the button.
esp_err_t init();

// What init() found. Revision::Unknown before init().
Revision revision();
// The pin map of that revision (kPinsUnknown before init() and on an unknown board).
const PinMap &pins();

// Sensor rail +3V3_SENS (SHT45, SCD41, SGP41, BMP58x and their bus pull-ups; on revision 2.0 also
// the light sensor and the microphone). Before switching it off, the microphone's clocks must be
// stopped and held low too: the sensor task calls sensors::mic::before_rail_off() first.
// Before switching it off, delete the sensor I2C bus driver: switching off also turns SDA/SCL
// into plain inputs, so the pins cannot feed the unpowered sensors. After switching it on,
// the sensors need their start-up time (SCD41: 1 s) before the first command.
// ESP_ERR_NOT_SUPPORTED on a board whose ID is not known.
esp_err_t set_sensor_rail(bool on);
bool sensor_rail_on();
// When the sensor rail was last switched on, in esp_timer microseconds since boot: the sensors'
// start-up time counts from there. Revision 2.0's rail is off until init() switches it on (R21);
// on 1.0 it is on from power-up (R5), and init()'s time is a safe, slightly late value for it.
int64_t sensor_rail_on_since_us();

// Qwiic rail +3V3_QWIIC (revision 1.0: connector and its bus pull-ups), off by default. Same rule as
// above for the Qwiic bus driver. Nothing uses the Qwiic bus yet: only the measuring command
// (settings/rail_command.h) switches the rail, from the app task. ESP_ERR_NOT_SUPPORTED on a board
// without it.
esp_err_t set_qwiic_rail(bool on);
bool qwiic_rail_on();

// The LD2412's switched 5 V (revision 2.0, RADAR_EN), off by default. Switching it off makes the
// radar's serial lines plain inputs first, so that they cannot feed the unpowered module. Nothing
// talks to the radar yet: only the measuring command switches it, from the app task.
// ESP_ERR_NOT_SUPPORTED on a board without it.
esp_err_t set_radar_supply(bool on);
bool radar_supply_on();

// What the USB-C source offers (board/source_current.h), on a board with CC_SENSE (revision 2.0);
// Unknown elsewhere. init() reads it before it switches any rail on and then watches it every 10 ms
// in a task of its own; when it drops below 1.5 A that task switches the radar's 5 V off at once
// (within the 60 ms USB Type-C gives a sink), and set_radar_supply(true) is refused with
// ESP_ERR_INVALID_STATE while it is below. Thread-safe.
SourceCurrent source_current();

// The device setting radar_any_source (settings/device.h): with it, the radar's 5 V is also allowed on
// USB's default and on a supply without CC lines (board::radar_allowed). Set once from the stored
// settings at start (a change restarts the board); off until then. Thread-safe.
void set_radar_any_source(bool on);
// Whether the radar's 5 V may be on now: what the source offers, with the setting above.
bool radar_power_allowed();

}  // namespace board
