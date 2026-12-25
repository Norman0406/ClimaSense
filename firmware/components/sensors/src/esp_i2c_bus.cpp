#include "sensors/esp_i2c_bus.h"
#include "sensors/devices.h"

#include "driver/gpio.h"
#include "esp_check.h"
#include "esp_rom_sys.h"
#include "esp_log.h"
#include "board/board.h"

namespace sensors {

namespace {

constexpr const char *kTag = "i2c";

I2cResult to_result(esp_err_t err)
{
    switch (err) {
    case ESP_OK:                   return {};
    case ESP_ERR_NOT_FOUND:        // probe: no ACK
    case ESP_ERR_INVALID_RESPONSE: // transfers: NACK
        return std::unexpected(I2cError::Nack);
    case ESP_ERR_TIMEOUT:          return std::unexpected(I2cError::Timeout);
    default:                       return std::unexpected(I2cError::Other);
    }
}

}  // namespace

esp_err_t EspI2cBus::open(const Config &config)
{
    ESP_RETURN_ON_FALSE(!board::sensor_cutoff_requested(), ESP_ERR_INVALID_STATE, kTag, "sensor cutoff");
    ESP_RETURN_ON_FALSE(bus_ == nullptr, ESP_ERR_INVALID_STATE, kTag, "already open");

    i2c_master_bus_config_t cfg{};
    cfg.i2c_port = config.port;
    cfg.sda_io_num = config.sda;
    cfg.scl_io_num = config.scl;
#if SOC_LP_I2C_SUPPORTED
    if (config.port >= SOC_HP_I2C_NUM) {
        cfg.lp_source_clk = LP_I2C_SCLK_DEFAULT;
    } else {
        cfg.clk_source = I2C_CLK_SRC_DEFAULT;
    }
#else
    cfg.clk_source = I2C_CLK_SRC_DEFAULT;
#endif
    cfg.glitch_ignore_cnt = 7;
    cfg.flags.enable_internal_pullup = 0;  // external pulls follow the switched supply

    ESP_RETURN_ON_ERROR(i2c_new_master_bus(&cfg, &bus_), kTag, "new bus on port %d", config.port);
    // Revision 2.0's SDA is 213 mm long, without a series resistor, and runs next to the microphone's
    // word select for 63 mm. With the default strength (estimated 35 ohm) a fast falling edge can ring
    // the sensors' pins below their rating of -0.3 V (finding F302, by calculation). The weakest
    // setting, estimated 140 ohm, does not undershoot in that calculation; the next stronger one still
    // can. Only falling edges are driven: the pull-ups make the rising ones. Set at every opening.
    // Low level: 2.2 kOhm draw 1.5 mA, 0.21 V, against 0.4 V allowed. Fall time from 70 to
    // 30 %: 0.85 x 140 ohm x 65 pF = 8 ns, against 300 ns allowed; it delays both lines alike.
    if (config.weakest_drive) {
        for (const gpio_num_t pin : {config.sda, config.scl}) {
            if (const esp_err_t err = gpio_set_drive_capability(pin, GPIO_DRIVE_CAP_0); err != ESP_OK) {
                i2c_del_master_bus(bus_);
                bus_ = nullptr;
                ESP_LOGE(kTag, "drive strength of IO%d: %s", static_cast<int>(pin), esp_err_to_name(err));
                return err;
            }
        }
    }
    config_ = config;
    device_count_ = 0;
    return ESP_OK;
}

esp_err_t EspI2cBus::close()
{
    if (bus_ == nullptr) {
        return ESP_OK;
    }
    while (device_count_ > 0) {
        if (auto err = i2c_master_bus_rm_device(devices_[device_count_ - 1].handle); err != ESP_OK) {
            return err;
        }
        --device_count_;
    }
    if (auto err = i2c_del_master_bus(bus_); err != ESP_OK) {
        return err;
    }
    bus_ = nullptr;
    return ESP_OK;
}

i2c_master_dev_handle_t EspI2cBus::device(uint16_t address)
{
    if (board::sensor_cutoff_requested()) {
        return nullptr;
    }
    for (std::size_t i = 0; i < device_count_; ++i) {
        if (devices_[i].address == address) {
            return devices_[i].handle;
        }
    }
    if (bus_ == nullptr || device_count_ == kMaxDevices) {
        return nullptr;
    }
    i2c_device_config_t cfg{};
    cfg.dev_addr_length = I2C_ADDR_BIT_LEN_7;
    cfg.device_address = address;
    cfg.scl_speed_hz = config_.frequency_hz;
    i2c_master_dev_handle_t handle = nullptr;
    if (i2c_master_bus_add_device(bus_, &cfg, &handle) != ESP_OK) {
        return nullptr;
    }
    devices_[device_count_++] = Device{address, handle};
    return handle;
}

I2cResult EspI2cBus::probe(uint8_t address)
{
    if (bus_ == nullptr || board::sensor_cutoff_requested()) {
        return std::unexpected(I2cError::Other);
    }
    if (address > 0x7f) {
        return std::unexpected(I2cError::Other);
    }
    // IDF 6.1.1 forces probes to 100 kHz. Keep the legacy LP path on Rev 1.
    if (config_.frequency_hz == kRev1SensorBusHz) {
        return to_result(i2c_master_probe(bus_, address, kTimeoutMs));
    }

    // Send just the write address and check its ACK. Reuse one handle for
    // the entire scan, including missing addresses and later recovery probes.
    auto dev = device(I2C_DEVICE_ADDRESS_NOT_USED);
    if (dev == nullptr) {
        return std::unexpected(I2cError::Other);
    }
    uint8_t address_byte = static_cast<uint8_t>(address << 1);
    i2c_operation_job_t ops[3]{};
    ops[0].command = I2C_MASTER_CMD_START;
    ops[1].command = I2C_MASTER_CMD_WRITE;
    ops[1].write.ack_check = true;
    ops[1].write.data = &address_byte;
    ops[1].write.total_bytes = 1;
    ops[2].command = I2C_MASTER_CMD_STOP;
    const auto err = i2c_master_execute_defined_operations(dev, ops, std::size(ops), kTimeoutMs);
    // IDF can return INVALID_RESPONSE for a timeout as well as a NACK.
    // Allow STOP to settle before treating a stuck line as a bus fault.
    if (err == ESP_ERR_INVALID_RESPONSE) {
        esp_rom_delay_us(2);
        if (!gpio_get_level(config_.scl) || !gpio_get_level(config_.sda)) {
            return std::unexpected(I2cError::Timeout);
        }
    }
    return to_result(err);
}

I2cResult EspI2cBus::write(uint8_t address, std::span<const uint8_t> data)
{
    i2c_master_dev_handle_t dev = device(address);
    if (dev == nullptr) {
        return std::unexpected(I2cError::Other);
    }
    return to_result(i2c_master_transmit(dev, data.data(), data.size(), kTimeoutMs));
}

I2cResult EspI2cBus::read(uint8_t address, std::span<uint8_t> data)
{
    i2c_master_dev_handle_t dev = device(address);
    if (dev == nullptr) {
        return std::unexpected(I2cError::Other);
    }
    return to_result(i2c_master_receive(dev, data.data(), data.size(), kTimeoutMs));
}

I2cResult EspI2cBus::write_read(uint8_t address, std::span<const uint8_t> tx, std::span<uint8_t> rx)
{
    i2c_master_dev_handle_t dev = device(address);
    if (dev == nullptr) {
        return std::unexpected(I2cError::Other);
    }
    return to_result(i2c_master_transmit_receive(dev, tx.data(), tx.size(), rx.data(), rx.size(), kTimeoutMs));
}

}  // namespace sensors
