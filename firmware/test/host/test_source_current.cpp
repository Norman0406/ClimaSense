// What the USB-C source offers, from the CC node's voltage (board/source_current.h).
#include <gtest/gtest.h>
#include <initializer_list>

#include "board/source_current.h"

using board::SourceCurrent;
using board::SourceTracker;

TEST(SourceCurrent, ClassesAtTheThresholds)  // docs/hardware/rev-2.0.md, "Firmware"
{
    EXPECT_EQ(board::classify_cc_mv(0), SourceCurrent::None);
    EXPECT_EQ(board::classify_cc_mv(99), SourceCurrent::None);
    EXPECT_EQ(board::classify_cc_mv(100), SourceCurrent::Default);
    EXPECT_EQ(board::classify_cc_mv(337), SourceCurrent::Default);
    EXPECT_EQ(board::classify_cc_mv(338), SourceCurrent::A1_5);
    EXPECT_EQ(board::classify_cc_mv(629), SourceCurrent::A1_5);
    EXPECT_EQ(board::classify_cc_mv(630), SourceCurrent::A3_0);
    EXPECT_EQ(board::classify_cc_mv(1100), SourceCurrent::A3_0);
}

TEST(SourceCurrent, EachSourceReadsInsideItsClass)
{
    // USB Type-C R2.0, table 4-36: the voltage on CC at the sink's 5.1 kOhm for each Rp, times the
    // node's 0.507 to 0.517.
    struct Range { int cc_min_mv, cc_max_mv; SourceCurrent expected; };
    for (const Range r : {Range{250, 610, SourceCurrent::Default}, Range{700, 1160, SourceCurrent::A1_5},
                          Range{1310, 2040, SourceCurrent::A3_0}}) {
        EXPECT_EQ(board::classify_cc_mv(r.cc_min_mv * 507 / 1000), r.expected) << r.cc_min_mv;
        EXPECT_EQ(board::classify_cc_mv(r.cc_max_mv * 517 / 1000), r.expected) << r.cc_max_mv;
    }
}

TEST(SourceCurrent, EachSourceStaysInItsClassWithTheAdcsError)
{
    // The ADC's total error in its 0 to 1.3 V range, which board.cpp sets (ESP32-C6 datasheet v1.6,
    // table 5-6, ATTEN1). With the next range's +-23 mV the default's highest reading would reach the
    // 1.5 A threshold.
    constexpr int kAdcErrorMv = 12;
    struct Range { int cc_min_mv, cc_max_mv; SourceCurrent expected; };
    for (const Range r : {Range{250, 610, SourceCurrent::Default}, Range{700, 1160, SourceCurrent::A1_5},
                          Range{1310, 2040, SourceCurrent::A3_0}}) {
        EXPECT_EQ(board::classify_cc_mv(r.cc_min_mv * 507 / 1000 - kAdcErrorMv), r.expected) << r.cc_min_mv;
        EXPECT_EQ(board::classify_cc_mv(r.cc_max_mv * 517 / 1000 + kAdcErrorMv), r.expected) << r.cc_max_mv;
    }
}

TEST(SourceCurrent, ChargerOverrideIsSpecificToDefaultWithoutAHost)
{
    using board::PowerMode;
    for (auto source : {SourceCurrent::Unknown, SourceCurrent::None, SourceCurrent::Default,
                        SourceCurrent::A1_5, SourceCurrent::A3_0}) {
        EXPECT_EQ(board::power_mode(source, true, false, true), PowerMode::Restricted);
        const bool high = source == SourceCurrent::A1_5 || source == SourceCurrent::A3_0;
        EXPECT_EQ(board::power_mode(source, true, true, false),
                  high ? PowerMode::TypeC : PowerMode::Restricted);
        EXPECT_EQ(board::power_mode(source, false, false, false),
                  high ? PowerMode::TypeC : PowerMode::Restricted);
        EXPECT_EQ(board::still_powered(PowerMode::DedicatedUsbA, source, false),
                  source == SourceCurrent::Default);
    }
    EXPECT_FALSE(board::still_powered(PowerMode::TypeC, SourceCurrent::Default, false));
    EXPECT_FALSE(board::still_powered(PowerMode::DedicatedUsbA, SourceCurrent::Default, true));
    EXPECT_TRUE(board::still_powered(PowerMode::TypeC, SourceCurrent::A1_5, true));
}

TEST(SourceTracker, FirstHighClassNeedsFiveEqualReadings)
{
    SourceTracker t;
    for (int i = 1; i < 5; ++i) {
        EXPECT_EQ(t.feed(SourceCurrent::A3_0), SourceCurrent::Unknown);
    }
    EXPECT_EQ(t.feed(SourceCurrent::A3_0), SourceCurrent::A3_0);
}

TEST(SourceTracker, AMomentsReadingChangesNothing)
{
    SourceTracker t;
    t.feed(SourceCurrent::Default);
    t.feed(SourceCurrent::Default);
    t.feed(SourceCurrent::A1_5);
    EXPECT_EQ(t.feed(SourceCurrent::Default), SourceCurrent::Default);
    t.feed(SourceCurrent::None);
    EXPECT_EQ(t.feed(SourceCurrent::A1_5), SourceCurrent::Default);  // the count starts again
}

TEST(SourceTracker, LowerAfterTwoReadingsHigherAfterFive)
{
    SourceTracker t;
    for (int i = 0; i < 5; ++i) {
        t.feed(SourceCurrent::A3_0);
    }
    ASSERT_EQ(t.settled(), SourceCurrent::A3_0);
    EXPECT_EQ(t.feed(SourceCurrent::Default), SourceCurrent::A3_0);
    EXPECT_EQ(t.feed(SourceCurrent::Default), SourceCurrent::Default);  // 20 ms: within tSinkAdj
    for (int i = 0; i < 4; ++i) {
        EXPECT_EQ(t.feed(SourceCurrent::A1_5), SourceCurrent::Default) << i;
    }
    EXPECT_EQ(t.feed(SourceCurrent::A1_5), SourceCurrent::A1_5);
}

TEST(SourceTracker, NoPullUpAndDefaultAreTheSameLimit)
{
    SourceTracker t;
    t.feed(SourceCurrent::Default);
    t.feed(SourceCurrent::Default);
    t.feed(SourceCurrent::None);
    EXPECT_EQ(t.feed(SourceCurrent::None), SourceCurrent::None);  // not a raise: two readings
}

TEST(SourceTracker, ReadFailureRevokesAndRequiresFreshQualification)
{
    SourceTracker t;
    for (int pass = 0; pass < 2; ++pass) {
        for (int i = 1; i < 5; ++i) {
            EXPECT_EQ(t.feed(SourceCurrent::A1_5), SourceCurrent::Unknown);
        }
        EXPECT_EQ(t.feed(SourceCurrent::A1_5), SourceCurrent::A1_5);
        EXPECT_EQ(t.feed(SourceCurrent::Unknown), SourceCurrent::Unknown);
        EXPECT_FALSE(board::still_powered(board::PowerMode::DedicatedUsbA, t.settled(), false));
    }
}

TEST(SourceTracker, TwoWeakReadingsRevokeEvenAcrossThreshold)
{
    SourceTracker t;
    for (int i = 0; i < 5; ++i) {
        t.feed(SourceCurrent::A1_5);
    }
    EXPECT_EQ(t.feed(SourceCurrent::Default), SourceCurrent::A1_5);
    EXPECT_EQ(t.feed(SourceCurrent::None), SourceCurrent::None);
}

TEST(SourceCurrent, RecoveryOnlyTrustsMatchingRetainedResetHistory)
{
    using board::PowerHistory;
    EXPECT_FALSE(board::recovery_required(PowerHistory::Clear, true, false));
    EXPECT_TRUE(board::recovery_required(PowerHistory::Brownout, true, false));
    EXPECT_FALSE(board::recovery_required(PowerHistory::Brownout, false, false));
    EXPECT_TRUE(board::recovery_required(PowerHistory::LostGrant, false, true));
    EXPECT_FALSE(board::recovery_required(PowerHistory::LostGrant, false, false));
}
