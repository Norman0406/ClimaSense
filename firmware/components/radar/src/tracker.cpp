#include "radar/tracker.h"

namespace radar {

const char *to_string(State state)
{
    switch (state) {
    case State::Searching:   return "searching";
    case State::NotFound:    return "not_found";
    case State::Ok:          return "ok";
    case State::Calibrating: return "calibrating";
    case State::Silent:      return "silent";
    case State::NoSupply:    return "no_supply";
    }
    return "searching";
}

void Tracker::feed(const Report &report, int64_t now_ms)
{
    if (module_ == Module::None) {
        in_a_row_ = report.module == candidate_ ? in_a_row_ + 1 : 1;
        candidate_ = report.module;
        if (in_a_row_ < kReportsToKnow) {
            return;
        }
        module_ = candidate_;
    }
    if (report.module != module_ || !supply_) {
        return;
    }
    last_ = report;
    last_ms_ = now_ms;
    ++reports_;
}

void Tracker::set_supply(bool on)
{
    supply_ = on;
    if (!on) {
        last_.reset();
    }
}

Reading Tracker::reading(int64_t now_ms, bool searching) const
{
    Reading r;
    r.module = module_;
    r.reports = reports_;
    if (module_ == Module::None) {
        r.state = searching ? State::Searching : State::NotFound;
    } else if (!supply_) {
        r.state = State::NoSupply;
    } else if (!last_ || now_ms - last_ms_ >= kStaleMs) {
        r.state = State::Silent;
    } else if (!last_->presence) {
        r.state = State::Calibrating;
    } else {
        r.state = State::Ok;
        r.report = *last_;
    }
    return r;
}

Search::Step Search::tick(int64_t now_ms, bool sensor_rail_on, Module found)
{
    if (phase_ == Phase::Done) {
        return Step::None;
    }
    if (found != Module::None) {
        const bool own_supply = phase_ == Phase::FiveVolt;
        phase_ = Phase::Done;
        return own_supply && found == Module::Ld2410s ? Step::SupplyOff : Step::None;
    }
    if (phase_ == Phase::SensorSupply) {
        if (!sensor_rail_on) {
            since_ms_.reset();  // a rail cycle: the module starts again
            return Step::None;
        }
        if (!since_ms_) {
            since_ms_ = now_ms;
        }
        if (now_ms - *since_ms_ < kSensorSupplyMs) {
            return Step::None;
        }
        phase_ = Phase::FiveVolt;
        since_ms_ = now_ms;
        return Step::SupplyOn;
    }
    if (now_ms - *since_ms_ < kFiveVoltMs) {
        return Step::None;
    }
    phase_ = Phase::Done;
    return Step::SupplyOff;
}

}  // namespace radar
