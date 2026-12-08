#include <string>
#include <string_view>

#include <gtest/gtest.h>

#include "settings/rail_command.h"

using settings::parse_rail_command;
using settings::RailFeatures;

namespace {

constexpr RailFeatures kRev2{.rails = true, .display = true};
constexpr RailFeatures kRev1{.rails = true, .display = false};
constexpr RailFeatures kUnknownBoard{.rails = false, .display = false};

}  // namespace

TEST(RailCommand, SwitchesTheFieldsSentAndLeavesTheOthers)
{
    const auto off = parse_rail_command(R"({"sensors":false})", kRev2);
    ASSERT_TRUE(off);
    EXPECT_EQ(off->sensors, false);
    EXPECT_FALSE(off->qwiic);
    EXPECT_FALSE(off->display_refresh);

    const auto qwiic = parse_rail_command(R"({"qwiic":true})", kRev2);
    ASSERT_TRUE(qwiic);
    EXPECT_FALSE(qwiic->sensors);
    EXPECT_EQ(qwiic->qwiic, true);

    const auto all = parse_rail_command(R"({"sensors":true,"qwiic":false,"display_refresh":true})", kRev2);
    ASSERT_TRUE(all);
    EXPECT_EQ(all->sensors, true);
    EXPECT_EQ(all->qwiic, false);
    EXPECT_TRUE(all->display_refresh);
}

TEST(RailCommand, AnEmptyObjectOnlyAsks)
{
    const auto ask = parse_rail_command("{}", kRev2);
    ASSERT_TRUE(ask);
    EXPECT_FALSE(ask->sensors);
    EXPECT_FALSE(ask->qwiic);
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
    const auto c = parse_rail_command(R"({"sensors":false,"qwiic":1})", kRev2);
    ASSERT_FALSE(c);
    ASSERT_EQ(c.error().size(), 1u);
    EXPECT_EQ(c.error()[0].field, "qwiic");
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

TEST(RailCommand, NoRailsOnABoardThisFirmwareDoesNotKnow)
{
    const auto c = parse_rail_command(R"({"sensors":false,"qwiic":true})", kUnknownBoard);
    ASSERT_FALSE(c);
    ASSERT_EQ(c.error().size(), 2u);
    EXPECT_EQ(c.error()[0].field, "sensors");
    EXPECT_EQ(c.error()[1].field, "qwiic");
}

TEST(RailCommand, Answer)
{
    EXPECT_EQ(settings::rails_json(false, true, false), R"({"result":"applied","sensors":false,"qwiic":true})");
    EXPECT_EQ(settings::rails_json(true, false, true),
              R"({"result":"applied","sensors":true,"qwiic":false,"display_refresh":true})");
    // A refused command is answered like a refused configuration command.
    const auto c = parse_rail_command(R"({"qwiic":"on"})", kRev2);
    ASSERT_FALSE(c);
    EXPECT_EQ(settings::config_result_json("refused", {}, c.error()),
              R"({"result":"refused","errors":[{"field":"qwiic","message":"must be true or false"}]})");
}
