#include "esp_panel_bus.h"

#include <algorithm>
#include <cstddef>
#include <cstring>
#include <initializer_list>

#include "driver/gpio.h"
#include "esp_check.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "soc/soc_caps.h"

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
    dc_ = pins.epd_dc;
    rst_ = pins.epd_rst;
    busy_ = pins.epd_busy;

    ESP_RETURN_ON_ERROR(config_output(rst_, true), kTag, "RES#");
    ESP_RETURN_ON_ERROR(config_output(dc_, false), kTag, "D/C#");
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
    // Without DMA: the chip has three receive channels, and the ADC (board.cpp), the microphone and the
    // encryption need them. The transfers are polled anyway, so DMA would save nothing.
    ESP_RETURN_ON_ERROR(spi_bus_initialize(kHost, &bus, SPI_DMA_DISABLED), kTag, "SPI bus");

    spi_device_interface_config_t device{};
    device.mode = 0;
    device.clock_speed_hz = kClockHz;
    device.spics_io_num = pins.epd_cs;
    device.queue_size = 1;
    device.flags = SPI_DEVICE_3WIRE | SPI_DEVICE_HALFDUPLEX;  // the status byte comes back on MOSI
    ESP_RETURN_ON_ERROR(spi_bus_add_device(kHost, &device, &device_), kTag, "SPI device");

    // The lines have no series resistors (docs/hardware/rev-2.0.md): less drive, slower edges.
    for (const int pin : {pins.epd_sck, pins.epd_mosi, pins.epd_cs, dc_, rst_}) {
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

bool EspPanelBus::transmit(std::span<const uint8_t> bytes, uint32_t flags)
{
    spi_transaction_t transaction{};
    transaction.length = bytes.size() * 8;
    if (bytes.size() <= sizeof(transaction.tx_data)) {
        transaction.flags = flags | SPI_TRANS_USE_TXDATA;
        std::memcpy(transaction.tx_data, bytes.data(), bytes.size());
    } else {
        transaction.flags = flags;
        transaction.tx_buffer = bytes.data();
    }
    const esp_err_t err = spi_device_polling_transmit(device_, &transaction);
    if (err != ESP_OK) {
        ESP_LOGW(kTag, "SPI transfer of %u bytes failed: %s", static_cast<unsigned>(bytes.size()), esp_err_to_name(err));
    }
    return err == ESP_OK;
}

// Chip select goes high between the command and its data, and between the pieces of the data; the
// controller keeps the command until the next one.
bool EspPanelBus::command(uint8_t command, std::span<const uint8_t> data)
{
    gpio_set_level(gpio(dc_), 0);
    if (!transmit(std::span<const uint8_t>(&command, 1))) {
        return false;
    }
    if (data.empty()) {
        return true;
    }
    gpio_set_level(gpio(dc_), 1);
    while (!data.empty()) {
        const auto piece = data.first(std::min<std::size_t>(data.size(), SOC_SPI_MAXIMUM_BUFFER_SIZE));
        if (!transmit(piece)) {
            return false;
        }
        data = data.subspan(piece.size());
    }
    return true;
}

// SSD1680 Rev 1.4, figure 6-2: chip select stays low from the command to the end of the byte read.
// For some microseconds between the two, both sides may drive the line; the pin's low drive
// strength keeps that harmless.
std::optional<uint8_t> EspPanelBus::read(uint8_t command)
{
    if (const esp_err_t err = spi_device_acquire_bus(device_, portMAX_DELAY); err != ESP_OK) {
        ESP_LOGW(kTag, "SPI bus not acquired: %s", esp_err_to_name(err));
        return std::nullopt;
    }
    std::optional<uint8_t> value;
    gpio_set_level(gpio(dc_), 0);
    if (transmit(std::span<const uint8_t>(&command, 1), SPI_TRANS_CS_KEEP_ACTIVE)) {
        gpio_set_level(gpio(dc_), 1);
        spi_transaction_t transaction{};
        transaction.flags = SPI_TRANS_USE_RXDATA;
        transaction.rxlength = 8;
        if (const esp_err_t err = spi_device_polling_transmit(device_, &transaction); err == ESP_OK) {
            value = transaction.rx_data[0];
        } else {
            ESP_LOGW(kTag, "SPI read failed: %s", esp_err_to_name(err));
        }
    }
    spi_device_release_bus(device_);
    return value;
}

bool EspPanelBus::wait_level(int level, uint32_t timeout_ms)
{
    // Sample after a poll interval so reset has time to assert BUSY.
    const TickType_t start = xTaskGetTickCount();
    const TickType_t limit = pdMS_TO_TICKS(timeout_ms);
    do {
        sleep_ms(kBusyPollMs);
        if (gpio_get_level(gpio(busy_)) == level) {
            return true;
        }
    } while (xTaskGetTickCount() - start < limit);
    return false;
}

void EspPanelBus::delay_ms(uint32_t ms) { sleep_ms(ms); }

}  // namespace display
