#pragma once

#include "board/pins.h"

namespace board {

// Rev 2 CPU-only resets can leave peripheral outputs and pad holds intact.
// Park every signal before dropping either supply. Release the enables last.
inline constexpr int kSwitchedSignals[] = {
    kPinsRev2_0.mic_sck, kPinsRev2_0.mic_ws, kPinsRev2_0.mic_sd,
    kPinsRev2_0.i2c_sens_sda, kPinsRev2_0.i2c_sens_scl, kPinsRev2_0.radar_tx, kPinsRev2_0.radar_rx,
};

constexpr bool is_mic_clock(int pin)
{
    return pin == kPinsRev2_0.mic_sck || pin == kPinsRev2_0.mic_ws;
}

template <typename Park, typename Disable, typename Release>
int prepare_rev2_pins(Park park, Disable disable, Release release)
{
    constexpr int enables[] = {kPinsRev2_0.sens_en, kPinsRev2_0.radar_en};
    for (int pin : kSwitchedSignals) {
        if (int err = park(pin, is_mic_clock(pin))) {
            return err;
        }
    }
    for (int pin : enables) {
        if (int err = disable(pin)) {
            return err;
        }
    }
    for (int pin : kSwitchedSignals) {
        if (int err = release(pin)) {
            return err;
        }
    }
    for (int pin : enables) {
        if (int err = release(pin)) {
            return err;
        }
    }
    return 0;
}

}  // namespace board
