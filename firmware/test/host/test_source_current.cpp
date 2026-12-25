// What the USB-C source offers, from the CC node's voltage (board/source_current.h).
#include <gtest/gtest.h>
#include <algorithm>
#include <array>
#include <cmath>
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
    const auto mixed = board::classify_cc_poll({800, 800, 621, 800});
    EXPECT_EQ(tracker.feed(mixed), A3_0);
    EXPECT_EQ(tracker.feed(mixed), A3_0);
    EXPECT_EQ(tracker.feed(mixed), Unknown);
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
    EXPECT_FALSE(board::still_powered(PowerMode::TypeC, A1_5, false, false));
    // Prepared for a radar on 1.5 A, off until a board has been measured. It opens nothing else.
    EXPECT_FALSE(board::kRadarOn1A5);
    EXPECT_EQ(board::power_mode(A1_5, false, false, false, false, true), PowerMode::TypeC);
    EXPECT_EQ(board::power_mode(A1_5, false, false, true, false, true), PowerMode::Restricted);
    EXPECT_EQ(board::power_mode(SourceCurrent::Default, false, false, false, false, true), PowerMode::Restricted);
    EXPECT_TRUE(board::still_powered(PowerMode::TypeC, A1_5, false, true));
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

TEST(SourceTracker, AGrantOutlivesTwoStrangeReadingsButNotThree)
{
    using enum board::SourceCurrent;
    struct Case { SourceCurrent settled; std::array<SourceCurrent, 3> readings; SourceCurrent after; };
    for (const Case &c : {
             Case{A3_0, {A1_5, A1_5, A1_5}, A1_5},           // a weaker supply
             Case{A3_0, {A1_5, Default, Default}, Default},  // on the way through the classes between
             Case{A3_0, {Unknown, A1_5, A1_5}, A1_5},        // the first reading straddled the change
             Case{A3_0, {A1_5, A1_5, Default}, Unknown},     // still falling: not 1.5 A
             Case{A3_0, {Unknown, Unknown, Unknown}, Unknown},  // no measurement
             Case{A1_5, {Default, None, Default}, Unknown},  // a plug being pulled
             Case{Default, {None, None, None}, None},
             Case{Default, {A1_5, A3_0, A1_5}, Unknown},     // no dedicated charger looks like this
             Case{Default, {A3_0, A3_0, A3_0}, Unknown}}) {  // a higher class needs five
        SourceTracker t;
        for (int i = 0; i < board::kReadingsToRaise; ++i) t.feed(c.settled);
        ASSERT_EQ(t.settled(), c.settled);
        EXPECT_EQ(t.feed(c.readings[0]), c.settled);
        EXPECT_EQ(t.feed(c.readings[1]), c.settled);
        EXPECT_EQ(t.feed(c.readings[2]), c.after);
    }
}

TEST(SourceTracker, SingleAndDoubleDipsNeverAddUp)
{
    using enum board::SourceCurrent;
    SourceTracker t;
    board::RecoveryWindow window;
    int64_t now = 0;
    SourceCurrent stable = Unknown;
    // Six seconds of a 3 A charger that sends its offers every 100 ms.
    for (int poll = 0; poll < 600; ++poll, now += 10'000) {
        const int phase = poll % 10;
        const auto reading = phase == 8 ? (poll % 20 == 8 ? A1_5 : Unknown) : phase == 9 ? A1_5 : A3_0;
        const auto settled = t.feed(reading);
        if (poll >= 5) {
            ASSERT_EQ(settled, A3_0) << poll;
        }
        stable = window.feed(settled, now);
    }
    EXPECT_EQ(stable, A3_0);  // the five-second look is not disturbed either
}

TEST(SourceTracker, MoreCurrentThanSettledIsNoWithdrawal)
{
    using enum board::SourceCurrent;
    SourceTracker t;
    for (int i = 0; i < 5; ++i) t.feed(A1_5);
    for (int i = 0; i < 4; ++i) EXPECT_EQ(t.feed(A3_0), A1_5);
    EXPECT_EQ(t.feed(A3_0), A3_0);
    // Two weak readings, one strong, two weak: the run starts again.
    SourceTracker u;
    for (int i = 0; i < 5; ++i) u.feed(A1_5);
    for (auto r : {Default, Default, A3_0, Default, Default}) EXPECT_EQ(u.feed(r), A1_5);
    EXPECT_EQ(u.feed(Default), Default);
}

// The node behind its filter after the source changed its resistor at t = 0, polled every 10 ms.
// Returns when a unit running normally has to switch its loads off.
double shed_after_ms(double from_mv, double to_mv, double tau_ms, double first_poll_ms, double adc_error_mv,
                     SourceCurrent granted, bool no_radar)
{
    SourceTracker t;
    for (int i = 0; i < 5; ++i) t.feed(granted);
    for (double ms = first_poll_ms; ms < 1000; ms += 10) {
        const double node = to_mv + (from_mv - to_mv) * std::exp(-ms / tau_ms) + adc_error_mv;
        const int mv = static_cast<int>(std::lround(node));
        const auto settled = t.feed(board::classify_cc_poll({mv, mv, mv, mv}));
        if (!board::still_powered(board::PowerMode::TypeC, settled, false, no_radar)) {
            return ms;
        }
    }
    return 1e9;
}

TEST(SourceTracker, ARealWithdrawalIsAnsweredWithinTheSpecifiedTime)
{
    // USB Type-C R2.0: tSinkAdj 60 ms (table 4-29), CC voltages of table 4-36 (the edges as in
    // EachSourceReadsInsideItsClass), times the node's 0.507 to 0.517. The filter from its smallest to
    // its largest time constant (docs/research/rev-2.0-usb-input.md: 53.1 kOhm, 126.5 nF).
    using enum board::SourceCurrent;
    struct Change { double from_max, to_min, to_max; SourceCurrent granted; bool no_radar; };
    double worst = 0;
    for (const Change &c : {Change{2040, 700, 1160, A3_0, false}, Change{2040, 250, 610, A3_0, false},
                            Change{2040, 250, 610, A3_0, true}, Change{1160, 250, 610, A1_5, true},
                            Change{2040, 0, 0, A3_0, true}, Change{1160, 0, 0, A1_5, true}}) {
        for (double tau : {4.5, 5.25, 6.0, 6.72}) {
            for (double to : {c.to_min, c.to_max}) {
                for (double error : {-12.0, 0.0, 12.0}) {
                    for (double phase = 0; phase <= 10; phase += 0.25) {
                        worst = std::max(worst, shed_after_ms(c.from_max * 0.517, to * 0.517, tau, phase, error,
                                                              c.granted, c.no_radar));
                    }
                }
            }
        }
    }
    EXPECT_LE(worst, 52.5);
    EXPECT_GE(worst, 45.0);  // the corner was reached
}

TEST(SourceTracker, AfterAStepDownTwoMoreReadingsAreEnoughButNotOne)
{
    using enum board::SourceCurrent;
    SourceTracker t;
    for (int i = 0; i < 5; ++i) t.feed(A3_0);
    t.feed(A1_5);
    t.feed(A1_5);
    ASSERT_EQ(t.feed(A1_5), A1_5);
    EXPECT_EQ(t.feed(Default), A1_5);  // one spoiled reading is still ignored
    EXPECT_EQ(t.feed(A1_5), A1_5);
    EXPECT_EQ(t.feed(Default), A1_5);  // and after that the full three count again
    EXPECT_EQ(t.feed(Default), A1_5);
    EXPECT_EQ(t.feed(Default), Default);
}

TEST(PowerRecovery, ARestartBetweenTwoBrownoutsDoesNotHideThem)
{
    using enum board::PowerHistory;
    auto rtc = board::retain_history(Clear, board::recovery_state(Clear, true, false), true, false);
    ASSERT_EQ(rtc, Brownout);
    const auto restarted = board::recovery_state(rtc, false, true);
    EXPECT_EQ(restarted, Clear);  // the first brownout restricts nothing
    rtc = board::retain_history(rtc, restarted, false, true);
    EXPECT_EQ(board::recovery_state(rtc, true, false), Lockout);
    // Without power the record is gone.
    EXPECT_EQ(board::retain_history(Brownout, board::recovery_state(Brownout, false, false), false, false), Clear);
}

TEST(SourceTracker, FirstDefaultNeedsThreeReadingsAndHigherClassesFive)
{
    using enum board::SourceCurrent;
    SourceTracker t;
    EXPECT_EQ(t.feed(Default), Unknown);
    EXPECT_EQ(t.feed(Default), Unknown);
    EXPECT_EQ(t.feed(Default), Default);
    t.feed(A1_5);
    EXPECT_EQ(t.feed(Default), Default);
    t.feed(None);
    t.feed(A1_5);
    EXPECT_EQ(t.feed(Default), Default);  // the run starts again
    for (int i = 0; i < 4; ++i) EXPECT_NE(t.feed(A1_5), A1_5) << i;
    EXPECT_EQ(t.feed(A1_5), A1_5);
}

TEST(SourceTracker, FailedReadingsRevokeAndRequireFreshQualification)
{
    SourceTracker t;
    for (int pass = 0; pass < 2; ++pass) {
        for (int i = 1; i < 5; ++i) {
            EXPECT_EQ(t.feed(SourceCurrent::A1_5), SourceCurrent::Unknown);
        }
        EXPECT_EQ(t.feed(SourceCurrent::A1_5), SourceCurrent::A1_5);
        t.feed(SourceCurrent::Unknown);
        t.feed(SourceCurrent::Unknown);
        EXPECT_EQ(t.feed(SourceCurrent::Unknown), SourceCurrent::Unknown);
        EXPECT_FALSE(board::still_powered(board::PowerMode::TypeC, t.settled(), false, true));
    }
}

TEST(SourceCurrent, ARestrictedStartIsLookedAtAgain)
{
    using enum board::PowerHistory;
    using enum board::SourceCurrent;
    using enum board::PowerMode;
    EXPECT_EQ(board::late_mode(Clear, A3_0, false, false, false), TypeC);
    EXPECT_EQ(board::late_mode(Clear, A1_5, false, false, false), SetupOnly);
    EXPECT_EQ(board::late_mode(Clear, Unknown, true, false, true), Restricted);  // not stable yet
    EXPECT_EQ(board::late_mode(Clear, Default, false, false, true), Restricted);  // a computer's port
    EXPECT_EQ(board::late_mode(Clear, Default, true, false, true), DedicatedUsbA);
    EXPECT_EQ(board::late_mode(Clear, Default, true, true, true), Restricted);  // a host was seen
    EXPECT_EQ(board::late_mode(LostGrant, Default, true, false, true), Restricted);
    EXPECT_EQ(board::late_mode(LostGrant, A3_0, false, false, false), TypeC);
    EXPECT_EQ(board::late_mode(Lockout, A3_0, true, false, true), Restricted);
}

TEST(SourceCurrent, HistoryClearsAfterTenQuietMinutesWithLoads)
{
    using board::PowerMode;
    board::QuietTimer quiet;
    constexpr int64_t kMinute = 60'000'000;
    EXPECT_FALSE(quiet.feed(PowerMode::Restricted, 0));
    EXPECT_FALSE(quiet.feed(PowerMode::Restricted, 20 * kMinute));  // a restricted unit proves nothing
    EXPECT_FALSE(quiet.feed(PowerMode::SetupOnly, 40 * kMinute));   // nor one without loads
    EXPECT_FALSE(quiet.feed(PowerMode::TypeC, 41 * kMinute));
    EXPECT_FALSE(quiet.feed(PowerMode::TypeC, 51 * kMinute - 1));
    EXPECT_TRUE(quiet.feed(PowerMode::TypeC, 51 * kMinute));
    EXPECT_FALSE(quiet.feed(PowerMode::TypeC, 51 * kMinute + 10'000));
    EXPECT_FALSE(quiet.feed(PowerMode::Restricted, 52 * kMinute));  // starts again
    EXPECT_FALSE(quiet.feed(PowerMode::DedicatedUsbA, 53 * kMinute));
    EXPECT_FALSE(quiet.feed(PowerMode::DedicatedUsbA, 62 * kMinute));
    EXPECT_TRUE(quiet.feed(PowerMode::DedicatedUsbA, 63 * kMinute));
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
            rtc = board::retain_history(rtc, state, false, true);
        }
    }
    EXPECT_EQ(board::retain_history(Brownout, board::recovery_state(Brownout, true, false), true, false), Lockout);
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

        const auto failed = board::recovery_state(board::retain_history(lost, retry, false, true), true, false);
        EXPECT_EQ(failed, Lockout);
        EXPECT_EQ(board::restored_mode(failed, stable, true, false, false), Restricted);
        const auto retained = board::retain_history(retry, failed, true, false);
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
        EXPECT_EQ(board::recovery_state(board::retain_history(prior, first, true, false), true, false), Lockout);
        for (auto mode : {TypeC, SetupOnly, DedicatedUsbA}) {
            const auto pending = board::on_withdrawal(first, mode, false);
            EXPECT_EQ(board::recovery_state(pending, true, false), Lockout);
        }
    }
}
