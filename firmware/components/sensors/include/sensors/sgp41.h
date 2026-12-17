// Sensirion SGP41 VOC and NOx sensor. Pure logic on top of I2cBus, tested on the PC.
//
// Delivers raw signals; GasIndex (gas_index.h) turns them into the VOC and NOx index. Must be
// read once a second without gaps, each time with the current humidity and temperature for
// compensation. After power-up it needs conditioning: for about 9 s, the conditioning
// command instead of the measurement (never longer, the datasheet warns it can damage the
// sensor). As with the SHT45, each command and its read are separate calls; the caller waits
// kCommandMs in between. Commands, arguments and waits from Sensirion's embedded-i2c-sgp41
// driver.
#pragma once

#include <atomic>
#include <cstdint>
#include <optional>

#include "sensors/i2c_bus.h"
#include "sensors/sensor_error.h"

namespace sensors {

// ESP-IDF can still schedule the sensor task during a normal restart.
// Publish shutdown before inspecting the timer. The task checks again after
// arming, so either it sees shutdown or the handler sees an armed timer.
// Lives across sensor rail cycles and is cleared only by a new boot.
class HeaterShutdown {
public:
    template <typename TimerActive> bool begin(TimerActive timer_active)
    {
        requested_.store(true);
        return timer_active();
    }

    bool requested() const { return requested_.load(); }

private:
    std::atomic<bool> requested_{false};
};

// Nine one-second conditioning intervals leave one interval for transition
// before the maker's 10 s ceiling. Allow half of that interval for the
// timer interrupt and rail discharge. Never count a backlog of delayed ticks as seconds.
struct Conditioning {
    static constexpr int64_t kIntervalUs = 1'000'000;
    static constexpr int64_t kMeasureUs = 9'000'000;
    static constexpr int64_t kCutoffUs = 9'500'000;
    int64_t start_us = -1;
    bool measuring = false;
    bool failed = false;
    // Absolute deadline for the next raw command, including retries.
    int64_t next_raw_us = 0;

    int64_t raw_target_us() const { return measuring ? next_raw_us : start_us + kMeasureUs; }

    // Preserve the one-second grid through ordinary RTOS rounding. After a
    // stall discard the old phase instead of replaying overdue commands.
    // On the first reading call only after validating the response and
    // disarming the cutoff. Subsequent failed attempts also consume a slot.
    void raw_attempted(int64_t written_us, int64_t tick_us)
    {
        if (!measuring || written_us > next_raw_us + tick_us) {
            next_raw_us = written_us;
        }
        next_raw_us += kIntervalUs;
        measuring = true;
    }

    // Include delays through index processing, even if the bus read was
    // on time. The RTC sample timestamp remains the time of acquisition.
    void account_for_processing(int64_t finished_us, int64_t conversion_us, int64_t tick_us)
    {
        const int64_t equivalent_write = finished_us - conversion_us - tick_us;
        if (equivalent_write + kIntervalUs > next_raw_us + tick_us) {
            next_raw_us = equivalent_write + kIntervalUs;
        }
    }

    // A failed attempt can leave the emergency timer armed. Do not drive
    // clocks on the shared supply until shutdown or transition is confirmed.
    bool allows_microphone(bool gas_enabled, bool timer_active, bool cutoff) const
    {
        return !cutoff && !timer_active && (!gas_enabled || measuring || failed);
    }

    // Only a never-seen device that exhausted normal recovery needs an
    // in-place retry. An outstanding heater deadline always takes priority.
    bool can_reprobe(bool missing, bool timer_active, bool cutoff) const
    {
        return failed && missing && !timer_active && !cutoff;
    }

    // Wake in time for compensation before each command, starting with
    // the transition. A past target means one immediate pass.
    std::optional<int64_t> raw_wake_us(int64_t now, int64_t preparation_us) const
    {
        if (failed || start_us < 0) {
            return std::nullopt;
        }
        const int64_t wake = raw_target_us() - preparation_us;
        if (wake - now > kIntervalUs) {
            return std::nullopt;
        }
        return wake;
    }

    enum class Step { Start, Condition, Measure, Abort };
    Step next(int64_t now) const
    {
        if (failed) {
            return Step::Abort;
        }
        if (measuring) {
            return Step::Measure;
        }
        if (start_us < 0) {
            return Step::Start;
        }
        if (now - start_us >= kCutoffUs) {
            return Step::Abort;
        }
        // An early ninth tick waits the remaining fraction of a second
        // before switching to raw measurements.
        return now - start_us >= kMeasureUs - 500'000 ? Step::Measure : Step::Condition;
    }
};

struct Sgp41Raw {
    uint16_t voc;
    uint16_t nox;
};

class Sgp41 {
public:
    static constexpr uint8_t kAddress = 0x59;

    static constexpr uint16_t kCmdConditioning = 0x2612;
    static constexpr uint16_t kCmdMeasureRaw = 0x2619;
    static constexpr uint16_t kCmdGetSerialNumber = 0x3682;
    static constexpr uint16_t kCmdTurnHeaterOff = 0x3615;

    static constexpr uint32_t kCommandMs = 50;  // conditioning and measurement
    static constexpr uint32_t kSerialMs = 1;
    static constexpr uint32_t kHeaterOffMs = 1;

    // Compensation values when no humidity/temperature reading is available: 50 %RH, 25 C.
    static constexpr uint16_t kDefaultHumidityTicks = 0x8000;
    static constexpr uint16_t kDefaultTemperatureTicks = 0x6666;

    // The default pair disables compensation even if a live reading rounded to it.
    enum class Compensation { Live, DefaultPair, MissingHumidity };
    static constexpr Compensation compensation(uint16_t rh, uint16_t t, bool missing_humidity)
    {
        if (rh != kDefaultHumidityTicks || t != kDefaultTemperatureTicks) {
            return Compensation::Live;
        }
        return missing_humidity ? Compensation::MissingHumidity : Compensation::DefaultPair;
    }

    explicit Sgp41(I2cBus &bus) : bus_(bus) {}

    // Compensation arguments: the inverse of the SHT4x conversion formulas, clamped.
    static uint16_t humidity_ticks(int32_t humidity_mpercent);   // 0..100 % -> 0..65535
    static uint16_t temperature_ticks(int32_t temperature_mc);   // -45..130 C -> 0..65535

    // Conditioning (before the deadline): start_conditioning(), wait kCommandMs, read_conditioning().
    SensorResult<void> start_conditioning(uint16_t humidity_ticks, uint16_t temperature_ticks);
    SensorResult<uint16_t> read_conditioning();  // raw VOC signal, not used for the index

    // Measurement: start_measurement(), wait kCommandMs, read_measurement().
    SensorResult<void> start_measurement(uint16_t humidity_ticks, uint16_t temperature_ticks);
    SensorResult<Sgp41Raw> read_measurement();

    // Switches the heater off and leaves the sensor idle (about 34 uA), until the next conditioning
    // or measurement. Wait kHeaterOffMs before the next command. Used when the SGP41 is switched
    // off in the settings: the heater stays on after a measurement, also across an ESP32 reset.
    SensorResult<void> turn_heater_off();

    // Serial number: request_serial(), wait kSerialMs, read_serial().
    SensorResult<void> request_serial();
    SensorResult<uint64_t> read_serial();  // 48 bits

private:
    SensorResult<void> command_with_args(uint16_t cmd, uint16_t humidity_ticks, uint16_t temperature_ticks);

    I2cBus &bus_;
};

}  // namespace sensors
