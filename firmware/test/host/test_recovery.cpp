#include <cstdint>

#include <gtest/gtest.h>

#include "sensors/recovery.h"

using sensors::RailRecovery;
using sensors::SensorHealth;
using sensors::SensorState;

TEST(ProbeRetry, RetriesAreSpacedAcrossStallsRailRestartsAndClockWrap)
{
    sensors::ProbeRetry retry;
    retry.reset(42);
    EXPECT_FALSE(retry.due(51, 10));
    EXPECT_TRUE(retry.due(52, 10));
    EXPECT_FALSE(retry.due(52, 10));
    EXPECT_TRUE(retry.due(900, 300));
    EXPECT_FALSE(retry.due(1199, 300));
    EXPECT_TRUE(retry.due(1200, 300));
    retry.reset(UINT32_MAX - 5);
    EXPECT_FALSE(retry.due(3, 10));
    EXPECT_TRUE(retry.due(4, 10));
}

TEST(RailRecovery, NothingWhileNoSensorIsStuck)
{
    RailRecovery r;
    for (uint32_t t = 0; t < 10'000; t += 7) {
        EXPECT_FALSE(r.due(t, false, t % 2 == 0));
    }
    EXPECT_EQ(r.count(), 0u);
}

TEST(RailRecovery, FirstRecoveryAtOnce)
{
    RailRecovery r;
    EXPECT_TRUE(r.due(30, true, false));
    EXPECT_EQ(r.count(), 1u);
}

TEST(RailRecovery, PausesDoubleUpToFourHours)
{
    RailRecovery r;
    uint32_t t = 100;
    ASSERT_TRUE(r.due(t, true, false));
    uint32_t pause = RailRecovery::kFirstPauseS;
    for (int i = 0; i < 12; ++i) {
        EXPECT_FALSE(r.due(t + pause - 1, true, false)) << "recovery " << i;
        EXPECT_TRUE(r.due(t + pause, true, false)) << "recovery " << i;
        t += pause;
        pause = pause * 2 > RailRecovery::kMaxPauseS ? RailRecovery::kMaxPauseS : pause * 2;
    }
    EXPECT_EQ(pause, RailRecovery::kMaxPauseS);
    EXPECT_EQ(r.count(), 13u);
}

TEST(RailRecovery, PauseStartsAgainAfterAnHourOfEverythingWorking)
{
    RailRecovery r;
    ASSERT_TRUE(r.due(0, true, false));        // next pause 2 min
    ASSERT_TRUE(r.due(120, true, false));      // next pause 4 min
    ASSERT_TRUE(r.due(360, true, false));      // next pause 8 min
    // Fixed: everything works for an hour.
    for (uint32_t t = 400; t <= 400 + RailRecovery::kSettledS; t += 1) {
        ASSERT_FALSE(r.due(t, false, true));
    }
    const uint32_t t = 400 + RailRecovery::kSettledS + 10;
    ASSERT_TRUE(r.due(t, true, false));
    EXPECT_FALSE(r.due(t + RailRecovery::kFirstPauseS - 1, true, false));
    EXPECT_TRUE(r.due(t + RailRecovery::kFirstPauseS, true, false));
}

TEST(RailRecovery, ShortSpellsOfWorkingDoNotResetThePause)
{
    RailRecovery r;
    ASSERT_TRUE(r.due(0, true, false));    // next pause 2 min
    ASSERT_TRUE(r.due(120, true, false));  // next pause 4 min, then 8
    for (uint32_t t = 121; t < 121 + 1800; ++t) {
        ASSERT_FALSE(r.due(t, false, true));  // half an hour working: not enough
    }
    const uint32_t t = 1921;
    ASSERT_TRUE(r.due(t, true, false));  // stuck again; the 4-minute pause has passed
    EXPECT_FALSE(r.due(t + RailRecovery::kFirstPauseS, true, false));
    EXPECT_FALSE(r.due(t + 8 * 60 - 1, true, false));
    EXPECT_TRUE(r.due(t + 8 * 60, true, false));
}

TEST(RailRecovery, CountsAcrossTheUptimeWrap)
{
    RailRecovery r;
    const uint32_t t = 0xFFFF'FF00u;
    ASSERT_TRUE(r.due(t, true, false));
    EXPECT_FALSE(r.due(t + 100, true, false));  // wraps past zero, still within the pause
    EXPECT_TRUE(r.due(t + RailRecovery::kFirstPauseS, true, false));
}

TEST(SensorHealth, StuckAfterFailuresInARowOnceItHasWorked)
{
    SensorHealth h(3);
    h.ok();
    h.failed();
    h.failed();
    EXPECT_FALSE(h.stuck());
    h.failed();
    EXPECT_TRUE(h.stuck());
    EXPECT_FALSE(h.missing());
    h.ok();
    EXPECT_FALSE(h.stuck());
    EXPECT_EQ(h.failures(), 0u);
}

TEST(SensorHealth, AWorkingSensorStaysRecoverableAfterRailCycles)
{
    SensorHealth h(2);
    h.ok();
    for (int cycle = 0; cycle < 5; ++cycle) {
        h.failed();
        h.failed();
        EXPECT_TRUE(h.stuck()) << cycle;
        h.rail_cycled();
        EXPECT_FALSE(h.missing()) << cycle;
    }
}

TEST(SensorHealth, ANeverWorkingSensorGetsOneRecoveryThenCountsAsMissing)
{
    SensorHealth h(2);
    h.failed();
    EXPECT_FALSE(h.stuck());
    h.failed();
    EXPECT_TRUE(h.stuck());  // perhaps it only hung at power-up: one recovery
    EXPECT_FALSE(h.missing());
    h.rail_cycled();
    for (int i = 0; i < 100; ++i) {
        h.failed();
    }
    EXPECT_FALSE(h.stuck());  // no further rail cycles for it
    EXPECT_TRUE(h.missing());
}

TEST(SensorHealth, AMissingSensorThatAnswersAfterAllIsUsedAndRecoveredFromThenOn)
{
    SensorHealth h(2);
    h.failed();
    h.failed();
    h.rail_cycled();
    ASSERT_TRUE(h.missing());
    h.ok();
    EXPECT_FALSE(h.missing());
    EXPECT_TRUE(h.ever_worked());
    h.failed();
    h.failed();
    EXPECT_TRUE(h.stuck());
}

TEST(SensorHealth, ARailCycleForAnotherSensorWhileThisOneWasFailingAlsoCounts)
{
    // A sensor that never worked and was failing is cycled along with the others: its one chance.
    SensorHealth h(10);
    h.failed();
    h.rail_cycled();
    for (int i = 0; i < 20; ++i) {
        h.failed();
    }
    EXPECT_FALSE(h.stuck());
    EXPECT_TRUE(h.missing());
}

TEST(SensorHealth, ANeverWorkingSensorIsRetryingFromItsFirstFailureThenFailed)
{
    // The BMP580 of board 2 never answers and is stuck only after ten init attempts, 100 s.
    SensorHealth h(10);
    EXPECT_EQ(h.state(), SensorState::Unknown);  // not read yet
    h.failed();
    EXPECT_FALSE(h.stuck());
    EXPECT_EQ(h.state(), SensorState::Retrying);
    for (int i = 0; i < 9; ++i) {
        h.failed();
    }
    EXPECT_EQ(h.state(), SensorState::Retrying);  // stuck: its one recovery is due
    h.rail_cycled();
    ASSERT_TRUE(h.missing());
    EXPECT_EQ(h.state(), SensorState::Failed);
    h.ok();  // it answers after all
    EXPECT_EQ(h.state(), SensorState::Ok);
}

TEST(SensorHealth, AWorkingSensorStaysOkUntilStuck)
{
    SensorHealth h(3);
    h.ok();
    EXPECT_EQ(h.state(), SensorState::Ok);
    h.failed();
    h.failed();
    EXPECT_EQ(h.state(), SensorState::Ok);  // a few failed readings do not matter
    h.failed();
    ASSERT_TRUE(h.stuck());
    EXPECT_EQ(h.state(), SensorState::Retrying);
    h.rail_cycled();
    EXPECT_EQ(h.state(), SensorState::Retrying);  // never given up once it has worked
    h.ok();
    EXPECT_EQ(h.state(), SensorState::Ok);
}

TEST(SensorHealth, StateNames)
{
    EXPECT_STREQ(sensors::state_name(SensorState::Unknown), "unknown");
    EXPECT_STREQ(sensors::state_name(SensorState::Ok), "ok");
    EXPECT_STREQ(sensors::state_name(SensorState::Retrying), "retrying");
    EXPECT_STREQ(sensors::state_name(SensorState::Failed), "failed");
}

TEST(SensorHealth, ARailCycleBeforeTheSensorWasEverReadDoesNotCount)
{
    // At start the bus may not open; the rail is cycled before any sensor has been read.
    SensorHealth h(2);
    h.rail_cycled();
    EXPECT_FALSE(h.missing());
    h.failed();
    h.failed();
    EXPECT_TRUE(h.stuck());  // its own recovery is still to come
}

TEST(SensorHealth, FailuresTotalOnlyEverGrows)
{
    // The state message's counter: every failed reading since start, also after the sensor works
    // again and across rail cycles, while failures() counts those in a row.
    SensorHealth h(3);
    EXPECT_EQ(h.failures_total(), 0u);
    h.failed();
    h.failed();
    EXPECT_EQ(h.failures(), 2u);
    EXPECT_EQ(h.failures_total(), 2u);
    h.ok();
    EXPECT_EQ(h.failures(), 0u);
    EXPECT_EQ(h.failures_total(), 2u);
    h.failed();
    h.rail_cycled();
    h.failed();
    EXPECT_EQ(h.failures(), 2u);
    EXPECT_EQ(h.failures_total(), 4u);
}

TEST(RailRequest, RecoveryPauseCannotAcknowledgeAnOffCommand)
{
    sensors::RailRequest rail;
    EXPECT_TRUE(rail.applied(true));
    EXPECT_FALSE(rail.applied(false));
    rail.request(false);
    EXPECT_FALSE(rail.wanted());
    EXPECT_FALSE(rail.applied(false));
    rail.complete(true);
    EXPECT_FALSE(rail.applied(true));
    rail.complete(false);
    EXPECT_TRUE(rail.applied(false));
    rail.request(true);
    EXPECT_FALSE(rail.applied(true));
    rail.complete(true);
    EXPECT_TRUE(rail.applied(true));
}
