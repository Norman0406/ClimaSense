// The microphone task (ICS-43434, revision 2.0): I2S receive by DMA, A-weighting and sound levels.
// Written, not run on a board.
//
// The task runs at priority 2, below the sensor task (5) and above the app task (1): it never delays
// a sensor tick, and the DMA's 60 ms of buffers ride out the app task and Wi-Fi. It reads one 10 ms
// DMA buffer at a time, takes each 24-bit sample through the A-weighting filter (sensors/a_weighting.h)
// into 125 ms blocks (sensors/sound_level.h) and adds the blocks of each second that had signal to the
// publish window (sensors/mic_stream.h, which holds all the task's rules and is tested on the PC).
// Nothing of the audio leaves the task: not a sample, not a block; only the window's two levels (Leq
// and maximum), taken with each state message (sensors::take_snapshot()).
//
// Health (sensors/recovery.h): over each second the samples must move (mic::SignalCheck); a second
// without signal counts as a failed reading. A microphone that worked and then stays silent for
// 10 seconds is stuck and gets the sensor rail cycled by the sensor task, like a hung sensor. One that
// never worked since start gets one rail cycle, then counts as missing: its clocks stop and are held
// low, and it is tried again quietly every 5 minutes and after every rail cycle.
//
// Rail hook: the sensor rail feeds the microphone, and its clock lines must not drive an unpowered
// part. The sensor task calls before_rail_off() before it switches the rail off: the task stops the
// I2S channel, holds SCK and WS low as plain GPIO outputs (i2s_channel_disable() keeps them attached
// to the I2S peripheral, which leaves their level undefined) and acknowledges. resume() lets it
// attach the pins again (i2s_channel_reconfig_std_gpio()), restart and throw away the start-up samples.
#pragma once

#include <cstdint>

#include "esp_err.h"

#include "sensors/recovery.h"
#include "sensors/settings.h"
#include "sensors/sound_level.h"

namespace sensors::mic {

// Starts the task with the rate and calibration offset in `settings`. Call once, on a board with a
// microphone and with it switched on. The sensor task serializes startup and rail cycles.
// Both start() and resume() wait for permission from the gas conditioning state machine.
esp_err_t start(const SensorSettings &settings);

// True once start() has created the task.
bool running();

// Called around a rail cycle or a fresh conditioning attempt after a gas sensor returns.
// before_rail_off() waits until the clocks are stopped and held low (at most 500 ms).
[[nodiscard]] bool before_rail_off();
// Only a physical rail cycle counts toward microphone recovery.
void resume(bool rail_cycled);

// For the sensor task's recovery rule and the state message. Thread-safe.
SensorState state();
bool stuck();
bool missing();
bool failing();  // a failed second since the last good one

// The levels since the last call, with the calibration offset; starts the next window. Thread-safe.
SoundLevels take_levels();

}  // namespace sensors::mic
