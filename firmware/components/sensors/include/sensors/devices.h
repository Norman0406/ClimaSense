// The devices on the sensor bus and the bus parameters they dictate. Pure, no ESP-IDF dependencies.
#pragma once

#include <array>
#include <cstdint>

namespace sensors {

struct DeviceInfo {
    const char *name;
    uint8_t address;  // 7-bit
};

inline constexpr DeviceInfo kSht45{"SHT45", 0x44};
inline constexpr DeviceInfo kBmp58x{"BMP58x", 0x47};  // 0x47 because the board ties SDO high
inline constexpr DeviceInfo kSgp41{"SGP41", 0x59};
inline constexpr DeviceInfo kScd41{"SCD41", 0x62};
inline constexpr DeviceInfo kVeml6031{"VEML6031", 0x29};  // revision 2.0: VEML6031X00, the 0x29 variant

inline constexpr std::array kSensorBusDevices{kSht45, kBmp58x, kSgp41, kScd41};
// Revision 2.0 adds the light sensor (board::parts()).
inline constexpr std::array kSensorBusDevicesWithLight{kVeml6031, kSht45, kBmp58x, kSgp41, kScd41};

// Rev 2 has 2.2 kOhm pulls and a BMP581 with a 100 kHz minimum. The C6 filter
// and divider reduce the requested rate. SCD4x datasheet v1.7 allows 400 kHz.
inline constexpr uint32_t kRev1SensorBusHz = 100'000;
inline constexpr uint32_t kRev2SensorBusHz = 275'000;

constexpr uint32_t sensor_bus_hz(bool low_power)
{
    return low_power ? kRev1SensorBusHz : kRev2SensorBusHz;
}

// Keep the full rail settling interval before the first address, including after recovery.
inline constexpr uint32_t kPowerUpMs = 1000;

}  // namespace sensors
