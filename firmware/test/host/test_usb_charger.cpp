// A USB-A charger recognised by its data lines, and what the unit then runs on it.
#include <gtest/gtest.h>

#include <initializer_list>
#include <optional>
#include <utility>
#include <vector>

#include "board/load_plan.h"
#include "board/supply_sag.h"
#include "board/usb_charger.h"

using board::DataLines;
using board::LoadMask;
using board::LoadPlan;
using board::UsbLine;

namespace {

// One line as the unit's end sees it: a voltage behind a resistance, nothing if it is open.
struct Source {
    double volts = 0;
    double ohm = 1e9;
};

struct Port {
    Source dp;
    Source dm;
    double joined_ohm = 1e9;
};

// The two lines with the chip's pulls and driver, solved as a circuit. Between the guaranteed input levels
// (0.25 and 0.75 of 3.3 V) a reading may be anything: `undefined_reads` picks what it is.
class ModelLines {
public:
    ModelLines(const Port &port, bool undefined_reads) : port_(port), undefined_reads_(undefined_reads) {}

    void drive_high(UsbLine line)
    {
        dp_ = line == UsbLine::Dp ? kDriver : pull_down;
        dm_ = line == UsbLine::Dm ? kDriver : pull_down;
        dm_driven = dm_driven || line == UsbLine::Dm;
        ++steps;
    }
    void release()
    {
        dp_ = pull_down;
        dm_ = pull_down;
        ++steps;
        if (joins_until && steps > *joins_until) {
            port_.joined_ohm = 1e9;
        }
    }
    bool steady(UsbLine line, bool high) const
    {
        const double p = conductance(dp_, port_.dp);
        const double m = conductance(dm_, port_.dm);
        const double ip = current(dp_, port_.dp);
        const double im = current(dm_, port_.dm);
        const double j = 1 / port_.joined_ohm;
        const double det = (p + j) * (m + j) - j * j;
        const double volts = line == UsbLine::Dp ? (ip * (m + j) + im * j) / det : (im * (p + j) + ip * j) / det;
        const bool reads = volts >= 0.75 * 3.3 ? true : volts <= 0.25 * 3.3 ? false : undefined_reads_;
        return reads == high;
    }

    bool dm_driven = false;
    int steps = 0;
    std::optional<int> joins_until;  // the lines come apart after this step
    Source pull_down{0, 45'000};

private:
    static constexpr Source kDriver{3.3, 130};
    static double conductance(const Source &a, const Source &b) { return 1 / a.ohm + 1 / b.ohm; }
    static double current(const Source &a, const Source &b) { return a.volts / a.ohm + b.volts / b.ohm; }

    Port port_;
    bool undefined_reads_;
    Source dp_ = pull_down;
    Source dm_ = pull_down;
};

DataLines probe(const Port &port, bool undefined_reads)
{
    ModelLines lines(port, undefined_reads);
    return board::probe_data_lines(lines);
}

}  // namespace

TEST(UsbCharger, JoinedLinesAreAChargerWithEveryAllowedResistance)
{
    for (const bool undefined : {false, true}) {
        for (const double ohm : {0.1, 157.0, 200.0, 210.0}) {  // the last with a long cable
            EXPECT_EQ(probe({{}, {}, ohm}, undefined), DataLines::Joined) << ohm;
            // With the leakage a charging port may have, and with some tablets' 1.2 V on the joined lines.
            EXPECT_EQ(probe({{0, 350'000}, {0, 350'000}, ohm}, undefined), DataLines::Joined) << ohm;
            EXPECT_EQ(probe({{1.2, 102'000}, {}, ohm}, undefined), DataLines::Joined) << ohm;
        }
    }
}

TEST(UsbCharger, AComputerIsNeverAChargerAndNeverGetsDminusDriven)
{
    for (const bool undefined : {false, true}) {
        for (const double ohm : {14'250.0, 15'000.0, 24'800.0}) {  // the range USB allows
            for (const double pull : {30'000.0, 45'000.0, 100'000.0}) {
                ModelLines lines({{0, ohm}, {0, ohm}}, undefined);
                lines.pull_down.ohm = pull;
                EXPECT_EQ(board::probe_data_lines(lines), DataLines::NotJoined);
                EXPECT_FALSE(lines.dm_driven);
                EXPECT_EQ(lines.steps, 1);
            }
        }
        // A computer's charging port that answers on D- with 0.5 to 0.7 V.
        EXPECT_EQ(probe({{0, 15'000}, {0.7, 100}}, undefined), DataLines::NotJoined);
        // One that is just resetting the bus.
        EXPECT_EQ(probe({{0, 45}, {0, 45}}, undefined), DataLines::NotJoined);
    }
}

TEST(UsbCharger, ACableWithoutDataWiresIsNoCharger)
{
    EXPECT_EQ(probe({}, false), DataLines::NotJoined);
    EXPECT_EQ(probe({}, true), DataLines::NotJoined);
}

TEST(UsbCharger, DividersAreNotTakenForJoinedLinesHoweverTheyRead)
{
    for (const bool undefined : {false, true}) {
        for (const auto &[dp, dm] : {std::pair{2.0, 2.7}, std::pair{2.7, 2.0}, std::pair{2.7, 2.7}, std::pair{2.0, 2.0}}) {
            for (const double ohm : {24'000.0, 30'000.0, 36'000.0}) {
                EXPECT_NE(probe({{dp, ohm}, {dm, ohm}}, undefined), DataLines::Joined) << dp << " " << dm << " " << ohm;
            }
        }
    }
}

TEST(UsbCharger, ALineThatIsHighByItselfProvesNothing)
{
    EXPECT_NE(probe({{}, {3.3, 1500}}, false), DataLines::Joined);
    EXPECT_NE(probe({{3.3, 1500}, {3.3, 1500}}, false), DataLines::Joined);
}

TEST(UsbCharger, OneWrongAnswerIsEnough)
{
    // Lines that come apart, as with a charger that changes its signalling or a plug that is being pulled.
    for (int step = 1; step < 12; ++step) {
        ModelLines lines({{}, {}, 200}, false);
        lines.joins_until = step;
        EXPECT_EQ(board::probe_data_lines(lines), DataLines::Unclear) << step;
    }
}

// --- What runs on it ---------------------------------------------------------------------------------

namespace {

constexpr bool kPowerLost = true;
constexpr LoadMask kRadar = board::load::kRadar;
constexpr LoadMask kScan = board::load::kScan;
constexpr LoadMask kFastCo2 = board::load::kFastCo2;
constexpr LoadMask kCo2 = board::load::kCo2;
constexpr LoadMask kDisplay = board::load::kDisplay;
constexpr LoadMask kEverything = board::load::kAll;

// A start whose first refresh ended, and which then lost its power: `losses` times. What is off after each.
std::vector<int> off_after(LoadPlan p, int losses, LoadMask fitted)
{
    std::vector<int> out;
    for (int i = 0; i < losses; ++i) {
        p = board::next_start(board::refreshed(p), kPowerLost, fitted);
        out.push_back(p.off());
    }
    return out;
}

}  // namespace

TEST(LoadPlan, SurvivesStorage)
{
    for (const LoadMask counted : std::initializer_list<LoadMask>{0, kRadar, kEverything}) {
        for (const LoadMask measured : std::initializer_list<LoadMask>{0, kCo2, kEverything}) {
            for (const uint8_t failures : std::initializer_list<uint8_t>{0, 1, 4}) {
                for (const uint8_t refresh_failures : std::initializer_list<uint8_t>{0, 2}) {
                    for (const bool lasted : {false, true}) {
                        for (const bool first_refresh : {false, true}) {
                            const LoadPlan p{counted, measured, failures, refresh_failures, lasted, first_refresh};
                            EXPECT_EQ(board::decode_load_plan(board::encode(p)), p);
                        }
                    }
                }
            }
        }
    }
    EXPECT_EQ(board::decode_load_plan(0), LoadPlan{});
    EXPECT_EQ(board::decode_load_plan(board::encode(board::kNoPlanYet)), board::kNoPlanYet);
    for (const uint32_t bad : {5U << 10U, 7U << 10U, 3U << 13U, 1U << 17U, 0xFFFFFFFFU}) {
        EXPECT_EQ(board::decode_load_plan(bad), board::kNoPlanYet) << bad;
    }
}

TEST(LoadPlan, TheFirstStartIsNoLoss)
{
    LoadPlan first;
    first.first_refresh = true;
    EXPECT_EQ(board::next_start(board::kNoPlanYet, kPowerLost, kEverything), first);
}

TEST(LoadPlan, ManyLossesDropTheSmallLoadsThenCo2ThenTheDisplayAndNeverMore)
{
    const int small = kRadar | kScan | kFastCo2;
    const int co2 = small | kCo2;
    const int all = co2 | kDisplay;
    EXPECT_EQ(off_after({}, 12, kEverything),
              (std::vector<int>{0, 0, 0, 0, small, small, small, co2, co2, co2, all, all}));
    LoadPlan last;
    last.counted = kEverything;
    EXPECT_EQ(board::next_start(last, kPowerLost, kEverything), last);  // so nothing more is written either
}

TEST(LoadPlan, StepsWithoutALoadOfThisUnitAreSkipped)
{
    EXPECT_EQ(off_after({}, 8, kCo2 | kDisplay), (std::vector<int>{0, 0, 0, 0, kCo2, kCo2, kCo2, kCo2 | kDisplay}));
    EXPECT_EQ(off_after({}, 5, kDisplay), (std::vector<int>{0, 0, 0, 0, kDisplay}));
    EXPECT_EQ(off_after({}, 5, 0), (std::vector<int>{0, 0, 0, 0, 0}));
}

TEST(LoadPlan, ThreeLossesInTheFirstRefreshEndOnlyTheDisplay)
{
    LoadPlan p = board::next_start(board::kNoPlanYet, kPowerLost, kEverything);
    p = board::next_start(p, kPowerLost, kEverything);
    p = board::next_start(p, kPowerLost, kEverything);
    EXPECT_EQ(p.off(), 0);
    p = board::next_start(p, kPowerLost, kEverything);
    EXPECT_EQ(p.off(), kDisplay);
    EXPECT_EQ(p.failures, 0);
    EXPECT_FALSE(p.first_refresh);  // there is none any more: the next losses count for the other loads
}

TEST(LoadPlan, ARefreshThatEndedClearsItsOwnCountOnly)
{
    LoadPlan p;
    p.failures = 2;
    p.refresh_failures = 2;
    p.first_refresh = true;
    LoadPlan expected;
    expected.failures = 2;
    EXPECT_EQ(board::refreshed(p), expected);
}

TEST(LoadPlan, AWholeDayClearsTheCountAndTriesEverythingAgain)
{
    LoadPlan p;
    p.counted = kEverything;
    p.failures = 2;
    EXPECT_EQ(board::lasted(p).off(), kEverything);  // not while it runs
    EXPECT_EQ(board::next_start(board::lasted(p), kPowerLost, kEverything).off(), 0);
    EXPECT_EQ(board::next_start(board::lasted(p), kPowerLost, kEverything).failures, 0);
}

TEST(LoadPlan, WhatASagTookIsTriedAnewWithEveryPowerOn)
{
    const LoadPlan p = board::sagged({}, kRadar | kScan);
    EXPECT_EQ(board::next_start(p, !kPowerLost, kEverything).off(), kRadar | kScan);  // a restart: same charger
    const LoadPlan next = board::next_start(p, kPowerLost, kEverything);
    EXPECT_EQ(next.off(), 0);
    EXPECT_EQ(next.failures, 1);
}

TEST(LoadPlan, ASagKeepsWhatWasCounted)
{
    LoadPlan p;
    p.counted = kRadar | kScan | kFastCo2;
    p = board::sagged(p, p.counted | kCo2);
    EXPECT_EQ(p.measured, kCo2);
    EXPECT_EQ(board::next_start(p, kPowerLost, kEverything).off(), kRadar | kScan | kFastCo2);
}

TEST(LoadPlan, SagsBetweenTheLossesDoNotHideThatTheChargerKeepsCuttingOut)
{
    LoadPlan p;
    for (int i = 0; i < 4; ++i) {
        p = board::next_start(board::refreshed(board::sagged(p, kRadar)), kPowerLost, kEverything);
        EXPECT_EQ(p.off(), 0);
    }
    p = board::next_start(board::refreshed(board::sagged(p, kRadar)), kPowerLost, kEverything);
    EXPECT_EQ(p.counted, kRadar | kScan | kFastCo2);  // from here on without trying more
}

TEST(LoadPlan, ARestartOrACrashCountsNothing)
{
    LoadPlan p;
    p.counted = kRadar;
    p.measured = kScan;
    p.failures = 1;
    p.first_refresh = true;
    EXPECT_EQ(board::next_start(p, !kPowerLost, kEverything), p);
}

TEST(LoadPlan, ALoadTheUnitNoLongerHasIsNotLeftOut)
{
    LoadPlan p;
    p.counted = kRadar | kScan;
    EXPECT_EQ(board::next_start(p, !kPowerLost, kEverything & ~kRadar).off(), kScan);
}

TEST(LoadPlan, SaysWhatIsLeftOut)
{
    EXPECT_EQ(board::left_out_text(0, false), "");
    EXPECT_EQ(board::left_out_text(0, true), "none");
    EXPECT_EQ(board::left_out_text(kRadar, true), "radar");
    EXPECT_EQ(board::left_out_text(kScan | kFastCo2, true), "tag scan, fast CO2");
    EXPECT_EQ(board::left_out_text(kEverything, true), "radar, tag scan, CO2, display");
    EXPECT_EQ(board::weak_charger_text(0), "Weak charger");
    EXPECT_EQ(board::weak_charger_text(kFastCo2), "Weak charger");
    EXPECT_EQ(board::weak_charger_text(kCo2), "Weak charger: no CO2");
    EXPECT_EQ(board::weak_charger_text(kEverything), "Weak charger: no radar/tags/CO2");
}

// --- The voltage under load -------------------------------------------------------------------------

namespace {

// The sum of a poll's four readings on IO1 at this voltage: 56 kOhm in the cable, 5.1 kOhm on the board,
// halved by R26 and R27.
int poll_at(double volts, double pull_up_kohm)
{
    return static_cast<int>(4 * 1000 * volts * 5.1 / (pull_up_kohm + 5.1) * 0.512);
}

struct Bench {
    board::SagWatch sag{};
    int64_t now_us = 0;

    // The number of trips in this many polls of 10 ms.
    int run(int polls, double volts, bool loaded = true, double pull_up_kohm = 56)
    {
        int trips = 0;
        for (int i = 0; i < polls; ++i) {
            now_us += 10'000;
            trips += sag.feed(poll_at(volts, pull_up_kohm), loaded, now_us) ? 1 : 0;
        }
        return trips;
    }
};

}  // namespace

TEST(SupplySag, AGoodChargerPassesWithAThinCable)
{
    for (const auto &[open, kohm] : {std::pair{4.75, 56.0}, std::pair{5.0, 53.2}, std::pair{5.0, 58.8},
                                     std::pair{5.25, 56.0}, std::pair{5.5, 58.8}}) {
        Bench b;
        EXPECT_EQ(b.run(100, open, false, kohm), 0);
        EXPECT_EQ(b.run(500, open * 0.91, true, kohm), 0) << open;
        ASSERT_TRUE(b.sag.worst_permille().has_value());
        EXPECT_NEAR(*b.sag.worst_permille(), 90, 4);
    }
}

TEST(SupplySag, AWeakOneIsFoundBeforeTheInputSwitchOpens)
{
    for (const double open : {4.4, 4.5, 4.75, 5.0, 5.25, 5.5}) {
        Bench b;
        b.run(100, open, false);
        double volts = open;
        while (volts > 3.5 && b.run(10, volts) == 0) {
            volts -= 0.01;
        }
        EXPECT_GT(volts, 4.09) << open;  // the highest voltage at which it may open
    }
}

TEST(SupplySag, ShortDipsDoNotCount)
{
    Bench b;
    b.run(100, 5.0, false);
    for (int i = 0; i < 20; ++i) {
        EXPECT_EQ(b.run(4, 4.2), 0);
        EXPECT_EQ(b.run(1, 5.0), 0);
    }
    EXPECT_EQ(b.run(5, 4.2), 1);
}

TEST(SupplySag, ReadingsThatAreMissingStartTheCountAnew)
{
    Bench b;
    b.run(100, 5.0, false);
    EXPECT_EQ(b.run(4, 4.2), 0);
    EXPECT_FALSE(b.sag.feed(std::nullopt, true, b.now_us));
    EXPECT_EQ(b.run(4, 4.2), 0);
    EXPECT_EQ(b.run(1, 4.2), 1);
}

TEST(SupplySag, TheOtherTasksGetTimeToTakeTheLoadOff)
{
    Bench b;
    b.run(100, 5.0, false);
    EXPECT_EQ(b.run(150, 4.2), 1);
    EXPECT_EQ(b.run(10, 4.2), 1);  // still too low: the first load was not enough
    EXPECT_EQ(b.run(200, 4.8), 0);
}

TEST(SupplySag, WithoutABaselineNothingIsJudged)
{
    Bench b;
    b.run(49, 5.0, false);
    EXPECT_EQ(b.run(100, 4.0), 0);
    EXPECT_FALSE(b.sag.worst_permille().has_value());
}

TEST(SupplySag, TakesOneLoadAfterTheOtherButNeverTheDisplay)
{
    std::vector<int> order;
    LoadMask off = 0;
    while (const LoadMask next = board::after_sag(off, kEverything)) {
        order.push_back(next);
        off |= next;
    }
    EXPECT_EQ(order, (std::vector<int>{kRadar, kScan, kFastCo2, kCo2}));
    EXPECT_EQ(board::after_sag(0, kCo2 | kDisplay), kCo2);  // what is not on would not help
    EXPECT_EQ(board::after_sag(0, 0), 0);
}
