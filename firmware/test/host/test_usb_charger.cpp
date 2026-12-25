// A USB-A charger recognised by its data lines, and what the unit then runs on it.
#include <gtest/gtest.h>

#include <optional>
#include <utility>
#include <vector>

#include "board/load_plan.h"
#include "board/supply_sag.h"
#include "board/usb_charger.h"

using board::DataLines;
using board::LoadLevel;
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
constexpr bool kRadar = true;

}  // namespace

TEST(LoadPlan, SurvivesStorage)
{
    for (const auto level : {LoadLevel::All, LoadLevel::NoRadar, LoadLevel::NoDisplay}) {
        for (const int failures : {0, 1, 4}) {
            for (const bool lasted : {false, true}) {
                for (const bool measured : {false, true}) {
                    const LoadPlan p{level, static_cast<uint8_t>(failures), lasted, measured};
                    EXPECT_EQ(board::decode_load_plan(board::encode(p)), p);
                }
            }
        }
    }
    EXPECT_EQ(board::decode_load_plan(0), LoadPlan{});
    EXPECT_EQ(board::decode_load_plan(board::encode(board::kNoPlanYet)), board::kNoPlanYet);
    for (const unsigned bad : {0x03U, 0x14U, 0x1CU, 0x80U, 0xFFU}) {
        EXPECT_EQ(board::decode_load_plan(static_cast<uint8_t>(bad)), board::kNoPlanYet) << bad;
    }
}

namespace {

constexpr auto kAll = LoadLevel::All;
constexpr auto kNoRadar = LoadLevel::NoRadar;
constexpr auto kNoDisplay = LoadLevel::NoDisplay;

// The level after each of `losses` losses of power, from `p` on.
std::vector<LoadLevel> levels(LoadPlan p, int losses, bool radar)
{
    std::vector<LoadLevel> out;
    for (int i = 0; i < losses; ++i) {
        p = board::next_start(p, kPowerLost, radar);
        out.push_back(p.level);
    }
    return out;
}

}  // namespace

TEST(LoadPlan, ManyLossesDropTheRadarThenTheDisplayAndNeverMore)
{
    const LoadPlan first = board::next_start(board::kNoPlanYet, kPowerLost, kRadar);
    EXPECT_EQ(first, LoadPlan{});
    const std::vector<LoadLevel> expected{kAll,     kAll,     kAll,       kAll,       kNoRadar,
                                          kNoRadar, kNoRadar, kNoDisplay, kNoDisplay, kNoDisplay};
    EXPECT_EQ(levels(first, 10, kRadar), expected);
    const LoadPlan last{kNoDisplay, 0, false, false};
    EXPECT_EQ(board::next_start(last, kPowerLost, kRadar), last);  // so nothing more is written either
}

TEST(LoadPlan, WithoutARadarTheDisplayGoesFirst)
{
    const std::vector<LoadLevel> expected{kAll, kAll, kAll, kAll, kNoDisplay};
    EXPECT_EQ(levels({}, 5, !kRadar), expected);
}

TEST(LoadPlan, AWholeDayClearsTheCountAndTriesEverythingAgain)
{
    for (const auto level : {kAll, kNoRadar, kNoDisplay}) {
        EXPECT_EQ(board::next_start(board::lasted({level, 2, false, false}), kPowerLost, kRadar), LoadPlan{});
    }
}

TEST(LoadPlan, AMeasuredLevelIsTriedAnewWithEveryPowerOn)
{
    const LoadPlan p = board::sagged({}, kNoDisplay);
    EXPECT_EQ(board::next_start(p, !kPowerLost, kRadar), p);  // not after a restart: same charger
    EXPECT_EQ(board::next_start(p, kPowerLost, kRadar), (LoadPlan{kAll, 1, false, false}));
}

TEST(LoadPlan, SagsBetweenTheLossesDoNotHideThatTheChargerKeepsCuttingOut)
{
    LoadPlan p;
    for (int i = 0; i < 4; ++i) {
        p = board::next_start(board::sagged(p, kNoRadar), kPowerLost, kRadar);
        EXPECT_EQ(p.level, kAll);
    }
    p = board::next_start(board::sagged(p, kNoRadar), kPowerLost, kRadar);
    EXPECT_EQ(p, (LoadPlan{kNoRadar, 0, false, false}));  // from here on without trying more
}

TEST(LoadPlan, ARestartOrACrashChangesNothing)
{
    for (const auto level : {kAll, kNoRadar, kNoDisplay}) {
        for (const bool lasted : {false, true}) {
            const LoadPlan p{level, static_cast<uint8_t>(lasted ? 0 : 1), lasted, false};
            EXPECT_EQ(board::next_start(p, !kPowerLost, kRadar), p);
        }
    }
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
    for (const double open : {4.75, 5.0, 5.25, 5.5}) {
        for (const double kohm : {53.2, 56.0, 58.8}) {
            Bench b;
            EXPECT_EQ(b.run(100, open, false, kohm), 0);
            EXPECT_EQ(b.run(500, open * 0.91, true, kohm), 0) << open;
            ASSERT_TRUE(b.sag.worst_permille().has_value());
            EXPECT_NEAR(*b.sag.worst_permille(), 90, 4);
        }
    }
}

TEST(SupplySag, AWeakOneIsFoundBeforeTheInputSwitchOpens)
{
    for (const double open : {4.75, 5.0, 5.25, 5.5}) {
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

TEST(SupplySag, TheNextLoadGetsHalfASecond)
{
    Bench b;
    b.run(100, 5.0, false);
    EXPECT_EQ(b.run(50, 4.2), 1);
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

TEST(SupplySag, WhatGoesOff)
{
    EXPECT_EQ(board::after_sag(kAll, true), kNoRadar);
    EXPECT_EQ(board::after_sag(kAll, false), kNoDisplay);
    EXPECT_EQ(board::after_sag(kNoRadar, false), kNoDisplay);
}

TEST(LoadPlan, SaysWhatIsLeftOut)
{
    EXPECT_EQ(board::left_out(LoadLevel::All, true), "");
    EXPECT_EQ(board::left_out(LoadLevel::NoRadar, true), "radar");
    EXPECT_EQ(board::left_out(LoadLevel::NoRadar, false), "");
    EXPECT_EQ(board::left_out(LoadLevel::NoDisplay, true), "radar, display");
    EXPECT_EQ(board::left_out(LoadLevel::NoDisplay, false), "display");
}
