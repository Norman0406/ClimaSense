// What the sensor task hands over for publishing: the readings since the last snapshot, condensed.
// Pure, tested on the PC. The sensor task adds every reading; the app task takes a snapshot once
// per publish interval, which starts the next window (docs/firmware/architecture.md, "Handover").
#pragma once

#include <cstdint>
#include <optional>

#include "sensors/recovery.h"
#include "sensors/veml6031.h"

namespace sensors {

// Integer mean, rounded half away from zero.
class Mean {
public:
    void add(int32_t value)
    {
        sum_ += value;
        ++count_;
    }
    std::optional<int32_t> value() const
    {
        if (count_ == 0) {
            return std::nullopt;
        }
        const int64_t half = count_ / 2;
        const int64_t rounded = sum_ >= 0 ? (sum_ + half) / count_ : (sum_ - half) / count_;
        return static_cast<int32_t>(rounded);
    }
    uint32_t count() const { return count_; }

private:
    int64_t sum_ = 0;
    uint32_t count_ = 0;
};

// Each sensor's state (SensorHealth::state() in sensors/recovery.h), all Retrying while the bus
// cannot be opened. Filled by the sensor task when the snapshot is taken, not by SnapshotBuilder;
// all Unknown where the sensor task does not run (an unknown board). The light sensor and the
// microphone are empty on a board without them (board::parts()), and are then left out of the state
// message.
struct SensorStatus {
    SensorState sht45 = SensorState::Unknown;
    SensorState scd41 = SensorState::Unknown;
    SensorState sgp41 = SensorState::Unknown;
    SensorState bmp580 = SensorState::Unknown;
    std::optional<SensorState> veml6031;
    std::optional<SensorState> ics43434;
    friend constexpr bool operator==(const SensorStatus &, const SensorStatus &) = default;
};

// Fields are empty when there is nothing to report: no reading in the window, a CO2 value too old,
// or a gas index still in its start-up blackout. A consumer leaves them out instead of sending 0.
// The second group is for diagnostics: the other sensors' own temperatures show how the board
// warms the room's sensor, the raw SGP41 signals keep what the adaptive gas indices throw away.
struct SensorSnapshot {
    std::optional<int32_t> temperature_mc;     // mean, SHT45
    std::optional<int32_t> humidity_mpercent;  // mean, SHT45
    std::optional<int32_t> pressure_milli_pa;  // mean, BMP580
    std::optional<uint16_t> co2_ppm;           // latest SCD41 single shot
    std::optional<uint32_t> co2_age_s;         // its age: the only value older than the window
    std::optional<int32_t> voc_index;          // latest in the window
    std::optional<int32_t> nox_index;          // latest in the window

    std::optional<int32_t> scd41_temperature_mc;     // with the CO2 value, same age
    std::optional<int32_t> scd41_humidity_mpercent;  // with the CO2 value, same age
    std::optional<int32_t> bmp580_temperature_mc;    // mean, the BMP580's die
    std::optional<int32_t> chip_temperature_mc;      // mean, the ESP32-C6's own sensor
    std::optional<uint16_t> voc_raw;                 // latest SGP41 raw signal in the window
    std::optional<uint16_t> nox_raw;                 // also during the index start-up
    uint32_t sht45_samples = 0;                      // readings averaged in the window
    uint32_t bmp580_samples = 0;

    // Revision 2.0 (written, not run on a board): the light sensor's mean over the window
    // (sensors/veml6031.h, LightMean) and the microphone's levels over the window (sensors/sound_level.h).
    std::optional<uint32_t> illuminance_mlx;  // milli-lux
    std::optional<uint32_t> ir_mcounts;       // IR, milli-counts at x1 / 100 ms / whole photodiode
    std::optional<uint32_t> ir_ratio_milli;   // IR / visible, thousandths
    uint32_t veml6031_samples = 0;            // readings with a valid visible channel
    std::optional<int32_t> sound_leq_mdb;     // LAeq, milli-dB(A)
    std::optional<int32_t> sound_max_mdb;     // highest 125 ms LAeq, milli-dB(A)
    SensorStatus status;                             // at the time of the snapshot
};

class SnapshotBuilder {
public:
    // A CO2 value older than this is not reported: two shots missed in a row. The sensor task sets
    // it to suit the SCD41's mode and interval (sensors::co2_max_age_s); this is the value for
    // shots every 5 minutes, until it does.
    static constexpr uint32_t kCo2MaxAgeS = 11 * 60;

    void set_co2_max_age(uint32_t seconds) { co2_max_age_s_ = seconds; }

    void add_temperature_humidity(int32_t temperature_mc, int32_t humidity_mpercent)
    {
        temperature_.add(temperature_mc);
        humidity_.add(humidity_mpercent);
    }
    void add_pressure(int32_t pressure_milli_pa, int32_t temperature_mc)
    {
        pressure_.add(pressure_milli_pa);
        bmp580_temperature_.add(temperature_mc);
    }
    void add_chip_temperature(int32_t temperature_mc) { chip_temperature_.add(temperature_mc); }
    // One light sensor reading (a saturated channel is empty and left out).
    void add_light(const LightSample &sample) { light_.add(sample); }
    // The SCD41's reading: CO2 and its own temperature and humidity.
    void set_co2(uint16_t ppm, int32_t temperature_mc, int32_t humidity_mpercent, uint32_t now_s)
    {
        co2_ = ppm;
        scd41_temperature_mc_ = temperature_mc;
        scd41_humidity_mpercent_ = humidity_mpercent;
        co2_time_s_ = now_s;
    }
    // Every SGP41 measurement, from the first one after conditioning.
    void set_gas_raw(uint16_t voc, uint16_t nox)
    {
        voc_raw_ = voc;
        nox_raw_ = nox;
    }
    // Index 0 means "still starting" and is not reported.
    void set_gas_index(int32_t voc, int32_t nox)
    {
        voc_ = voc > 0 ? std::optional<int32_t>(voc) : std::nullopt;
        nox_ = nox > 0 ? std::optional<int32_t>(nox) : std::nullopt;
    }

    // The window's values; starts the next window. CO2 carries over between windows (it comes on
    // its own schedule), the rest does not.
    SensorSnapshot take(uint32_t now_s)
    {
        SensorSnapshot s;
        s.temperature_mc = temperature_.value();
        s.humidity_mpercent = humidity_.value();
        s.pressure_milli_pa = pressure_.value();
        s.bmp580_temperature_mc = bmp580_temperature_.value();
        s.chip_temperature_mc = chip_temperature_.value();
        s.sht45_samples = temperature_.count();
        s.bmp580_samples = pressure_.count();
        if (co2_ && now_s - co2_time_s_ <= co2_max_age_s_) {
            s.co2_ppm = co2_;
            s.co2_age_s = now_s - co2_time_s_;
            s.scd41_temperature_mc = scd41_temperature_mc_;
            s.scd41_humidity_mpercent = scd41_humidity_mpercent_;
        }
        s.illuminance_mlx = light_.illuminance_mlx();
        s.ir_mcounts = light_.ir_mcounts();
        s.ir_ratio_milli = light_.ir_ratio_milli();
        s.veml6031_samples = light_.count();
        s.voc_index = voc_;
        s.nox_index = nox_;
        s.voc_raw = voc_raw_;
        s.nox_raw = nox_raw_;

        temperature_ = {};
        humidity_ = {};
        pressure_ = {};
        bmp580_temperature_ = {};
        chip_temperature_ = {};
        light_ = {};
        voc_.reset();
        nox_.reset();
        voc_raw_.reset();
        nox_raw_.reset();
        return s;
    }

private:
    uint32_t co2_max_age_s_ = kCo2MaxAgeS;
    Mean temperature_;
    Mean humidity_;
    Mean pressure_;
    Mean bmp580_temperature_;
    Mean chip_temperature_;
    LightMean light_;
    std::optional<uint16_t> co2_;
    int32_t scd41_temperature_mc_ = 0;
    int32_t scd41_humidity_mpercent_ = 0;
    uint32_t co2_time_s_ = 0;
    std::optional<int32_t> voc_;
    std::optional<int32_t> nox_;
    std::optional<uint16_t> voc_raw_;
    std::optional<uint16_t> nox_raw_;
};

}  // namespace sensors
