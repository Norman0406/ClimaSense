// Which radar module is fitted and what it says. Pure, tested on the PC.
#pragma once

#include <cstdint>
#include <optional>

#include "radar/protocol.h"

namespace radar {

enum class State : uint8_t {
    Searching,    // no module found yet
    NotFound,     // none reported; looked for again only while the 5 V is switched on by command
    Ok,           // reporting
    Calibrating,  // the LD2412 measures its background: no presence meanwhile
    Silent,       // no report for kStaleMs although its supply is on
    NoSupply,     // its supply is switched off
};

// "searching", "not_found", "ok", "calibrating", "silent", "no_supply".
const char *to_string(State state);

struct Reading {
    Module module = Module::None;
    State state = State::Searching;
    Report report{};           // empty unless state is Ok
    uint32_t reports = 0;      // since start
    std::optional<bool> bluetooth_off;  // LD2412: whether it accepted switching its Bluetooth off
};

// Takes the module for known after three reports in a row, so that noise does not make one up. The
// short report of the LD2410S has only two fixed bytes.
class Tracker {
public:
    static constexpr int kReportsToKnow = 3;
    // The LD2410S can be set to one report every 2 s.
    static constexpr int64_t kStaleMs = 10'000;

    void feed(const Report &report, int64_t now_ms);
    // Whether the known module's supply is on. A reading does not outlive it.
    void set_supply(bool on);
    Module module() const { return module_; }
    Reading reading(int64_t now_ms, bool searching) const;

private:
    Module module_ = Module::None;
    Module candidate_ = Module::None;
    int in_a_row_ = 0;
    bool supply_ = true;
    std::optional<Report> last_;
    int64_t last_ms_ = 0;
    uint32_t reports_ = 0;
};

// The search at the start. The LD2410S runs from the sensor supply, so it is listened for first, with
// the 5 V off; only if nothing reports is the LD2412's 5 V switched on, and off again if that does
// not help either. The search does not have to know which module reported to be harmless: nothing is
// sent during it.
class Search {
public:
    static constexpr int64_t kSensorSupplyMs = 8'000;  // three reports at one every 2 s, and the module's start
    static constexpr int64_t kFiveVoltMs = 5'000;

    enum class Step : uint8_t { None, SupplyOn, SupplyOff };
    Step tick(int64_t now_ms, bool sensor_rail_on, Module found);
    // Instead of tick() while the 5 V are paused (board::pause_radar_supply): the step starts anew afterwards.
    void wait(int64_t now_ms)
    {
        if (since_ms_) {
            since_ms_ = now_ms;
        }
    }
    // The 5 V could not be switched on: nothing more to try.
    void give_up() { phase_ = Phase::Done; }
    bool searching() const { return phase_ != Phase::Done; }

private:
    enum class Phase : uint8_t { SensorSupply, FiveVolt, Done } phase_ = Phase::SensorSupply;
    std::optional<int64_t> since_ms_;
};

}  // namespace radar
