// Board bring-up: which board this is, and the switchable supply rails.
#pragma once

#include <cstdint>
#include <optional>
#include <string>

#include "esp_err.h"

#include "board/pins.h"
#include "board/revision.h"
#include "board/cc_diagnostics.h"
#include "board/input_current.h"
#include "board/load_plan.h"
#include "board/radar_wire.h"
#include "board/sensor_latch.h"

namespace board {

// Call once after NVS initialization, before any other pin is used (the LED, the button and the sensor bus
// take their pins from pins()). Reads the board ID (board/revision.h) and then, on a known board,
// keeps SENS_EN low until power admission on 2.0. On 1.0 drives SENS_EN high
// (the pull-up already holds it on) and QWIIC_EN low
// (Qwiic rail off, its bus pins plain inputs without the pull-ups they have from reset), on revision
// 2.0 RADAR_EN low (the LD2412's 5 V off, the radar's serial lines plain inputs likewise) and, on revision 1.0,
// puts the internal pull-down on the BMP580 interrupt line, which floats until the BMP580 is set
// up; on revision 2.0 it holds the microphone's SCK and WS low and makes its
// SD a plain input, until the microphone driver (sensors/microphone.h) takes them. Unknown, inconsistent or changed ID returns
// an error before any revision-specific outputs are configured.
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
// Emergency heater deadline. False if any GPIO operation failed.
bool inhibit_sensor_rail();
// Published before emergency isolation. Latched until reset, independent of GPIO success.
bool sensor_cutoff_requested();
// ESP32-C6 timer interrupt. No driver calls or locks while flash may be unavailable.
void heater_cutoff_isr(void *);
bool sensor_rail_on();
// Why the sensor rail is kept off across restarts (board/sensor_latch.h; revision 2.0 only, None
// elsewhere), read by init(). While it is set, set_sensor_rail(true) is refused.
SensorLatch sensor_latch();
// Records the reason, in RAM at once and then in flash, and switches the radar's 5 V off, which stays
// off as long. Switch the sensor rail off first. An error means
// that the flash copy is missing: the rail stays off only until the next start.
esp_err_t latch_sensor_rail(SensorLatch why);
// The way back, for the setup portal only. Takes effect at the next start.
esp_err_t clear_sensor_latch();
// The gas sensor did not take the command that ends its conditioning, so the rail was cut until the
// next start. True if that happened at the start before this one too (revision 2.0 only).
bool gas_heater_lost_again();
// The gas sensor's conditioning has ended as it should.
void gas_heater_confirmed();
// The current of the whole board (board/input_current.h; revision 2.0 only, nullopt elsewhere): the
// lowest, mean and highest reading since the last call, and the highest ten-second mean since start.
std::optional<InputInterval> take_input_current();
std::optional<uint32_t> highest_input_current_ma();
// Whether that reading and the cut-off can work, tested at every start. After a fault there is no reading
// and no cut-off until the next start.
InputPath input_path();
// The limit from the settings; without a call the default. A test limit goes until the next restart.
void set_input_limit(uint16_t ma);
void test_input_limit(uint16_t ma);
// Back to the setting, if a test limit is active: a test must not switch the unit off in an update.
void end_input_limit_test();
// Switches the whole unit off at the input switch, within a fraction of a second. Revision 2.0 only.
void request_cut_off();
// The last cut-off (state None: there was none).
CutOffRecord last_cut_off();
// True after a cut-off until it is known that the plug has been out: the loads are refused.
bool loads_held();
// Call once a second. `clock_set`: time() is right. `may_restart`: nothing is running that a restart
// would break. While the loads are held it decides when they may come back, and restarts the unit
// then; otherwise it notes a normal run of ten minutes.
void tend_cut_off(bool clock_set, bool may_restart);
// Somebody at the unit wants the loads back: restarts. Returns only if that could not be stored.
void release_loads();
// Set from the moment a restart begins: supplies go off then for no fault of theirs.
bool restarting();
// When the sensor rail was last switched on, in esp_timer microseconds since boot: the sensors'
// start-up time counts from there. Revision 2.0's rail is off until the app switches it on (R21);
// on 1.0 R5 starts it high, then init() cycles it to clear interrupted conditioning.
int64_t sensor_rail_on_since_us();

// Qwiic rail +3V3_QWIIC (revision 1.0: connector and its bus pull-ups), off by default. Same rule as
// above for the Qwiic bus driver. Nothing uses the Qwiic bus yet: only the measuring command
// (settings/rail_command.h) switches the rail, from the app task. ESP_ERR_NOT_SUPPORTED on a board
// without it.
esp_err_t set_qwiic_rail(bool on);
bool qwiic_rail_on();

// The LD2412's switched 5 V (revision 2.0, RADAR_EN), off by default. Switching it off releases the
// serial line to the radar first, so that it cannot feed the unpowered module. The radar task
// (radar/radar.h) and the measuring command switch it. ESP_ERR_NOT_SUPPORTED on a board without it.
esp_err_t set_radar_supply(bool on);
bool radar_supply_on();
// Off during long erases of the flash: one block can hold the processor up for 0.5 s, and a USB-C source
// that gets weaker must be noticed within 60 ms (finding F455). On again after the last pause if it was on,
// or was asked for meanwhile, and is still allowed. Thread-safe; does nothing without the switch.
enum class RadarPause : uint8_t { Update = 1, CrashDump = 2 };
void pause_radar_supply(RadarPause why, bool pause);
bool radar_supply_paused();
// "Radar installed" is off, as admit_power() got it: J6 counts as empty.
bool no_radar();
// The radar's receive line on UART1, an input. While the module on J6 certainly has its supply it gets
// the chip's pull-up (decided 2026-12-11, docs/research/radar-presence.md), otherwise the pull-down, so
// that it never feeds a module without. Both supply switches change it to the pull-down before they go
// off: call this again regularly. Without a powered module the line reads low, which the serial port
// takes for a break: with `on` false the port gets a constant idle level instead of the line.
enum class RadarFeed : uint8_t {
    Unknown,       // no module found yet: only both supplies together make sure
    SensorSupply,  // LD2410S
    FiveVolts,     // LD2412
};
esp_err_t listen_radar(bool on, RadarFeed feed);
// The transmit line drives only while the LD2412's 5 V is on, or with "Radar installed" off (the wire
// test); ESP_ERR_INVALID_STATE otherwise. Never for the LD2410S, which needs no commands.
esp_err_t drive_radar_tx(bool on);
// The levels of the wire test (board/radar_wire.h). Only with "Radar installed" off. Leaves both lines
// plain inputs.
esp_err_t probe_radar_wire(RadarWireLevels &levels);

// What the USB-C source offers (board/source_current.h), on a board with CC_SENSE (revision 2.0);
// Unknown elsewhere or if measurement fails. Sampled every nominal 10 ms.
SourceCurrent source_current();

// Mark the start of Wi-Fi initialization, including setup-only operation.
void mark_wifi_start();
CcDiagnostics cc_diagnostics();
std::string_view previous_cc_withdrawal();
// The class that has been the same for five seconds (RecoveryWindow), Unknown until then.
SourceCurrent stable_source();
// Restricted until the supply has been disconnected (PowerHistory::Lockout).
bool locked_out();
// The brake on repeated failed starts (board/start_guard.h; revision 2.0, elsewhere never a delay).
// Starts in a row before this one that did not run for a minute:
uint8_t failed_starts();
// How long to wait before the loads go on:
uint32_t start_delay_s();
// Call right before the first load goes on, and once the loads have run for StartGuard::kSettledS
// (false: not stored, try again later).
void start_begins();
bool start_settled();
// Gives D+ and D- back to the USB port if a reset came in the middle of find_charger(). The very first thing
// at a start: without it, flashing over USB could be gone until the next RESET.
void recover_usb_lines();
// Looks once per start whether the supply is a USB-A wall charger (board/usb_charger.h). NotYet until the
// default class has been the same for five seconds; call again. Takes up to six seconds. Only with all
// loads off, and never after a computer was seen or while a lost grant forbids this kind of supply.
enum class ChargerSearch : uint8_t { NotYet, No, Found };
ChargerSearch find_charger();
// True once find_charger() has found one.
bool charger_found();
// What to leave out on such a charger (board/load_plan.h), of the loads this unit has. Call before the
// first load goes on; writes the record. On any other supply: nothing. From here on the voltage is watched
// (board/supply_sag.h), and loads_off() can grow at any time. The radar's 5 V then go off at once; whoever
// runs another load looks at least once a second.
LoadMask plan_loads(LoadMask fitted);
LoadMask loads_off();
// What is on at the moment, from whoever runs it: tag scan and CO2. The radar's 5 V are known here, and the
// display is never dropped while the unit runs.
void load_active(LoadMask loads, bool on);
// The first refresh of the display since the start has ended, or there is none.
void first_refresh_done();
// The supply has sagged too far since the start, or something is left out because of it.
bool charger_weak();
// What is left out (left_out_text()); empty with a supply that is strong enough.
std::string loads_left_out();
// Call about once a second with the time since the start, while the loads are on, from the app task:
// records what a sag has taken off, and a run of LoadPlan::kLastedS, which goes on through software
// restarts and crashes.
void tend_load_plan(uint32_t uptime_s);
// Forgets that the charger was too weak: after a restart everything is tried again.
esp_err_t retry_loads();
// The deepest sag of the 5 V since the loads went on, in tenths of a per cent (SagWatch). Only on a
// supply of the default class, that is behind a USB-A plug.
std::optional<int> supply_sag_permille();
// Decides what the source allows. At the start (`late` false) on the class as settled; `late`, for a
// unit that started restricted, on the class that has been stable for five seconds.
PowerMode admit_power(bool dedicated, bool no_radar, bool late);
PowerMode active_power();
bool load_power_allowed();
bool radar_power_allowed();  // false too while loads_off() has it

}  // namespace board
