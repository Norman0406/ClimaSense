// The radar reader's pure parts: the modules' frames against Hi-Link's protocol documents, finding
// the module, and the wire test's verdict.
#include <cstdint>
#include <initializer_list>
#include <vector>

#include <gtest/gtest.h>

#include "board/radar_wire.h"
#include "radar/protocol.h"
#include "radar/tracker.h"

using radar::Frame;
using radar::Module;
using radar::Parser;
using radar::Report;
using radar::Search;
using radar::State;
using radar::Tracker;

namespace {

using Bytes = std::vector<uint8_t>;

std::vector<Frame> feed(Parser &parser, const Bytes &bytes)
{
    std::vector<Frame> frames;
    for (const uint8_t b : bytes) {
        if (const auto f = parser.feed(b)) {
            frames.push_back(*f);
        }
    }
    return frames;
}

// The example report of the LD2412's protocol document.
const Bytes kLd2412Still{0xF4, 0xF3, 0xF2, 0xF1, 0x0B, 0x00, 0x02, 0xAA, 0x02, 0x51, 0x00,
                         0x00, 0x00, 0x00, 0x3B, 0x55, 0x00, 0xF8, 0xF7, 0xF6, 0xF5};

Bytes ld2412(uint8_t state, uint16_t moving_cm, uint16_t still_cm)
{
    Bytes b = kLd2412Still;
    b[8] = state;
    b[9] = static_cast<uint8_t>(moving_cm & 0xFF);
    b[10] = static_cast<uint8_t>(moving_cm >> 8);
    b[12] = static_cast<uint8_t>(still_cm & 0xFF);
    b[13] = static_cast<uint8_t>(still_cm >> 8);
    return b;
}

Bytes framed(const Bytes &data)
{
    Bytes b{0xF4, 0xF3, 0xF2, 0xF1, static_cast<uint8_t>(data.size()), 0x00};
    b.insert(b.end(), data.begin(), data.end());
    for (const uint8_t t : {0xF8, 0xF7, 0xF6, 0xF5}) {
        b.push_back(t);
    }
    return b;
}

Report report_of(Module module, bool presence = true)
{
    Report r;
    r.module = module;
    r.presence = presence;
    return r;
}

}  // namespace

TEST(RadarProtocol, Ld2412ExampleReport)
{
    Parser parser;
    const auto frames = feed(parser, kLd2412Still);
    ASSERT_EQ(frames.size(), 1u);
    ASSERT_TRUE(frames[0].report);
    const Report &r = *frames[0].report;
    EXPECT_EQ(r.module, Module::Ld2412);
    EXPECT_EQ(r.presence, true);
    EXPECT_EQ(r.moving, false);
    EXPECT_EQ(r.still, true);
    EXPECT_EQ(r.still_energy, 0x3B);
    EXPECT_EQ(r.distance_cm, 81);  // the document's example has it in the moving field
}

TEST(RadarProtocol, Ld2412States)
{
    Parser parser;
    const auto one = [&parser](const Bytes &b) {
        const auto frames = feed(parser, b);
        EXPECT_EQ(frames.size(), 1u);
        return frames.empty() || !frames[0].report ? Report{} : *frames[0].report;
    };
    const Report nobody = one(ld2412(0, 300, 300));
    EXPECT_EQ(nobody.presence, false);
    EXPECT_FALSE(nobody.distance_cm);  // of nobody
    EXPECT_EQ(one(ld2412(1, 300, 120)).distance_cm, 300);
    EXPECT_EQ(one(ld2412(2, 300, 120)).distance_cm, 120);
    const Report both = one(ld2412(3, 300, 120));
    EXPECT_EQ(both.moving, true);
    EXPECT_EQ(both.still, true);
    EXPECT_EQ(both.distance_cm, 300);
    const Report calibrating = one(ld2412(5, 0, 0));
    EXPECT_EQ(calibrating.module, Module::Ld2412);
    EXPECT_FALSE(calibrating.presence);
    // An unknown state is a frame, but no report.
    const auto unknown = feed(parser, ld2412(7, 0, 0));
    ASSERT_EQ(unknown.size(), 1u);
    EXPECT_FALSE(unknown[0].report);
}

TEST(RadarProtocol, Ld2412EngineeringReport)
{
    Bytes data(43, 0x10);
    data[0] = 0x01;
    data[1] = 0xAA;
    data[2] = 0x01;
    data[3] = 0x64;
    data[4] = 0x00;
    data[41] = 0x55;
    data[42] = 0x00;
    Parser parser;
    const auto frames = feed(parser, framed(data));
    ASSERT_EQ(frames.size(), 1u);
    ASSERT_TRUE(frames[0].report);
    EXPECT_EQ(frames[0].report->module, Module::Ld2412);
    EXPECT_EQ(frames[0].report->distance_cm, 100);
}

TEST(RadarProtocol, Ld2410sReports)
{
    Parser parser;
    // The short report: somebody at 257 cm, then nobody.
    const auto frames = feed(parser, {0x6E, 0x02, 0x01, 0x01, 0x62, 0x6E, 0x00, 0x00, 0x00, 0x62});
    ASSERT_EQ(frames.size(), 2u);
    ASSERT_TRUE(frames[0].report && frames[1].report);
    EXPECT_EQ(frames[0].report->module, Module::Ld2410s);
    EXPECT_EQ(frames[0].report->presence, true);
    EXPECT_EQ(frames[0].report->distance_cm, 257);
    EXPECT_FALSE(frames[0].report->moving);  // it does not tell
    EXPECT_EQ(frames[1].report->presence, false);
    EXPECT_FALSE(frames[1].report->distance_cm);

    // Set to its longest range, 11.2 m.
    const auto far = feed(parser, {0x6E, 0x02, 0x1A, 0x04, 0x62});
    ASSERT_EQ(far.size(), 1u);
    ASSERT_TRUE(far[0].report);
    EXPECT_EQ(far[0].report->distance_cm, 1050);

    // The standard report, and the older one of the module's manual.
    Bytes standard(70, 0x00);
    standard[0] = 0x01;
    standard[1] = 0x03;
    standard[2] = 0x96;
    Bytes older(37, 0x00);
    older[0] = 0x02;
    older[1] = 0x96;
    for (const Bytes &data : {standard, older}) {
        const auto f = feed(parser, framed(data));
        ASSERT_EQ(f.size(), 1u) << data.size();
        ASSERT_TRUE(f[0].report) << data.size();
        EXPECT_EQ(f[0].report->module, Module::Ld2410s);
        EXPECT_EQ(f[0].report->presence, true);
        EXPECT_EQ(f[0].report->distance_cm, 150);
    }
    // Progress of its automatic threshold setting: a frame, but no report.
    const auto progress = feed(parser, framed({0x03, 0x32, 0x00}));
    ASSERT_EQ(progress.size(), 1u);
    EXPECT_FALSE(progress[0].report);
}

TEST(RadarProtocol, FindsTheNextFrameAfterNoiseAndLostBytes)
{
    Parser parser;
    Bytes stream{0x00, 0xFF, 0xF4, 0xF3, 0x6E, 0x07};  // noise with the beginnings of frames in it
    Bytes cut = kLd2412Still;
    cut.erase(cut.begin() + 12);  // one byte lost
    stream.insert(stream.end(), cut.begin(), cut.end());
    for (int i = 0; i < 3; ++i) {
        stream.insert(stream.end(), kLd2412Still.begin(), kLd2412Still.end());
    }
    std::size_t reports = 0;
    for (const Frame &f : feed(parser, stream)) {
        reports += f.report && f.report->distance_cm == 81 ? 1 : 0;
    }
    EXPECT_EQ(reports, 3u);
}

TEST(RadarProtocol, NoiseIsNoReport)
{
    Parser parser;
    EXPECT_TRUE(feed(parser, Bytes(500, 0x00)).empty());
    EXPECT_TRUE(feed(parser, Bytes(500, 0xFF)).empty());
    EXPECT_TRUE(feed(parser, {0x6E, 0x02, 0x10, 0x27, 0x62}).empty());              // 100 m away
    EXPECT_TRUE(feed(parser, {0xF4, 0xF3, 0xF2, 0xF1, 0xFF, 0xFF, 0x01}).empty());  // a length no module sends
    // An endless frame head does not block what follows.
    EXPECT_EQ(feed(parser, kLd2412Still).size(), 1u);
}

TEST(RadarProtocol, CommandsAndAnswers)
{
    const auto bytes = [](const radar::CommandFrame &f) { return Bytes(f.data().begin(), f.data().end()); };
    EXPECT_EQ(bytes(radar::command_frame(radar::command::kEnableConfig, 1)),
              (Bytes{0xFD, 0xFC, 0xFB, 0xFA, 0x04, 0x00, 0xFF, 0x00, 0x01, 0x00, 0x04, 0x03, 0x02, 0x01}));
    EXPECT_EQ(bytes(radar::command_frame(radar::command::kBluetooth, 0)),
              (Bytes{0xFD, 0xFC, 0xFB, 0xFA, 0x04, 0x00, 0xA4, 0x00, 0x00, 0x00, 0x04, 0x03, 0x02, 0x01}));
    EXPECT_EQ(bytes(radar::command_frame(radar::command::kRestart)),
              (Bytes{0xFD, 0xFC, 0xFB, 0xFA, 0x02, 0x00, 0xA3, 0x00, 0x04, 0x03, 0x02, 0x01}));

    Parser parser;
    const auto ok = feed(parser, {0xFD, 0xFC, 0xFB, 0xFA, 0x04, 0x00, 0xA4, 0x01, 0x00, 0x00, 0x04, 0x03, 0x02, 0x01});
    ASSERT_EQ(ok.size(), 1u);
    ASSERT_TRUE(ok[0].ack);
    EXPECT_FALSE(ok[0].report);
    EXPECT_EQ(ok[0].ack->command, radar::command::kBluetooth);
    EXPECT_EQ(ok[0].ack->status, 0);
    // The answer to kEnableConfig carries more after the status.
    const auto longer = feed(parser, {0xFD, 0xFC, 0xFB, 0xFA, 0x08, 0x00, 0xFF, 0x01, 0x01, 0x00, 0x01, 0x00, 0x40,
                                      0x00, 0x04, 0x03, 0x02, 0x01});
    ASSERT_EQ(longer.size(), 1u);
    ASSERT_TRUE(longer[0].ack);
    EXPECT_EQ(longer[0].ack->command, radar::command::kEnableConfig);
    EXPECT_EQ(longer[0].ack->status, 1);
    // Our own command on the line (an echo) is no answer.
    const auto echo = radar::command_frame(radar::command::kRestart);
    const auto frames = feed(parser, bytes(echo));
    ASSERT_EQ(frames.size(), 1u);
    EXPECT_FALSE(frames[0].ack);
}

TEST(RadarTracker, KnowsTheModuleAfterThreeReportsInARow)
{
    Tracker t;
    EXPECT_EQ(t.reading(0, true).state, State::Searching);
    EXPECT_EQ(t.reading(0, false).state, State::NotFound);
    t.feed(report_of(Module::Ld2410s), 0);
    t.feed(report_of(Module::Ld2410s), 100);
    t.feed(report_of(Module::Ld2412), 200);
    t.feed(report_of(Module::Ld2410s), 300);
    t.feed(report_of(Module::Ld2410s), 400);
    EXPECT_EQ(t.module(), Module::None);
    t.feed(report_of(Module::Ld2410s), 500);
    EXPECT_EQ(t.module(), Module::Ld2410s);
    // Then a stray frame of the other kind changes nothing.
    t.feed(report_of(Module::Ld2412, false), 600);
    const auto r = t.reading(600, false);
    EXPECT_EQ(r.state, State::Ok);
    EXPECT_EQ(r.report.presence, true);
    EXPECT_EQ(r.reports, 1u);
}

TEST(RadarTracker, NoPresenceWithoutACurrentReport)
{
    Tracker t;
    for (int i = 0; i < 3; ++i) {
        t.feed(report_of(Module::Ld2412), 1000);
    }
    EXPECT_EQ(t.reading(1000 + Tracker::kStaleMs - 1, false).report.presence, true);
    const auto silent = t.reading(1000 + Tracker::kStaleMs, false);
    EXPECT_EQ(silent.state, State::Silent);
    EXPECT_FALSE(silent.report.presence);

    t.feed(report_of(Module::Ld2412), 20'000);
    t.set_supply(false);
    EXPECT_EQ(t.reading(20'001, false).state, State::NoSupply);
    EXPECT_FALSE(t.reading(20'001, false).report.presence);
    t.set_supply(true);  // the reading from before does not come back
    EXPECT_EQ(t.reading(20'002, false).state, State::Silent);

    Report calibrating;
    calibrating.module = Module::Ld2412;
    t.feed(calibrating, 21'000);
    EXPECT_EQ(t.reading(21'000, false).state, State::Calibrating);
    EXPECT_FALSE(t.reading(21'000, false).report.presence);
}

TEST(RadarSearch, FiveVoltsOnlyIfTheSensorSupplyFindsNothing)
{
    Search found;
    EXPECT_EQ(found.tick(0, true, Module::None), Search::Step::None);
    EXPECT_EQ(found.tick(4000, true, Module::Ld2410s), Search::Step::None);
    EXPECT_FALSE(found.searching());
    EXPECT_EQ(found.tick(60'000, true, Module::Ld2410s), Search::Step::None);

    Search ld2412;
    EXPECT_EQ(ld2412.tick(1000, true, Module::None), Search::Step::None);
    EXPECT_EQ(ld2412.tick(1000 + Search::kSensorSupplyMs - 1, true, Module::None), Search::Step::None);
    EXPECT_EQ(ld2412.tick(1000 + Search::kSensorSupplyMs, true, Module::None), Search::Step::SupplyOn);
    EXPECT_EQ(ld2412.tick(1000 + Search::kSensorSupplyMs + 900, true, Module::Ld2412), Search::Step::None);  // stays on
    EXPECT_FALSE(ld2412.searching());
}

TEST(RadarSearch, FiveVoltsOffAgainWithoutAnLd2412)
{
    Search nothing;
    (void)nothing.tick(0, true, Module::None);
    ASSERT_EQ(nothing.tick(Search::kSensorSupplyMs, true, Module::None), Search::Step::SupplyOn);
    EXPECT_EQ(nothing.tick(Search::kSensorSupplyMs + Search::kFiveVoltMs - 1, true, Module::None), Search::Step::None);
    EXPECT_EQ(nothing.tick(Search::kSensorSupplyMs + Search::kFiveVoltMs, true, Module::None), Search::Step::SupplyOff);
    EXPECT_FALSE(nothing.searching());
    // Once only: it does not cycle the supply.
    EXPECT_EQ(nothing.tick(1'000'000, true, Module::None), Search::Step::None);

    Search late;  // an LD2410S that only now has reported three times
    (void)late.tick(0, true, Module::None);
    ASSERT_EQ(late.tick(Search::kSensorSupplyMs, true, Module::None), Search::Step::SupplyOn);
    EXPECT_EQ(late.tick(Search::kSensorSupplyMs + 100, true, Module::Ld2410s), Search::Step::SupplyOff);

    Search refused;
    (void)refused.tick(0, true, Module::None);
    ASSERT_EQ(refused.tick(Search::kSensorSupplyMs, true, Module::None), Search::Step::SupplyOn);
    refused.give_up();
    EXPECT_EQ(refused.tick(1'000'000, true, Module::None), Search::Step::None);
}

TEST(RadarSearch, APauseOfTheFiveVoltsDoesNotUseUpTheTime)
{
    Search s;
    s.wait(0);  // nothing has begun yet
    (void)s.tick(0, true, Module::None);
    ASSERT_EQ(s.tick(Search::kSensorSupplyMs, true, Module::None), Search::Step::SupplyOn);
    s.wait(100'000);
    EXPECT_EQ(s.tick(100'000 + Search::kFiveVoltMs - 1, true, Module::None), Search::Step::None);
    EXPECT_EQ(s.tick(100'000 + Search::kFiveVoltMs, true, Module::None), Search::Step::SupplyOff);
}

TEST(RadarSearch, WaitsForTheSensorSupply)
{
    Search s;
    EXPECT_EQ(s.tick(0, false, Module::None), Search::Step::None);
    EXPECT_EQ(s.tick(100'000, false, Module::None), Search::Step::None);
    EXPECT_EQ(s.tick(100'100, true, Module::None), Search::Step::None);
    EXPECT_EQ(s.tick(103'000, false, Module::None), Search::Step::None);  // a rail cycle
    EXPECT_EQ(s.tick(104'000, true, Module::None), Search::Step::None);
    EXPECT_EQ(s.tick(104'000 + Search::kSensorSupplyMs - 1, true, Module::None), Search::Step::None);
    EXPECT_EQ(s.tick(104'000 + Search::kSensorSupplyMs, true, Module::None), Search::Step::SupplyOn);
}

TEST(RadarWire, Verdicts)
{
    using board::RadarWire;
    board::RadarWireLevels free;  // nothing connected: each line follows its own pull
    free.tx_pulled_up = true;
    free.rx_pulled_up = true;
    free.rx_at_tx_low = true;
    EXPECT_FALSE(board::stuck(free));
    EXPECT_EQ(board::judge(free), RadarWire::Open);

    auto wired = free;
    wired.rx_at_tx_low = false;
    wired.rx_at_tx_high = true;
    EXPECT_EQ(board::judge(wired), RadarWire::Wired);

    auto half = free;
    half.rx_at_tx_high = true;
    EXPECT_EQ(board::judge(half), RadarWire::Unclear);

    auto low = free;
    low.rx_pulled_up = false;
    EXPECT_TRUE(board::stuck(low));
    EXPECT_EQ(board::judge(low), RadarWire::RxStuckLow);
    low.tx_pulled_up = false;  // both, with the wire in
    EXPECT_EQ(board::judge(low), RadarWire::TxStuckLow);
    auto high = free;
    high.rx_pulled_down = true;
    EXPECT_EQ(board::judge(high), RadarWire::RxStuckHigh);
    high.tx_pulled_down = true;
    EXPECT_TRUE(board::stuck(high));
    EXPECT_EQ(board::judge(high), RadarWire::TxStuckHigh);
    // A test that did not run is never a pass.
    EXPECT_NE(board::judge(board::RadarWireLevels{}), RadarWire::Wired);
    EXPECT_EQ(board::to_string(RadarWire::EchoFailed), "echo_failed");
}
