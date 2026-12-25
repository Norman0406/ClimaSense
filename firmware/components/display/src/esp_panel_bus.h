// The panel's lines on the chip: SPI2 through the GPIO matrix for clock, data and chip select,
// plain GPIOs for D/C#, RES# and BUSY (docs/hardware/rev-2.0.md, "Pin map" and "For the firmware").
#pragma once

#include "driver/spi_master.h"
#include "esp_err.h"

#include "board/pins.h"
#include "display/panel_bus.h"

namespace display {

class EspPanelBus final : public PanelBus {
public:
    // Mode 0, one data line for both directions. The controller takes 20 MHz for writing but only
    // 2.5 MHz for reading (SSD1680 Rev 1.4, table 12-1), and 8000 bytes per refresh need no speed:
    // 2 MHz for both. No series resistors on the lines, so the second-weakest drive strength.
    // NOT YET LOOKED AT ON A BOARD: check SCK's edges on its test pad (TP5).
    static constexpr int kClockHz = 2'000'000;

    // Sets up the pins and the SPI bus. RES# and CS# stay high, as their pull-ups hold them.
    esp_err_t open(const board::PinMap &pins);

    void reset() override;
    bool command(uint8_t command, std::span<const uint8_t> data) override;
    std::optional<uint8_t> read(uint8_t command) override;
    bool wait_idle(uint32_t timeout_ms) override { return wait_level(0, timeout_ms); }
    bool wait_busy(uint32_t timeout_ms) override { return wait_level(1, timeout_ms); }
    void delay_ms(uint32_t ms) override;

private:
    bool wait_level(int level, uint32_t timeout_ms);
    bool transmit(std::span<const uint8_t> bytes, uint32_t flags = 0);

    spi_device_handle_t device_ = nullptr;
    int dc_ = board::kNoPin;
    int rst_ = board::kNoPin;
    int busy_ = board::kNoPin;
};

}  // namespace display
