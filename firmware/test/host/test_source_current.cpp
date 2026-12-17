// What the USB-C source offers, from the CC node's voltage (board/source_current.h).
#include <gtest/gtest.h>
#include <initializer_list>

#include "board/cc_diagnostics.h"
#include "board/source_current.h"

using board::SourceCurrent;
using board::SourceTracker;

TEST(CcDiagnostics, IncompletePollRevokesWithoutInventingZeroVolts)
{
    board::CcRange range;
    const board::CcPoll complete{{477, 480, 482, 479}, 4};
    ASSERT_EQ(complete.reading(), SourceCurrent::A1_5);
    range.record(complete, complete.reading());
    for (unsigned n = 0; n < 4; ++n) {
        const board::CcPoll failed{{490, 490, 490, 0}, n};
        EXPECT_EQ(failed.reading(), SourceCurrent::Unknown);
        range.record(failed, failed.reading());
    }
    EXPECT_EQ(range.polls, 1u);
    EXPECT_EQ(range.errors, 4u);
    EXPECT_EQ(range.ambiguous, 0u);
    EXPECT_EQ(range.min_mv, 477);
    EXPECT_EQ(range.max_mv, 482);
}

TEST(CcDiagnostics, KeepsMixedSamplesAndSeparatePhaseExtrema)
{
    board::CcDiagnostics cc;
    const board::CcPoll start{{850, 851, 852, 850}, 4};
    const board::CcPoll mixed{{840, 850, 621, 860}, 4};
    cc.startup.record(start, start.reading());
    cc.wifi.record(mixed, mixed.reading());
    EXPECT_EQ(mixed.reading(), SourceCurrent::Unknown);
    EXPECT_EQ(cc.wifi.ambiguous, 1u);
    EXPECT_EQ(cc.wifi.min_mv, 621);
    EXPECT_EQ(cc.wifi.max_mv, 860);
    EXPECT_EQ(cc.startup.min_mv, 850);
    EXPECT_EQ(cc.startup.max_mv, 852);
}

TEST(CcDiagnostics, OnlyRecognizesMatchingSoftwareRestartRecord)
{
    board::CcWithdrawal saved{};
    EXPECT_FALSE(saved.valid(true));
    saved.tag = board::CcWithdrawal::kTag;
    saved.mode = board::PowerMode::TypeC;
    EXPECT_TRUE(saved.valid(true));
    EXPECT_FALSE(saved.valid(false));
    saved.poll.count = 5;
    EXPECT_FALSE(saved.valid(true));
}

TEST(SourceCurrent, ReportsAdmissionSeparatelyFromTheConnectorClass)
{
    using enum board::PowerMode;
    EXPECT_EQ(board::to_string(Restricted), "restricted");
    EXPECT_EQ(board::to_string(SetupOnly), "setup_only");
    EXPECT_EQ(board::to_string(TypeC), "usb_c");
    EXPECT_EQ(board::to_string(DedicatedUsbA), "dedicated_usb_a");
    EXPECT_EQ(board::to_string(SourceCurrent::A1_5), "1.5A");
    EXPECT_EQ(board::to_string(SourceCurrent::A3_0), "3.0A");
}

TEST(SourceCurrent, ClassesAtTheThresholds)  // docs/hardware/rev-2.0.md, "Firmware"
{
    EXPECT_EQ(board::classify_cc_mv(0), SourceCurrent::None);
    EXPECT_EQ(board::classify_cc_mv(99), SourceCurrent::None);
    using enum board::SourceCurrent;
    for (int mv : {-1, 100, 107, 329, 333, 337, 622, 629, 1079, 1100, 1300, 2042}) {
        EXPECT_EQ(board::classify_cc_mv(mv), Unknown) << mv;
    }
    for (int mv : {108, 328}) EXPECT_EQ(board::classify_cc_mv(mv), Default);
    for (int mv : {338, 621}) EXPECT_EQ(board::classify_cc_mv(mv), A1_5);
    for (int mv : {630, 1078}) EXPECT_EQ(board::classify_cc_mv(mv), A3_0);
}

TEST(SourceCurrent, MixedConversionsCannotCreateOrRetainPermission)
{
    using enum board::SourceCurrent;
    EXPECT_EQ(board::classify_cc_poll({200, 200, 800, 800}), Unknown);
    EXPECT_EQ(board::classify_cc_poll({800, 800, 800, 1079}), Unknown);
    EXPECT_EQ(board::classify_cc_poll({328, 200, 150, 108}), Default);
    SourceTracker tracker;
    for (int i = 0; i < board::kReadingsToRaise; ++i) tracker.feed(A3_0);
    EXPECT_EQ(tracker.settled(), A3_0);
    EXPECT_EQ(tracker.feed(board::classify_cc_poll({800, 800, 621, 800})), Unknown);
    EXPECT_EQ(board::power_mode(tracker.settled(), true, false, false, true), board::PowerMode::Restricted);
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
        EXPECT_EQ(board::power_mode(source, true, false, true, true), PowerMode::Restricted);
        const bool high = source == SourceCurrent::A1_5 || source == SourceCurrent::A3_0;
        EXPECT_EQ(board::power_mode(source, true, true, false, true),
                  high ? PowerMode::TypeC : PowerMode::Restricted);
        EXPECT_EQ(board::power_mode(source, false, false, false, true),
                  high ? PowerMode::TypeC : PowerMode::Restricted);
        EXPECT_EQ(board::still_powered(PowerMode::DedicatedUsbA, source, false, true),
                  source == SourceCurrent::Default);
    }
    EXPECT_FALSE(board::still_powered(PowerMode::TypeC, SourceCurrent::Default, false, true));
    EXPECT_FALSE(board::still_powered(PowerMode::DedicatedUsbA, SourceCurrent::Default, true, true));
    EXPECT_TRUE(board::still_powered(PowerMode::TypeC, SourceCurrent::A1_5, true, true));
}

TEST(SourceCurrent, RadarReservationSurvivesBootAndDowngrade)
{
    using board::PowerMode;
    using enum board::SourceCurrent;
    for (bool dedicated : {false, true}) {
        EXPECT_EQ(board::power_mode(A1_5, dedicated, false, false, false), PowerMode::SetupOnly);
        EXPECT_EQ(board::power_mode(A1_5, dedicated, false, false, true), PowerMode::TypeC);
        EXPECT_EQ(board::power_mode(A3_0, dedicated, false, false, false), PowerMode::TypeC);
        EXPECT_EQ(board::power_mode(A1_5, dedicated, false, true, false), PowerMode::Restricted);
    }
    const auto drop = board::qualified_source(A3_0, A1_5);
    EXPECT_FALSE(board::still_powered(PowerMode::TypeC, drop, false, false));
    EXPECT_TRUE(board::still_powered(PowerMode::TypeC, drop, false, true));
    EXPECT_FALSE(board::still_powered(PowerMode::SetupOnly, Default, false, false));
    for (auto source : {A1_5, A3_0}) {
        EXPECT_TRUE(board::still_powered(PowerMode::SetupOnly, source, false, false));
        EXPECT_FALSE(board::permits_loads(PowerMode::SetupOnly, source, false, false, false));
        EXPECT_FALSE(board::permits_loads(PowerMode::SetupOnly, source, false, false, true));
        EXPECT_TRUE(board::permits_loads(PowerMode::TypeC, source, false, true, false));
        EXPECT_FALSE(board::permits_loads(PowerMode::TypeC, source, false, true, true));
    }
    EXPECT_TRUE(board::permits_loads(PowerMode::TypeC, A3_0, false, false, true));
    EXPECT_TRUE(board::permits_loads(PowerMode::DedicatedUsbA, Default, false, false, true));
    EXPECT_FALSE(board::permits_loads(PowerMode::DedicatedUsbA, Default, false, true, true));
    EXPECT_FALSE(board::permits_loads(PowerMode::DedicatedUsbA, Default, true, false, true));
}

TEST(SourceTracker, AdmissionCannotOutliveAnUnsafeSample)
{
    using enum board::SourceCurrent;
    EXPECT_EQ(board::qualified_source(A3_0, A1_5), A1_5);
    EXPECT_EQ(board::qualified_source(A1_5, A3_0), A1_5);
    EXPECT_EQ(board::qualified_source(A1_5, Default), Unknown);
    EXPECT_EQ(board::qualified_source(Default, None), Unknown);
    EXPECT_EQ(board::qualified_source(Default, A1_5), Unknown);
    EXPECT_EQ(board::qualified_source(A3_0, Unknown), Unknown);
    EXPECT_EQ(board::qualified_source(Unknown, A3_0), Unknown);
    EXPECT_EQ(board::qualified_source(Default, Default), Default);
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
        EXPECT_FALSE(board::still_powered(board::PowerMode::DedicatedUsbA, t.settled(), false, true));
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
    using enum board::PowerHistory;
    EXPECT_EQ(board::recovery_state(Clear, true, false), Clear);
    EXPECT_EQ(board::recovery_state(Brownout, true, false), Lockout);
    EXPECT_EQ(board::recovery_state(Brownout, false, false), Clear);
    EXPECT_EQ(board::recovery_state(LostGrant, false, true), LostGrant);
    EXPECT_EQ(board::recovery_state(LostGrant, false, false), Clear);
    EXPECT_EQ(board::recovery_state(Lockout, false, true), Lockout);
}

TEST(SourceCurrent, RestoredSupplyCannotGrantADifferentSource)
{
    using enum board::PowerHistory;
    using enum board::SourceCurrent;
    using enum board::PowerMode;
    EXPECT_EQ(board::restored_mode(LostGrant, A3_0, false, false, false), TypeC);
    EXPECT_EQ(board::restored_mode(LostGrant, A1_5, true, false, false), SetupOnly);
    EXPECT_EQ(board::restored_mode(LostGrant, Default, true, false, true), Restricted);
    EXPECT_EQ(board::restored_mode(LostDedicated, Default, true, false, true), DedicatedUsbA);
    EXPECT_EQ(board::restored_mode(LostDedicated, Default, true, true, true), Restricted);
    EXPECT_EQ(board::restored_mode(LostDedicated, Default, false, false, true), Restricted);
    EXPECT_EQ(board::restored_mode(Lockout, A3_0, true, false, true), Restricted);
}

TEST(SourceCurrent, RecoveryRestartsWindowAfterGlitchOrStall)
{
    using enum board::SourceCurrent;
    board::RecoveryWindow window;
    for (int t = 0; t < 5'000'000; t += 10'000) {
        ASSERT_EQ(window.feed(A3_0, t), Unknown);
    }
    EXPECT_EQ(window.feed(A3_0, 5'000'000), A3_0);
    EXPECT_EQ(window.feed(A3_0, 5'100'000), Unknown);
    EXPECT_EQ(window.feed(Default, 5'110'000), Unknown);
    EXPECT_EQ(window.feed(A3_0, 5'120'000), Unknown);
}

TEST(SourceCurrent, WithdrawalLimitsRetriesAndRemembersHostVeto)
{
    using enum board::PowerHistory;
    using enum board::PowerMode;
    EXPECT_EQ(board::on_withdrawal(Clear, DedicatedUsbA, true), Lockout);
    EXPECT_EQ(board::on_withdrawal(Clear, DedicatedUsbA, false), LostDedicated);
    EXPECT_EQ(board::on_withdrawal(LostDedicated, DedicatedUsbA, false), Lockout);
    EXPECT_EQ(board::on_withdrawal(Clear, TypeC, false), LostGrant);
    EXPECT_EQ(board::on_withdrawal(LostGrant, TypeC, false), Lockout);
}

TEST(PowerRecovery, RollbackDoesNotRenewTheRetryOrPermitChargerFallback)
{
    using enum board::PowerHistory;
    for (auto tag : {LostGrant, LostDedicated, Lockout}) {
        auto rtc = tag;
        for (int boot = 0; boot < 3; ++boot) {
            const auto state = board::recovery_state(rtc, false, true);
            EXPECT_EQ(state, tag);
            rtc = board::retain_history(state, false);
        }
    }
    EXPECT_EQ(board::retain_history(board::recovery_state(Brownout, true, false), true), Lockout);
    EXPECT_EQ(board::recovery_state(Lockout, true, false), Lockout);
}

TEST(PowerRecovery, BrownoutCannotRenewAWithdrawalRetry)
{
    using enum board::PowerHistory;
    using enum board::PowerMode;
    using enum board::SourceCurrent;
    for (auto mode : {TypeC, SetupOnly, DedicatedUsbA}) {
        const auto sample = mode == TypeC ? A3_0 : mode == SetupOnly ? A1_5 : Default;
        const auto lost = board::on_withdrawal(Clear, mode, false);
        const auto retry = board::recovery_state(lost, false, true);
        ASSERT_EQ(retry, mode == DedicatedUsbA ? LostDedicated : LostGrant);
        board::RecoveryWindow window;
        for (int t = 0; t < 5'000'000; t += 10'000) {
            ASSERT_EQ(board::restored_mode(retry, window.feed(sample, t), true, false, false), Restricted);
        }
        const auto stable = window.feed(sample, 5'000'000);
        ASSERT_EQ(board::restored_mode(retry, stable, true, false, false), mode);

        const auto failed = board::recovery_state(board::retain_history(retry, false), true, false);
        EXPECT_EQ(failed, Lockout);
        EXPECT_EQ(board::restored_mode(failed, stable, true, false, false), Restricted);
        const auto retained = board::retain_history(failed, true);
        EXPECT_EQ(board::recovery_state(retained, false, true), Lockout);
        EXPECT_EQ(board::recovery_state(retained, true, false), Lockout);
        EXPECT_EQ(board::recovery_state(retained, false, false), Clear);
    }
}

TEST(PowerRecovery, WithdrawalWriteCannotHideASecondBrownout)
{
    using enum board::PowerHistory;
    using enum board::PowerMode;
    for (auto prior : {Clear, board::PowerHistory{0x11223344}}) {
        const auto first = board::recovery_state(prior, true, false);
        ASSERT_EQ(first, Clear);
        EXPECT_EQ(board::recovery_state(board::retain_history(first, true), true, false), Lockout);
        for (auto mode : {TypeC, SetupOnly, DedicatedUsbA}) {
            const auto pending = board::on_withdrawal(first, mode, false);
            EXPECT_EQ(board::recovery_state(pending, true, false), Lockout);
        }
    }
}
