// The ADC's frames of ten milliseconds (board/adc_frame.h).
#include <vector>

#include <gmock/gmock.h>
#include <gtest/gtest.h>

#include "board/adc_frame.h"

namespace {

using board::AdcFrame;
using board::parse_adc_frame;
using testing::ElementsAre;

constexpr uint32_t kCc = 1;
constexpr uint32_t kInput = 2;

constexpr uint32_t word(uint32_t channel, uint32_t raw) { return (channel << 13) | raw; }

TEST(AdcFrame, TheNewestFourCcReadingsAndTheRangeOfTheCurrent)
{
    std::vector<uint32_t> words;
    for (uint32_t i = 0; i < board::kAdcFrame; ++i) {
        const bool input = i % (2 * board::kAdcPatternEach) < board::kAdcPatternEach;
        words.push_back(input ? word(kInput, 400) : word(kCc, 2000 + i));
    }
    words[48] = word(kInput, 1000);  // a spike in one reading
    words[49] = word(kInput, 100);
    const AdcFrame f = parse_adc_frame(words, kCc, kInput);
    // The frame ends in the middle of a pattern: 96 to 99 are the current, 92 to 95 the last CC.
    EXPECT_EQ(f.cc_count, 4u);
    EXPECT_THAT(f.cc, ElementsAre(2092, 2093, 2094, 2095));
    EXPECT_EQ(f.input_count, 52u);
    EXPECT_EQ(f.input_min, 100);
    EXPECT_EQ(f.input_max, 1000);
    EXPECT_EQ(f.input_mean(), 406);  // (50 * 400 + 1100) / 52 = 405.8
}

TEST(AdcFrame, MissingReadingsAreNotZeroVolts)
{
    const AdcFrame none = parse_adc_frame({}, kCc, kInput);
    EXPECT_EQ(none.cc_count, 0u);
    EXPECT_EQ(none.input_count, 0u);
    EXPECT_EQ(none.input_mean(), 0);

    const std::vector<uint32_t> three{word(kCc, 5), word(kCc, 6), word(kCc, 7)};
    const AdcFrame f = parse_adc_frame(three, kCc, kInput);
    EXPECT_EQ(f.cc_count, 3u);  // not a complete poll: CcPoll::reading() then gives Unknown
    EXPECT_EQ(f.input_count, 0u);
}

TEST(AdcFrame, OtherChannelsAndUnusedBitsAreIgnored)
{
    const std::vector<uint32_t> words{word(5, 4095), word(kCc, 4095) | 0xFFFE1000U, word(kInput, 0)};
    const AdcFrame f = parse_adc_frame(words, kCc, kInput);
    ASSERT_EQ(f.cc_count, 1u);
    EXPECT_EQ(f.cc[0], 4095);
    EXPECT_EQ(f.input_count, 1u);
    EXPECT_EQ(f.input_max, 0);
}

}  // namespace
