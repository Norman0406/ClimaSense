// What switches supplies off for good on revision 2.0, and what brings them back.
#include <gtest/gtest.h>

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
