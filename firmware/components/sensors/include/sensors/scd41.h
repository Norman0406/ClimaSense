// Sensirion SCD41 CO2 sensor (with its own temperature and humidity). Pure logic on top of
// I2cBus, tested on the PC.
//
// Used in low-power periodic mode by default (a value every 30 s; decided 2026-12-11,
// sensors/settings.h). Periodic measurement every 5 s and single shots can be chosen in the settings; in single-shot mode
// automatic calibration is disabled for fast shots, otherwise scaled to the interval
// (scd41_asc_periods in sensors/settings.h). Commands are 16-bit words; responses and
// arguments are Sensirion words with CRC (sensirion.h). Commands that take 1 ms before the
// response can be read wait through the delay function passed in; the long waits (stop:
// 500 ms, single shot: 5 s) are left to the caller, which must not block for them.
// Commands and waits from Sensirion's embedded-i2c-scd4x driver.
#pragma once

#include <array>
#include <cstddef>
#include <cstdint>

#include "sensors/i2c_bus.h"
#include "sensors/sensor_error.h"

namespace sensors {

struct Scd41Reading {
    uint16_t co2_ppm;
    int32_t temperature_mc;     // the SCD41's own, minus its temperature offset; the SHT45 is the room's
    int32_t humidity_mpercent;
};

class Scd41 {
public:
    using DelayMs = void (*)(uint32_t ms);

    static constexpr uint8_t kAddress = 0x62;

    static constexpr uint16_t kCmdStopPeriodic = 0x3F86;
    static constexpr uint16_t kCmdStartPeriodic = 0x21B1;
    static constexpr uint16_t kCmdStartLowPowerPeriodic = 0x21AC;
    static constexpr uint16_t kCmdMeasureSingleShot = 0x219D;
    static constexpr uint16_t kCmdGetDataReady = 0xE4B8;
    static constexpr uint16_t kCmdReadMeasurement = 0xEC05;
    static constexpr uint16_t kCmdSetAmbientPressure = 0xE000;
    static constexpr uint16_t kCmdGetSerialNumber = 0x3682;
    static constexpr uint16_t kCmdSetAscEnabled = 0x2416;
    static constexpr uint16_t kCmdGetAscEnabled = 0x2313;
    static constexpr uint16_t kCmdSetTemperatureOffset = 0x241D;
    static constexpr uint16_t kCmdGetTemperatureOffset = 0x2318;
    static constexpr uint16_t kCmdSetAscInitialPeriod = 0x2445;
    static constexpr uint16_t kCmdGetAscInitialPeriod = 0x2340;
    static constexpr uint16_t kCmdSetAscStandardPeriod = 0x244E;
    static constexpr uint16_t kCmdGetAscStandardPeriod = 0x234B;

    static constexpr uint32_t kCommandMs = 1;        // before a response can be read
    static constexpr uint32_t kStopMs = 500;         // after stop_periodic_measurement()
    static constexpr uint32_t kSingleShotMs = 5000;  // after start_single_shot()

    // The offset range the datasheet recommends (section 3.7.1); 4 C is its default.
    static constexpr int32_t kMaxTemperatureOffsetMc = 20'000;

    // Range the SCD41 accepts for pressure compensation.
    static constexpr int32_t kMinPressurePa = 70'000;
    static constexpr int32_t kMaxPressurePa = 120'000;

    Scd41(I2cBus &bus, DelayMs delay_ms) : bus_(bus), delay_ms_(delay_ms) {}

    // Leaves periodic mode if the sensor is in it (it keeps running across an ESP32 reset while
    // its supply stays on). Harmless when it is idle. Then wait kStopMs before the next command.
    SensorResult<void> stop_periodic_measurement();

    SensorResult<uint64_t> read_serial();  // 48 bits
    SensorResult<bool> automatic_self_calibration_enabled();
    // Volatile only. Confirm the sensor actually accepted the requested mode.
    SensorResult<void> ensure_asc(bool enabled);

    // The self-calibration's initial and standard period in hours (multiples of 4; in single-shot
    // mode counted in shots of an assumed 5 minutes: sensors::scd41_asc_periods). SCD41 only, only
    // while idle. Kept in its RAM like the temperature offset: set again at every start.
    SensorResult<uint16_t> asc_initial_period_h();
    SensorResult<uint16_t> asc_standard_period_h();
    SensorResult<void> set_asc_initial_period_h(uint16_t hours);
    SensorResult<void> set_asc_standard_period_h(uint16_t hours);

    // The temperature offset the SCD41 subtracts from its temperature output (and so changes its
    // humidity output); it does not affect CO2 (datasheet section 3.7). Only while idle. Kept in
    // its RAM, so lost at power-off: this driver never calls persist_settings (2000 EEPROM writes).
    // Clamped to 0..kMaxTemperatureOffsetMc.
    SensorResult<int32_t> temperature_offset_mc();
    SensorResult<void> set_temperature_offset(int32_t offset_mc);

    // Pressure compensation for the next measurements. Clamped to the range the sensor accepts.
    SensorResult<void> set_ambient_pressure(int32_t pressure_milli_pa);

    // Periodic measurement: a new value every 5 s (about 15 mA), or every 30 s in the low-power
    // variant (about 3 mA). Read with data_ready() and read_measurement(); left with
    // stop_periodic_measurement(). While it runs, the sensor takes only those commands and
    // set_ambient_pressure().
    SensorResult<void> start_periodic_measurement();
    SensorResult<void> start_low_power_periodic_measurement();

    // Single shot: start_single_shot(), wait kSingleShotMs (without blocking), then
    // data_ready() and read_measurement().
    SensorResult<void> start_single_shot();
    SensorResult<bool> data_ready();
    SensorResult<Scd41Reading> read_measurement();

    // Datasheet conversions, rounded to the nearest milli-unit.
    static int32_t temperature_mc(uint16_t raw);     // -45 + 175 * raw / 65535
    static int32_t humidity_mpercent(uint16_t raw);  // 100 * raw / 65535
    static int32_t offset_mc(uint16_t raw);          // 175 * raw / 65535
    static uint16_t offset_word(int32_t offset_mc);  // offset * 65535 / 175

private:
    SensorResult<void> command(uint16_t cmd);
    SensorResult<void> command_with_arg(uint16_t cmd, uint16_t arg);
    template <std::size_t N>
    SensorResult<void> read_words(uint16_t cmd, std::array<uint16_t, N> &words);
    SensorResult<uint16_t> read_word(uint16_t cmd);
    SensorResult<void> write_word(uint16_t cmd, uint16_t arg);  // then waits kCommandMs

    I2cBus &bus_;
    DelayMs delay_ms_;
};

}  // namespace sensors
