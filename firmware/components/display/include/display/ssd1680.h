// Driver for the panel's controller, the SSD1680 on Good Display's GDEY0213B74 (2.13", 122 x 250,
// black and white). Pure: it talks through PanelBus and is tested on the PC against a mock.
// Commands and values from the panel's specification (docs/datasheets, command table on pages 15
// to 24, operating sequence on page 31) and Good Display's sample code for this panel.
//
// One call shows one picture and leaves the controller in deep sleep (about 1 uA; the picture
// stays without power). Every call starts with a reset and sets the controller up from nothing,
// so nothing depends on what an earlier call or a crash left behind:
//
//   reset, software reset, panel setup, the picture, the update sequence, supply check, deep sleep
//
// The supply check asks the controller whether its high voltages come up. They come from the booster
// behind a self-resetting fuse (F1), which closes again by itself after a trip: without the check
// a fault would heat the board at every refresh and nobody would notice (docs/decisions.md, "Rev 2.0
// display fuse on 19 December 2026"). The update sequence has switched the supply off by then, so it
// is switched on once more, without driving the panel. A fuse that has just tripped is still hot.
//
// The controller compares two pictures in its RAM. A full refresh drives every pixel through
// black and white (the panel flashes, about 3 s) and gets the new picture in both. A partial
// refresh (about 0.4 s, no flashing) only moves the pixels that differ between the picture shown
// until now and the new one, so it needs the shown picture exactly; it leaves a faint trace of
// what was there, which the next full refresh clears.
#pragma once

#include <cstdint>
#include <expected>
#include <initializer_list>

#include "display/canvas.h"
#include "display/panel_bus.h"

namespace display {

enum class PanelError : uint8_t {
    PowerUnknown,  // activation attempted, then the supply not ready or its shutdown not confirmed
                   // (see Ssd1680::failed_step)
    Bus,      // the SPI driver refused a transfer
    Timeout,  // BUSY stayed high: no panel plugged in, or the controller hangs
};

constexpr const char *to_string(PanelError error)
{
    switch (error) {
    case PanelError::PowerUnknown: return "panel supply uncertain";
    case PanelError::Bus:     return "SPI error";
    case PanelError::Timeout: return "busy timeout";
    }
    return "?";
}

using PanelResult = std::expected<void, PanelError>;

class Ssd1680 {
public:
    // How long BUSY may stay high. The specification gives 3 s for a full and 0.42 s for a partial
    // refresh at 25 degrees; both take longer in the cold (the controller measures the temperature
    // and picks its waveform by it), so the limits are generous.
    static constexpr uint32_t kResetTimeoutMs = 1000;
    static constexpr uint32_t kFullTimeoutMs = 15'000;
    static constexpr uint32_t kPartialTimeoutMs = 5000;
    // For each step of the supply check. The detection itself ends after 250 ms at the latest.
    static constexpr uint32_t kSupplyTimeoutMs = 400;

    explicit Ssd1680(PanelBus &bus) : bus_(bus) {}

    // Shows `picture` with a full refresh.
    PanelResult show_full(const Frame &picture);

    // Shows `picture` with a partial refresh. `shown` must be the picture on the panel now.
    PanelResult show_partial(const Frame &picture, const Frame &shown);

    // After PanelError::PowerUnknown: the step of the update sequence that failed, for the log.
    // Empty before the first such failure.
    const char *failed_step() const { return failed_step_; }

    // True once the controller has released BUSY after a reset. Without a panel the pull-up holds
    // BUSY high for ever, so this proves that a panel is there, even if no refresh ever succeeds.
    bool answered() const { return answered_; }

private:
    PanelResult start(uint8_t border);
    PanelResult write_ram(uint8_t command, const Frame &picture);
    PanelResult update(uint8_t sequence, uint32_t timeout_ms);
    const char *check_supply(bool &off);
    PanelResult send(uint8_t command, std::initializer_list<uint8_t> data = {});

    PanelBus &bus_;
    const char *failed_step_ = "";
    bool answered_ = false;
};

}  // namespace display
