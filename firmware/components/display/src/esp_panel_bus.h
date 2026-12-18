// The panel's lines on the chip: SPI2 through the GPIO matrix for clock, data and chip select,
// plain GPIOs for RES# and BUSY (docs/hardware/rev-2.0.md, "Pin map" and "For the firmware").
#pragma once

#include "driver/spi_master.h"
#include "esp_err.h"

#include "board/pins.h"
#include "display/panel_bus.h"
#include "display/three_wire.h"

namespace display {

class EspPanelBus final : public PanelBus {
public:
    // Write only, mode 0. The specification allows 20 MHz; the lines have no series resistors and
    // 9000 wire bytes per refresh need no speed, so 4 MHz and the pins' second-weakest drive strength.
    // NOT YET LOOKED AT ON A BOARD: check SCK's edges on its test pad (TP5).
    static constexpr int kClockHz = 4'000'000;

    // Sets up the pins and the SPI bus. RES# and CS# stay high, as their pull-ups hold them.
    esp_err_t open(const board::PinMap &pins);

    bool begin_boost(uint32_t limit_ms) override;
    bool boost_live() override;
    bool finish_boost(bool confirmed_sleep) override;
    void reset() override;
    bool command(uint8_t command, std::span<const uint8_t> data) override;
    bool wait_idle(uint32_t timeout_ms) override { return wait_level(0, timeout_ms); }
    bool wait_busy(uint32_t timeout_ms) override { return wait_level(1, timeout_ms); }
    void delay_ms(uint32_t ms) override;

private:
    bool wait_level(int level, uint32_t timeout_ms);
    bool word(bool data, uint8_t value);

    bool boosting_ = false;  // reset and RAM setup also poll BUSY, with Q2 off
    spi_device_handle_t device_ = nullptr;
    alignas(4) WireFrame wire_{};
    int rst_ = board::kNoPin;
    int busy_ = board::kNoPin;
};

}  // namespace display
