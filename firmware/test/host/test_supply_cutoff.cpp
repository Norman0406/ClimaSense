// What switches supplies off for good on revision 2.0, and what brings them back.
#include <gtest/gtest.h>

#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <optional>
#include <utility>

#include "board/cut_ramp.h"
#include "board/input_current.h"
#include "board/sensor_latch.h"
#include "board/start_guard.h"
#include "sensors/gas_watch.h"
#include "sensors/recovery.h"

using board::decode_sensor_latch;
using board::SensorLatch;
using board::StartGuard;
using sensors::GasWatch;
using Action = GasWatch::Action;

namespace {

// Feeds `count` seconds of the same answer; returns the first action asked for, with the seconds it took.
struct Outcome {
    Action action = Action::None;
    uint32_t seconds = 0;
};

Outcome run(GasWatch &watch, uint32_t &now_s, bool answers, uint32_t count)
{
    for (uint32_t i = 1; i <= count; ++i) {
        if (const auto action = watch.feed(answers, now_s++); action != Action::None) {
            return {action, i};
        }
    }
    return {};
}

}  // namespace

TEST(SensorLatch, OnlyAnEmptyRecordLetsTheSupplyOn)
{
    EXPECT_EQ(decode_sensor_latch(true, 0), SensorLatch::None);
    EXPECT_EQ(decode_sensor_latch(true, 1), SensorLatch::GasSilent);
    EXPECT_EQ(decode_sensor_latch(true, 2), SensorLatch::AllSilent);
    EXPECT_EQ(decode_sensor_latch(true, 200), SensorLatch::Unreadable);  // a newer firmware's reason
    EXPECT_EQ(decode_sensor_latch(false, 0), SensorLatch::Unreadable);
    EXPECT_TRUE(board::to_string(SensorLatch::None).empty());
    EXPECT_TRUE(board::explain(SensorLatch::None).empty());
    for (const auto latch : {SensorLatch::GasSilent, SensorLatch::AllSilent, SensorLatch::Unreadable}) {
        EXPECT_FALSE(board::to_string(latch).empty());
        EXPECT_FALSE(board::explain(latch).empty());
    }
}

TEST(GasWatch, ADeadSensorCostsOneCycleThenTheSupply)
{
    GasWatch watch;
    uint32_t now = 0;
    EXPECT_EQ(run(watch, now, true, 100).action, Action::None);
    const auto first = run(watch, now, false, 60);
    EXPECT_EQ(first.action, Action::Cycle);
    EXPECT_EQ(first.seconds, 10u);
    EXPECT_TRUE(watch.silent());
    EXPECT_TRUE(watch.overdue());
    watch.cycled();
    EXPECT_TRUE(watch.silent());  // not heard since the cycle
    EXPECT_FALSE(watch.overdue());
    const auto second = run(watch, now, false, 60);
    EXPECT_EQ(second.action, Action::Latch);
    EXPECT_EQ(second.seconds, 5u);
}

TEST(GasWatch, TheOrdinaryRecoveryAddsNoSecondCycle)
{
    GasWatch watch;
    sensors::RailRecovery recovery;
    sensors::SensorHealth health(sensors::RailRecovery::kStuckReadings);
    health.ok();
    uint32_t cycles = 0;
    // The order of the sensor task: the watch first, then the recovery.
    for (uint32_t now = 0; now < 60; ++now) {
        health.failed();
        const auto action = watch.feed(false, now);
        if (action == Action::Latch) {
            EXPECT_EQ(cycles, 1u);
            EXPECT_EQ(now, 14u);
            return;
        }
        if (action == Action::Cycle) {
            recovery.cycled(now);
        } else if (!recovery.due(now, health.stuck(), false)) {
            continue;
        }
        ++cycles;
        watch.cycled();
        health.rail_cycled();
    }
    FAIL() << "never latched";
}

TEST(GasWatch, NeverSeenSinceStartIsTheSame)
{
    GasWatch watch;
    uint32_t now = 0;
    EXPECT_EQ(run(watch, now, false, 60).action, Action::Cycle);
    watch.cycled();
    EXPECT_EQ(run(watch, now, false, 60).action, Action::Latch);
}

TEST(GasWatch, ShortPausesNeverAct)
{
    GasWatch watch;
    uint32_t now = 0;
    for (int i = 0; i < 1000; ++i) {
        EXPECT_EQ(run(watch, now, false, 9).action, Action::None);
        EXPECT_EQ(run(watch, now, true, 1).action, Action::None);
        EXPECT_FALSE(watch.silent());
    }
}

TEST(GasWatch, ASensorThatOnlyHungKeepsItsSupply)
{
    GasWatch watch;
    uint32_t now = 0;
    // Once an hour, for a day: each time one cycle brings it back.
    for (int i = 0; i < 24; ++i) {
        EXPECT_EQ(run(watch, now, false, 60).action, Action::Cycle);
        watch.cycled();
        EXPECT_EQ(run(watch, now, false, 4).action, Action::None);
        EXPECT_EQ(run(watch, now, true, 3600).action, Action::None);
    }
}

TEST(GasWatch, SilentAgainWithinTenMinutesOfACycleLatches)
{
    GasWatch watch;
    uint32_t now = 0;
    run(watch, now, false, 10);
    watch.cycled();
    EXPECT_EQ(run(watch, now, true, 599).action, Action::None);
    const auto again = run(watch, now, false, 60);
    EXPECT_EQ(again.action, Action::Latch);
    EXPECT_EQ(again.seconds, 10u);  // it has answered since the cycle, so a short pause is allowed again
}

TEST(GasWatch, SomebodyElsesCycleCountsOnlyIfItWasSilent)
{
    GasWatch watch;
    uint32_t now = 0;
    run(watch, now, true, 5);
    watch.cycled();  // another sensor's recovery
    EXPECT_EQ(run(watch, now, false, 60).action, Action::Cycle);

    GasWatch silent;
    run(silent, now, false, 3);
    silent.cycled();
    const auto latch = run(silent, now, false, 60);
    EXPECT_EQ(latch.action, Action::Latch);
    EXPECT_EQ(latch.seconds, 5u);
}

TEST(GasWatch, KeepsAskingWhileNobodyActs)
{
    GasWatch watch;
    uint32_t now = 0;
    run(watch, now, false, 10);
    EXPECT_EQ(watch.feed(false, now), Action::Cycle);
    EXPECT_EQ(watch.feed(false, now), Action::Cycle);
}

TEST(StartGuard, AWeakSupplyIsTriedEverMoreRarelyAndForever)
{
    uint8_t stored = 0;
    unsigned writes = 0;
    uint32_t waited = 0;
    const uint32_t expected[] = {0, 0, 0, 30, 120, 600, 600, 600};
    for (const uint32_t delay : expected) {
        const StartGuard guard(stored, true);
        EXPECT_EQ(guard.delay_s(), delay);
        waited += guard.delay_s();
        writes += guard.started() != stored;
        stored = guard.started();  // and then the supply collapses
    }
    EXPECT_EQ(waited, 1950u);
    for (int i = 0; i < 1000; ++i) {
        const StartGuard guard(stored, true);
        EXPECT_EQ(guard.delay_s(), 600u);  // never locked for good
        writes += guard.started() != stored;
        stored = guard.started();
    }
    EXPECT_EQ(writes, StartGuard::kMaxCount);  // flash is not worn by the loop
}

TEST(StartGuard, ThreeShortMainsInterruptionsStartAtOnce)
{
    uint8_t stored = 0;
    for (int i = 0; i < 3; ++i) {
        const StartGuard guard(stored, true);
        EXPECT_EQ(guard.delay_s(), 0u);
        stored = guard.started();
    }
}

TEST(StartGuard, ADeliberateRestartNeitherCountsNorWaits)
{
    for (uint8_t stored = 0; stored <= StartGuard::kMaxCount; ++stored) {
        const StartGuard guard(stored, false);
        EXPECT_EQ(guard.delay_s(), 0u);
        EXPECT_EQ(guard.started(), stored);  // the count stays until a start has worked
        EXPECT_EQ(guard.before(), stored);
    }
}

TEST(StartGuard, ADamagedCountIsTakenAsTheLongestWait)
{
    const StartGuard guard(200, true);
    EXPECT_EQ(guard.delay_s(), 600u);
    EXPECT_EQ(guard.started(), StartGuard::kMaxCount);
}

// --- The input current per message (board/input_current.h) ---

TEST(InputStats, LowestMeanAndHighestOfAnInterval)
{
    board::InputStats stats;
    EXPECT_FALSE(stats.take());  // no reading is not 0 mA
    for (int i = 0; i < 999; ++i) {
        stats.add({200, 200, 200});
    }
    stats.add({190, 1200, 1300});  // one frame with a spike
    const auto first = stats.take();
    ASSERT_TRUE(first);
    EXPECT_EQ(first->min_ma, 190u);
    EXPECT_EQ(first->avg_ma, 201u);
    EXPECT_EQ(first->max_ma, 1300u);

    // The next interval knows nothing of it.
    stats.add({280, 300, 310});
    stats.add({90, 100, 120});
    const auto second = stats.take();
    ASSERT_TRUE(second);
    EXPECT_EQ(second->min_ma, 90u);
    EXPECT_EQ(second->avg_ma, 200u);
    EXPECT_EQ(second->max_ma, 310u);
    EXPECT_FALSE(stats.take());

    stats.add({0, 0, 0});
    const auto zero = stats.take();
    ASSERT_TRUE(zero);
    EXPECT_EQ(zero->max_ma, 0u);
}

// --- The input current and its cut-off (board/input_current.h) ---

namespace {

using board::CutOffRecord;
using board::CutReason;
using board::CutState;
using board::InputWatch;
using board::OverLimit;

// Feeds a constant voltage every 10 ms for `seconds`; returns the last mean and how many there were.
struct Means {
    std::optional<uint32_t> last;
    int count = 0;
};

Means feed(InputWatch &watch, int64_t &now_us, std::optional<int> mv, int seconds)
{
    Means means;
    for (int i = 0; i < seconds * 100; ++i) {
        now_us += 10'000;
        if (const auto mean = watch.feed(mv, now_us)) {
            means.last = mean;
            ++means.count;
        }
    }
    return means;
}

}  // namespace

TEST(InputCurrent, ThreeTenthsOfAVoltPerAmpere)
{
    EXPECT_EQ(board::input_ma(300), 1000u);
    EXPECT_EQ(board::input_ma(330), 1100u);
    EXPECT_EQ(board::input_ma(0), 0u);
    EXPECT_EQ(board::input_ma(-4), 0u);
}

// IO2 with a pull-up of `pull` ohms and `series` ohms from the pin through R22 and R42 to ground; `load_a` is
// the board's current. The ADC reads at most 1.3 V and is off by `error` mV in both readings, either way.
board::InputPath path_with(double pull, double supply, double series, double load_a, int error)
{
    const auto adc = [](double volts) { return static_cast<int>(std::min(volts, 1.3) * 1000); };
    const double base = 0.300 * load_a;
    const double pulled = base + (supply - base) * series / (series + pull);
    return board::input_path(adc(base) - error, adc(pulled) + error);
}

TEST(InputPath, ASoundPathPassesAtEveryCorner)
{
    for (const double pull : {20e3, 30e3, 45e3, 80e3, 100e3}) {
        for (const double supply : {3.0, 3.3, 3.6}) {
            for (const double load : {0.0, 0.1, 0.3}) {
                for (const int error : {-12, 0, 12}) {
                    EXPECT_EQ(path_with(pull, supply, 6350.0, load, error), board::InputPath::Ok)
                        << pull << " " << supply << " " << load << " " << error;
                }
            }
        }
    }
}

TEST(InputPath, AnOpenOrShortedPathIsAFault)
{
    for (const double pull : {20e3, 45e3, 100e3}) {
        for (const int error : {-12, 0, 12}) {
            EXPECT_EQ(path_with(pull, 3.3, 1e9, 0.0, error), board::InputPath::Open);
            EXPECT_EQ(path_with(pull, 3.3, 1.0, 0.0, error), board::InputPath::Shorted);
        }
    }
    EXPECT_TRUE(board::faulty(board::InputPath::Open));
    EXPECT_TRUE(board::faulty(board::InputPath::Shorted));
    EXPECT_FALSE(board::faulty(board::InputPath::Ok));
    EXPECT_FALSE(board::faulty(board::InputPath::Unchecked));  // the readings may still be right
    EXPECT_EQ(board::to_string(board::InputPath::Shorted), "shorted");
}

TEST(InputCurrent, NoMeanBeforeTenSeconds)
{
    InputWatch watch;
    int64_t now = 0;
    EXPECT_EQ(feed(watch, now, 400, 9).count, 0);
    const Means after = feed(watch, now, 400, 2);
    EXPECT_GE(after.count, 1);
    EXPECT_EQ(after.last, 1333u);
}

TEST(InputCurrent, ADisplayRefreshOnTopOfFullLoadStaysBelowTheLimit)
{
    // 811 mA all the time and 500 mA more for three of ten seconds, read with the highest gain and offset.
    InputWatch watch;
    int64_t now = 0;
    const auto mv = [](double amps) { return static_cast<int>(amps * 330.0 + 12.0); };
    for (int round = 0; round < 5; ++round) {
        for (const auto &[volts, seconds] : {std::pair{mv(0.811), 7}, std::pair{mv(1.311), 3}}) {
            const Means m = feed(watch, now, volts, seconds);
            if (m.last) {
                EXPECT_LE(*m.last, board::kDefaultInputLimitMa);
            }
        }
    }
}

TEST(InputCurrent, ALastingOverloadExceedsTheLimitWithinTenSeconds)
{
    InputWatch watch;
    int64_t now = 0;
    feed(watch, now, 90, 30);
    const Means m = feed(watch, now, 400, 11);
    ASSERT_TRUE(m.last);
    EXPECT_GT(*m.last, board::kDefaultInputLimitMa);
}

TEST(InputCurrent, FailedReadingsNeverMakeAMean)
{
    InputWatch watch;
    int64_t now = 0;
    EXPECT_EQ(feed(watch, now, std::nullopt, 30).count, 0);
    EXPECT_GE(feed(watch, now, 100, 12).count, 1);
    // Two seconds without a reading: ten new ones are needed.
    feed(watch, now, std::nullopt, 2);
    EXPECT_EQ(feed(watch, now, 100, 8).count, 0);
    EXPECT_GE(feed(watch, now, 100, 4).count, 1);
}

TEST(InputCurrent, AGapBreaksTheRow)
{
    InputWatch watch;
    int64_t now = 0;
    EXPECT_GE(feed(watch, now, 100, 12).count, 1);
    now += 5'000'000;
    EXPECT_EQ(feed(watch, now, 100, 8).count, 0);
}

TEST(CutOff, TheRecordSurvivesAsBytesAndRejectsOthers)
{
    const CutOffRecord cut = board::cut_off({}, CutReason::Limit, 1234, 1100, 1'800'000'000);
    CutOffRecord back;
    std::memcpy(&back, &cut, sizeof(back));
    EXPECT_TRUE(back.valid());
    EXPECT_TRUE(back.holds_loads());
    EXPECT_EQ(back.mean_ma, 1234);
    EXPECT_EQ(back.limit_ma, 1100);
    EXPECT_EQ(back.tries, 1);
    EXPECT_EQ(back.time_s, 1'800'000'000);
    back.version = 2;
    EXPECT_FALSE(back.valid());
    back.version = CutOffRecord::kVersion;
    back.state = static_cast<CutState>(9);
    EXPECT_FALSE(back.valid());
    EXPECT_FALSE(CutOffRecord{}.holds_loads());
}

TEST(CutOff, StaysOffAndIsPluggedInAgainLater)
{
    CutOffRecord r = board::cut_off({}, CutReason::Command, 250, 1100, 1'000'000);
    EXPECT_FALSE(board::release_at_start(r, true));  // not yet: U15 may have let go by itself
    EXPECT_FALSE(board::step_hold(r, 4, std::nullopt, true));
    EXPECT_TRUE(r.holds_loads());
    // Network time after 8 s: started at 1'000'612, 612 s after the cut-off.
    EXPECT_TRUE(board::step_hold(r, 8, 1'000'620, true));
    EXPECT_EQ(r.state, CutState::Released);
    EXPECT_EQ(r.held, 1);
}

TEST(CutOff, AUnitThatComesBackByItselfKeepsItsLoadsOff)
{
    CutOffRecord r = board::cut_off({}, CutReason::Limit, 1300, 1100, 1'000'000);
    EXPECT_TRUE(board::step_hold(r, 1, 1'000'002, true));  // network time: it was gone for a second
    EXPECT_EQ(r.failed, CutOffRecord::kCameBack);
    EXPECT_TRUE(r.holds_loads());
    for (uint32_t s = 2; s < CutOffRecord::kSettledS; ++s) {
        EXPECT_FALSE(board::step_hold(r, s, 1'000'001 + s, true)) << s;
    }
    EXPECT_TRUE(board::step_hold(r, 60, 1'000'061, true));
    EXPECT_EQ(r.state, CutState::Settled);
    EXPECT_EQ(r.held, 0);
    EXPECT_FALSE(board::step_hold(r, 5000, 1'005'001, true));
    EXPECT_FALSE(board::release_at_start(r, false));  // a restart by the firmware or a crash
    EXPECT_TRUE(board::release_at_start(r, true));    // the plug
    EXPECT_FALSE(r.holds_loads());
}

TEST(CutOff, AStartWithinAMomentShowsThatTheInputSwitchDidNotHold)
{
    CutOffRecord r = board::cut_off({}, CutReason::Limit, 1700, 1100, 0);
    EXPECT_TRUE(board::came_back_at_start(r));
    EXPECT_EQ(r.failed, CutOffRecord::kCameBack);
    EXPECT_TRUE(r.holds_loads());
    EXPECT_FALSE(board::came_back_at_start(r));
    r.failed = CutOffRecord::kStillRunning;
    EXPECT_FALSE(board::came_back_at_start(r));
    CutOffRecord history;
    EXPECT_FALSE(board::came_back_at_start(history));
}

namespace {

enum class Trip { None, Latched, Fast };

struct Corner {
    double load_a;
    double gain_ua;    // U15's current signal per ampere
    double driver_ohm;
    double c49_f;
    double threshold_v;  // the second one is twice as high
    double timer_us;
    double extra_us;  // what the instructions add to every pulse
};

// IO2 with C49, R22 to U15's ILM pin and R42 from there to ground. `on_us`: the pulse of each 20 us.
class InputSwitchModel {
public:
    explicit InputSwitchModel(const Corner &c) : c_(c), v_(c.load_a * c.gain_ua * 1e-6 * kR42) {}

    Trip period(double on_us)
    {
        const double idle = c_.load_a * c_.gain_ua * 1e-6 * kR42;
        const double pin = 1 / c_.driver_ohm;
        const double rest = 1 / (kR22 + kR42);
        const Trip high = run((3.35 * pin + idle * rest) / (pin + rest), c_.c49_f / (pin + rest) * 1e6, on_us);
        return high != Trip::None ? high : run(idle, c_.c49_f / rest * 1e6, board::kRampPeriodUs - on_us);
    }

private:
    static constexpr double kR22 = 4700;
    static constexpr double kR42 = 1650;

    Trip run(double target, double tau_us, double us)
    {
        constexpr int kSteps = 8;
        for (int i = 0; i < kSteps; ++i) {
            v_ = target + (v_ - target) * std::exp(-us / kSteps / tau_us);
            const double ilm = (v_ * kR42 + c_.load_a * c_.gain_ua * 1e-6 * kR42 * kR22) / (kR22 + kR42);
            above_us_ = ilm >= c_.threshold_v ? above_us_ + us / kSteps : 0;
            if (ilm >= 2 * c_.threshold_v) {
                return Trip::Fast;
            }
            if (above_us_ >= c_.timer_us) {
                return Trip::Latched;
            }
        }
        return Trip::None;
    }

    Corner c_;
    double v_;
    double above_us_ = 0;
};

Trip slowly(const Corner &corner)
{
    constexpr uint32_t kCyclesPerUs = 160;
    InputSwitchModel model(corner);
    for (uint32_t w = board::first_pulse(kCyclesPerUs); w < board::whole_period(kCyclesPerUs); w = board::next_pulse(w)) {
        if (const Trip trip = model.period(std::min<double>(board::kRampPeriodUs, w / 256.0 / kCyclesPerUs + corner.extra_us)); trip != Trip::None) {
            return trip;
        }
    }
    for (int i = 0; i < 1000; ++i) {
        if (const Trip trip = model.period(board::kRampPeriodUs); trip != Trip::None) {
            return trip;
        }
    }
    return Trip::None;
}

}  // namespace

TEST(CutOff, RaisedSlowlyTheInputSwitchLatchesAtAnyLoad)
{
    for (const double load : {0.0, 0.1, 0.5, 0.9, 1.1, 1.3, 1.5, 1.7, 1.9}) {
        for (const double gain : {165.0, 182.0, 200.0}) {
            for (const double driver : {40.0, 130.0, 400.0}) {
                for (const double c49 : {70e-9, 120e-9}) {
                    for (const double timer : {500.0, 1500.0}) {
                        for (const double extra : {0.0, 0.2}) {
                            EXPECT_EQ(slowly({load, gain, driver, c49, 0.61, timer, extra}), Trip::Latched)
                                << load << " A " << gain << " " << driver << " " << c49 << " " << timer << " " << extra;
                        }
                    }
                }
            }
        }
    }
}

TEST(CutOff, RaisedAtOnceItWouldNotLatchAtHighLoad)  // finding F446
{
    InputSwitchModel model({1.7, 182, 40, 100e-9, 0.61, 1500, 0});
    Trip trip = Trip::None;
    while (trip == Trip::None) {
        trip = model.period(board::kRampPeriodUs);
    }
    EXPECT_EQ(trip, Trip::Fast);
}

TEST(CutOff, WithoutAClockOnlyTheSecondReplugReleases)
{
    CutOffRecord r = board::cut_off({}, CutReason::Limit, 1300, 1100, 0);
    EXPECT_FALSE(board::step_hold(r, 30, 1'000'000, true));  // time of the cut-off unknown
    EXPECT_TRUE(board::step_hold(r, 60, std::nullopt, true));
    EXPECT_EQ(r.state, CutState::Settled);
    EXPECT_TRUE(board::release_at_start(r, true));
}

TEST(CutOff, ARestartByTheFirmwareProvesNothing)
{
    // U15 did not open: the unit restarted itself after two seconds. Or it crashed later.
    CutOffRecord r = board::cut_off({}, CutReason::Limit, 1300, 1100, 1'000'000);
    EXPECT_FALSE(board::step_hold(r, 10, 1'000'500, false));
    r.failed = 1;
    EXPECT_FALSE(board::step_hold(r, 10, 1'000'500, true));
}

TEST(CutOff, NeverAnEndlessLoop)
{
    // U15 lets go at once every time and the overload is there with the loads off as well.
    CutOffRecord r;
    int cuts = 0;
    while (board::over_limit(r) == OverLimit::CutOff) {
        r = board::cut_off(r, CutReason::Limit, 1300, 1100, 0);
        ASSERT_LE(++cuts, 10);
    }
    EXPECT_EQ(cuts, CutOffRecord::kMaxTries);
    EXPECT_EQ(board::over_limit(r), OverLimit::Nothing);  // loads are off, no more restarts either
    // Released by a replug, with the overload still there: loads off again, without U15.
    r.state = CutState::Released;
    EXPECT_EQ(board::over_limit(r), OverLimit::HoldOnly);
}

TEST(CutOff, AnInputSwitchThatHoldsMayBeUsedAgainAndAgain)
{
    CutOffRecord r;
    for (int i = 0; i < 6; ++i) {
        ASSERT_EQ(board::over_limit(r), OverLimit::CutOff) << i;
        r = board::cut_off(r, CutReason::Limit, 1300, 1100, 1'000'000);
        ASSERT_TRUE(board::step_hold(r, 8, 1'000'100, true));
        EXPECT_EQ(r.held, 1);
        // From the third time on somebody has to replug it once more.
        EXPECT_EQ(r.holds_loads(), i >= 2) << i;
    }
}

TEST(CutOff, TestsDoNotCount)
{
    CutOffRecord r;
    for (const auto reason : {CutReason::Command, CutReason::TestLimit}) {
        r = board::cut_off(r, reason, 200, 50, 0);
        EXPECT_EQ(r.tries, 0);
    }
    EXPECT_EQ(board::over_limit(r), OverLimit::CutOff);
}
