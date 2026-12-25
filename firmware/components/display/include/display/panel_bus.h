// The e-paper panel's lines as the SSD1680 driver sees them. Pure interface, no ESP-IDF
// dependencies: EspPanelBus implements it on the chip (SPI, D/C#, RES#, BUSY), a GoogleMock mock
// in the unit tests (firmware/test/host).
#pragma once

#include <cstdint>
#include <optional>
#include <span>

namespace display {

// Not thread-safe: the display task is the only user.
class PanelBus {
public:
    virtual ~PanelBus() = default;

    // Pulls RES# low, releases it and waits, with the times the panel's specification asks for
    // (10 ms each). The only way out of the controller's deep sleep.
    virtual void reset() = 0;

    // One command byte (D/C# low) followed by its data bytes (D/C# high), which may be none.
    // False if the SPI driver refused the transfer.
    virtual bool command(uint8_t command, std::span<const uint8_t> data) = 0;

    // One command byte, then one byte read back from the controller on the same data line. Nothing if
    // the SPI driver refused the transfer. A controller that does not answer gives any value.
    virtual std::optional<uint8_t> read(uint8_t command) = 0;

    // Waits until BUSY is low. False if it is still high after `timeout_ms`: the controller hangs,
    // or no panel is plugged in (the line is then held high by the chip's pull-up).
    virtual bool wait_idle(uint32_t timeout_ms) = 0;

    // Wait for BUSY high after activation or entry into deep sleep.
    virtual bool wait_busy(uint32_t timeout_ms) = 0;

    virtual void delay_ms(uint32_t ms) = 0;

protected:
    PanelBus() = default;
    PanelBus(const PanelBus &) = delete;
    PanelBus &operator=(const PanelBus &) = delete;
};

}  // namespace display
