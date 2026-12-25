#include <string>
#include <string_view>

#include <gtest/gtest.h>

#include "settings/rail_command.h"

using settings::parse_rail_command;
using settings::RailFeatures;

namespace {

constexpr RailFeatures kRev2{.rails = true, .radar = true, .display = true};
constexpr RailFeatures kRev1{.rails = true, .qwiic = true, .display = false};
constexpr RailFeatures kUnknownBoard{.rails = false, .display = false};

}  // namespace

TEST(RailCommand, SwitchesTheFieldsSentAndLeavesTheOthers)
{
    const auto off = parse_rail_command(R"({"sensors":false})", kRev2);
    ASSERT_TRUE(off);
    EXPECT_EQ(off->sensors, false);
    EXPECT_FALSE(off->radar);
    EXPECT_FALSE(off->display_refresh);

    const auto radar = parse_rail_command(R"({"radar":true})", kRev2);
    ASSERT_TRUE(radar);
    EXPECT_FALSE(radar->sensors);
    EXPECT_EQ(radar->radar, true);

    const auto qwiic = parse_rail_command(R"({"qwiic":true})", kRev1);
    ASSERT_TRUE(qwiic);
    EXPECT_EQ(qwiic->qwiic, true);
    EXPECT_FALSE(qwiic->radar);

    const auto all = parse_rail_command(R"({"sensors":true,"radar":false,"display_refresh":true})", kRev2);
    ASSERT_TRUE(all);
    EXPECT_EQ(all->sensors, true);
    EXPECT_EQ(all->radar, false);
    EXPECT_TRUE(all->display_refresh);
}

TEST(RailCommand, AnEmptyObjectOnlyAsks)
{
    const auto ask = parse_rail_command("{}", kRev2);
    ASSERT_TRUE(ask);
    EXPECT_FALSE(ask->sensors);
    EXPECT_FALSE(ask->qwiic);
    EXPECT_FALSE(ask->radar);
    EXPECT_FALSE(ask->display_refresh);

    // Also on a board this firmware does not know: the answer gives the rails as their resistors hold them.
    EXPECT_TRUE(parse_rail_command("{}", kUnknownBoard));
}

TEST(RailCommand, DisplayRefreshFalseDoesNothing)
{
    const auto c = parse_rail_command(R"({"display_refresh":false})", kRev2);
    ASSERT_TRUE(c);
    EXPECT_FALSE(c->display_refresh);
}

TEST(RailCommand, OneWrongFieldRefusesTheWholeCommand)
{
    const auto c = parse_rail_command(R"({"sensors":false,"radar":1})", kRev2);
    ASSERT_FALSE(c);
    ASSERT_EQ(c.error().size(), 1u);
    EXPECT_EQ(c.error()[0].field, "radar");
    EXPECT_EQ(c.error()[0].message, "must be true or false");
}

TEST(RailCommand, RefusesUnknownFieldsAndWhatIsNotJson)
{
    const auto unknown = parse_rail_command(R"({"sensor":false})", kRev2);
    ASSERT_FALSE(unknown);
    EXPECT_EQ(unknown.error()[0].field, "sensor");

    const auto text = parse_rail_command(R"({"sensors":"off"})", kRev2);
    ASSERT_FALSE(text);
    EXPECT_EQ(text.error()[0].field, "sensors");

    const auto broken = parse_rail_command("sensors off", kRev2);
    ASSERT_FALSE(broken);
    EXPECT_TRUE(broken.error()[0].field.empty());
    EXPECT_FALSE(broken.error()[0].message.empty());
}

TEST(RailCommand, DisplayRefreshOnlyWithADisplay)
{
    const auto c = parse_rail_command(R"({"display_refresh":true})", kRev1);
    ASSERT_FALSE(c);
    EXPECT_EQ(c.error()[0].field, "display_refresh");
    EXPECT_EQ(c.error()[0].message, "this board has no display");

    // The rails themselves are on revision 1.0 as well.
    EXPECT_TRUE(parse_rail_command(R"({"sensors":false,"qwiic":true})", kRev1));
}

TEST(RailCommand, EachSwitchedSupplyOnlyOnTheBoardThatHasIt)
{
    // Revision 2.0 has the radar's 5 V where 1.0 has the Qwiic rail (2026-12-09).
    const auto qwiic = parse_rail_command(R"({"qwiic":true})", kRev2);
    ASSERT_FALSE(qwiic);
    EXPECT_EQ(qwiic.error()[0].field, "qwiic");
    EXPECT_EQ(qwiic.error()[0].message, "this board has no Qwiic rail");

    const auto radar = parse_rail_command(R"({"radar":true})", kRev1);
    ASSERT_FALSE(radar);
    EXPECT_EQ(radar.error()[0].field, "radar");
    EXPECT_EQ(radar.error()[0].message, "this board has no radar supply");
}

TEST(RailCommand, NoRailsOnABoardThisFirmwareDoesNotKnow)
{
    const auto c = parse_rail_command(R"({"sensors":false,"qwiic":true})", kUnknownBoard);
    ASSERT_FALSE(c);
    ASSERT_EQ(c.error().size(), 2u);
    EXPECT_EQ(c.error()[0].field, "sensors");
    EXPECT_EQ(c.error()[1].field, "qwiic");
}

TEST(RailCommand, WireTestNeedsAnEmptyRadarConnector)
{
    constexpr std::string_view kTest = R"({"radar_wire_test":true})";
    const auto old = parse_rail_command(kTest, kRev1);
    ASSERT_FALSE(old);
    EXPECT_EQ(old.error()[0].message, "this board has no radar connector");
    const auto fitted = parse_rail_command(kTest, kRev2);
    ASSERT_FALSE(fitted);
    EXPECT_EQ(fitted.error()[0].field, "radar_wire_test");

    RailFeatures empty = kRev2;
    empty.no_radar = true;
    const auto test = parse_rail_command(kTest, empty);
    ASSERT_TRUE(test);
    EXPECT_TRUE(test->radar_wire_test);
    EXPECT_FALSE(test->radar);
    EXPECT_FALSE(parse_rail_command(R"({"radar_wire_test":1})", empty));
    const auto off = parse_rail_command(R"({"radar_wire_test":false})", kRev2);
    ASSERT_TRUE(off);
    EXPECT_FALSE(off->radar_wire_test);
    EXPECT_EQ(settings::rails_json(true, std::nullopt, false, false, "3.0A", {}, "open"),
              R"({"result":"applied","sensors":true,"radar":false,"source":"3.0A","radar_wire_test":"open"})");
}

TEST(RailCommand, Answer)
{
    EXPECT_EQ(settings::rails_json(false, true, std::nullopt, false),
              R"({"result":"applied","sensors":false,"qwiic":true})");
    EXPECT_EQ(settings::rails_json(true, std::nullopt, false, true),
              R"({"result":"applied","sensors":true,"radar":false,"display_refresh":true})");
    EXPECT_EQ(settings::rails_json(true, std::nullopt, std::nullopt, false), R"({"result":"applied","sensors":true})");
    // A refused command is answered like a refused configuration command.
    const auto c = parse_rail_command(R"({"radar":"on"})", kRev2);
    ASSERT_FALSE(c);
    EXPECT_EQ(settings::config_result_json("refused", {}, c.error()),
              R"({"result":"refused","errors":[{"field":"radar","message":"must be true or false"}]})");
}

TEST(RailCommand, GasSilentTestOnlyWhereTheCutOffExists)
{
    RailFeatures board = kRev2;
    board.gas_latch = true;
    const auto on = parse_rail_command(R"({"gas_silent":true})", board);
    ASSERT_TRUE(on);
    EXPECT_EQ(on->gas_silent, true);
    EXPECT_FALSE(on->sensors);
    EXPECT_EQ(parse_rail_command(R"({"gas_silent":false})", board)->gas_silent, false);
    EXPECT_FALSE(parse_rail_command("{}", board)->gas_silent);
    EXPECT_FALSE(parse_rail_command(R"({"gas_silent":1})", board));
    const auto rev1 = parse_rail_command(R"({"gas_silent":true})", kRev1);
    ASSERT_FALSE(rev1);
    EXPECT_EQ(rev1.error()[0].message, "this board has no supply cut-off for the gas sensor");
}

TEST(RailCommand, CutOffTestsOnlyWithTheInputCurrentReading)
{
    RailFeatures board = kRev2;
    board.input_current = true;
    const auto cut = parse_rail_command(R"({"cut_off":true})", board);
    ASSERT_TRUE(cut);
    EXPECT_TRUE(cut->cut_off);
    EXPECT_FALSE(parse_rail_command(R"({"cut_off":false})", board)->cut_off);
    EXPECT_FALSE(parse_rail_command("{}", board)->cut_off);
    const auto limit = parse_rail_command(R"({"input_limit_ma":50})", board);
    ASSERT_TRUE(limit);
    EXPECT_EQ(limit->input_limit_ma, 50);
    for (const char *json : {R"({"input_limit_ma":9})", R"({"input_limit_ma":1101})", R"({"input_limit_ma":-50})",
                             R"({"input_limit_ma":65586})", R"({"input_limit_ma":"50"})",
                             R"({"input_limit_ma":50.5})", R"({"cut_off":1})"}) {
        EXPECT_FALSE(parse_rail_command(json, board)) << json;
    }
    EXPECT_FALSE(parse_rail_command(R"({"cut_off":true})", kRev1));
    EXPECT_FALSE(parse_rail_command(R"({"input_limit_ma":50})", kRev1));
}

TEST(RailCommand, NoSupplyGoesOnAfterACutOff)
{
    RailFeatures board = kRev2;
    board.loads_held = true;
    for (const char *json : {R"({"sensors":true})", R"({"radar":true})"}) {
        EXPECT_FALSE(parse_rail_command(json, board)) << json;
    }
    EXPECT_TRUE(parse_rail_command(R"({"sensors":false,"radar":false})", board));
}

TEST(RailCommand, NoCommandBringsBackASupplyThatIsHeldOff)
{
    RailFeatures board = kRev2;
    board.sensor_latch = "gas_silent";
    const auto on = parse_rail_command(R"({"sensors":true})", board);
    ASSERT_FALSE(on);
    EXPECT_EQ(on.error()[0].field, "sensors");
    EXPECT_FALSE(parse_rail_command(R"({"radar":true})", board));
    EXPECT_TRUE(parse_rail_command(R"({"sensors":false,"radar":false})", board));
    EXPECT_TRUE(parse_rail_command("{}", board));
    EXPECT_EQ(settings::rails_json(false, std::nullopt, false, false, "3.0A", "gas_silent"),
              R"({"result":"applied","sensors":false,"radar":false,"source":"3.0A","sensor_supply_latch":"gas_silent"})");
}

TEST(RailCommand, RadarOnlyWhenTheSourceOffersEnough)  // board/source_current.h
{
    RailFeatures weak = kRev2;
    weak.radar_power = false;
    weak.source = "default";
    const auto on = parse_rail_command(R"({"radar":true})", weak);
    ASSERT_FALSE(on.has_value());
    EXPECT_EQ(on.error().front().field, "radar");
    EXPECT_EQ(on.error().front().message, "the USB-C source offers default; radar requires radar_installed on and 3 A USB-C or a dedicated USB-A charger");
    const auto off = parse_rail_command(R"({"radar":false})", weak);
    ASSERT_TRUE(off.has_value());
    EXPECT_EQ(off->radar, false);
    EXPECT_TRUE(parse_rail_command(R"({"sensors":true})", weak).has_value());
}

TEST(RailCommand, RadarLeftOutOnAWeakCharger)  // board/load_plan.h
{
    RailFeatures weak = kRev2;
    weak.radar_power = false;
    weak.radar_left_out = true;
    const auto on = parse_rail_command(R"({"radar":true})", weak);
    ASSERT_FALSE(on.has_value());
    EXPECT_EQ(on.error().front().message, "left out: the USB-A charger is too weak for the radar");
    EXPECT_TRUE(parse_rail_command(R"({"radar":false})", weak).has_value());
}

TEST(RailCommand, AnswerWithTheSource)
{
    EXPECT_EQ(settings::rails_json(true, std::nullopt, false, true, "1.5A"),
              R"({"result":"applied","sensors":true,"radar":false,"source":"1.5A","display_refresh":true})");
}
