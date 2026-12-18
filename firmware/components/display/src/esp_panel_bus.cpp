#include "esp_panel_bus.h"

#include <initializer_list>

#include "driver/gpio.h"
#include "esp_check.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#include "board/board.h"
#include "display/canvas.h"

namespace display {

namespace {

constexpr const char *kTag = "display";
constexpr spi_host_device_t kHost = SPI2_HOST;
// How often BUSY is looked at while the panel refreshes.
constexpr uint32_t kBusyPollMs = 10;

constexpr gpio_num_t gpio(int pin) { return static_cast<gpio_num_t>(pin); }

// At least `ms`: a delay of n ticks ends up to one tick early.
void sleep_ms(uint32_t ms) { vTaskDelay(pdMS_TO_TICKS(ms) + 1); }

// Output with its level set before the driver is enabled, so the line never glitches.
esp_err_t config_output(int pin, bool level)
{
    ESP_RETURN_ON_ERROR(gpio_set_level(gpio(pin), level ? 1 : 0), kTag, "set level IO%d", pin);
    gpio_config_t cfg{};
    cfg.pin_bit_mask = 1ULL << pin;
    cfg.mode = GPIO_MODE_OUTPUT;
    cfg.pull_up_en = GPIO_PULLUP_DISABLE;
    cfg.pull_down_en = GPIO_PULLDOWN_DISABLE;
    cfg.intr_type = GPIO_INTR_DISABLE;
    return gpio_config(&cfg);
}

}  // namespace

esp_err_t EspPanelBus::open(const board::PinMap &pins)
{
    rst_ = pins.epd_rst;
    busy_ = pins.epd_busy;

    ESP_RETURN_ON_ERROR(config_output(rst_, true), kTag, "RES#");
    // BUSY is driven by the panel. With the pull-up, a board without a panel reads "busy" for
    // ever and the first refresh ends in a timeout, instead of seeming to work on a floating line.
    gpio_config_t busy{};
    busy.pin_bit_mask = 1ULL << busy_;
    busy.mode = GPIO_MODE_INPUT;
    busy.pull_up_en = GPIO_PULLUP_ENABLE;
    busy.pull_down_en = GPIO_PULLDOWN_DISABLE;
    busy.intr_type = GPIO_INTR_DISABLE;
    ESP_RETURN_ON_ERROR(gpio_config(&busy), kTag, "BUSY");

    spi_bus_config_t bus{};
    for (int &pin : bus.iocfg) {
        pin = -1;
    }
    bus.mosi_io_num = pins.epd_mosi;
    bus.sclk_io_num = pins.epd_sck;
    bus.max_transfer_sz = static_cast<int>(wire_.size());  // a whole picture in one transfer
    ESP_RETURN_ON_ERROR(spi_bus_initialize(kHost, &bus, SPI_DMA_CH_AUTO), kTag, "SPI bus");

    spi_device_interface_config_t device{};
    device.mode = 0;
    // Write-only. One 250 ns cycle either side covers the panel's 60/65 ns
    // CS setup/hold minima. IDF only supports CS setup in half-duplex mode.
    device.flags = SPI_DEVICE_HALFDUPLEX;
    device.cs_ena_pretrans = 1;
    device.cs_ena_posttrans = 1;
    device.clock_speed_hz = kClockHz;
    device.spics_io_num = pins.epd_cs;
    device.queue_size = 1;
    ESP_RETURN_ON_ERROR(spi_bus_add_device(kHost, &device, &device_), kTag, "SPI device");

    // The lines have no series resistors (docs/hardware/rev-2.0.md): less drive, slower edges.
    for (const int pin : {pins.epd_sck, pins.epd_mosi, pins.epd_cs, rst_}) {
        ESP_RETURN_ON_ERROR(gpio_set_drive_capability(gpio(pin), GPIO_DRIVE_CAP_1), kTag, "drive strength IO%d", pin);
    }
    return ESP_OK;
}

void EspPanelBus::reset()
{
    gpio_set_level(gpio(rst_), 0);
    sleep_ms(10);
    gpio_set_level(gpio(rst_), 1);
    sleep_ms(10);
}

bool EspPanelBus::begin_boost(uint32_t limit_ms)
{
    boosting_ = board::begin_display_boost(limit_ms) == ESP_OK;
    return boosting_;
}

bool EspPanelBus::boost_live() { return board::display_boost_live(); }

bool EspPanelBus::finish_boost(bool confirmed_sleep)
{
    const bool released = board::finish_display_boost(confirmed_sleep);
    boosting_ = false;
    return released;
}

// The C6 cannot send 8n+1 bits in the data phase. Use the SPI command
// phase for the D/C bit, with CS held low through the eight payload bits.
bool EspPanelBus::word(bool data, uint8_t value)
{
    if (boosting_ && !boost_live()) {
        return false;
    }
    spi_transaction_ext_t tx{};
    tx.base.flags = SPI_TRANS_USE_TXDATA | SPI_TRANS_VARIABLE_CMD;
    tx.command_bits = 1;
    tx.base.cmd = data ? 1 : 0;
    tx.base.length = 8;
    tx.base.tx_data[0] = value;
    return spi_device_polling_transmit(device_, &tx.base) == ESP_OK;
}

bool EspPanelBus::command(uint8_t command, std::span<const uint8_t> data)
{
    if (!word(false, command)) {
        return false;
    }
    if (data.size() == kFrameBytes) {
        pack_frame(data.first<kFrameBytes>(), wire_);
        spi_transaction_t tx{};
        tx.length = wire_.size() * 8;
        tx.tx_buffer = wire_.data();
        return spi_device_polling_transmit(device_, &tx) == ESP_OK;
    }
    for (const auto value : data) {
        if (!word(true, value)) {
            return false;
        }
    }
    return true;
}

bool EspPanelBus::wait_level(int level, uint32_t timeout_ms)
{
    // Sample after a poll interval so reset has time to assert BUSY.
    const TickType_t start = xTaskGetTickCount();
    const TickType_t limit = pdMS_TO_TICKS(timeout_ms);
    do {
        sleep_ms(kBusyPollMs);
        if (boosting_ && !boost_live()) {
            return false;
        }
        if (gpio_get_level(gpio(busy_)) == level) {
            return true;
        }
    } while (xTaskGetTickCount() - start < limit);
    return false;
}

void EspPanelBus::delay_ms(uint32_t ms) { sleep_ms(ms); }

}  // namespace display
