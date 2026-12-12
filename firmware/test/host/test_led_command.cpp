#include <string>
#include <utility>

#include <gtest/gtest.h>

#include "settings/led_command.h"

using settings::LedMode;
using settings::parse_led_mode;

TEST(LedMode, TakesEachMode)
{
    for (const auto &[text, mode] : {std::pair{"status", LedMode::Status}, std::pair{"off", LedMode::Off},
                                     std::pair{"red", LedMode::Red}, std::pair{"green", LedMode::Green},
                                     std::pair{"blue", LedMode::Blue}, std::pair{"white", LedMode::White}}) {
        const auto m = parse_led_mode(text, true);
        ASSERT_TRUE(m) << text;
        EXPECT_EQ(*m, mode) << text;
        EXPECT_EQ(settings::to_string(mode), text);
    }
}

TEST(LedMode, IgnoresSpaceRoundTheName)
{
    EXPECT_EQ(parse_led_mode(" green\n", true), LedMode::Green);
    EXPECT_EQ(parse_led_mode("status\r\n", true), LedMode::Status);
}

TEST(LedMode, RefusesOtherText)
{
    for (const char *text : {"yellow", "Green", "", "  ", "{\"mode\":\"green\"}", "gre en"}) {
        const auto m = parse_led_mode(text, true);
        ASSERT_FALSE(m) << text;
        EXPECT_EQ(m.error(), R"(the mode must be "status", "off", "red", "green", "blue" or "white")");
    }
}

TEST(LedMode, NotOnABoardThisFirmwareDoesNotKnow)
{
    const auto m = parse_led_mode("red", false);
    ASSERT_FALSE(m);
    EXPECT_EQ(m.error(), "this board's revision is not known to this firmware");
}

TEST(LedMode, Answer)
{
    EXPECT_EQ(settings::led_json(LedMode::Green), R"({"result":"applied","mode":"green"})");
    EXPECT_EQ(settings::led_json(LedMode::Status), R"({"result":"applied","mode":"status"})");
}
