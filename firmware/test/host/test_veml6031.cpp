#include <algorithm>
#include <cstdint>
#include <initializer_list>
#include <span>
#include <vector>

#include <gmock/gmock.h>
#include <gtest/gtest.h>

#include "mock_i2c_bus.h"
#include "sensors/veml6031.h"

using sensors::I2cError;
using sensors::I2cResult;
using sensors::LightMean;
using sensors::LightSample;
using sensors::SensorError;
using sensors::Veml6031;
using sensors::Veml6031Range;
using sensors::Veml6031Raw;
using sensors::VemlGain;
using sensors::VemlIntegration;
using sensors::VemlRange;
using sensors::VemlRangeSetting;
using ::testing::_;
using ::testing::InSequence;
using ::testing::Return;
using ::testing::SizeIs;
using ::testing::StrictMock;

namespace {

auto respond(std::initializer_list<uint8_t> bytes)
{
    return [data = std::vector<uint8_t>(bytes)](uint8_t, std::span<const uint8_t>, std::span<uint8_t> rx) {
        std::copy(data.begin(), data.end(), rx.begin());
        return I2cResult{};
    };
}

const I2cResult kOk{};
constexpr uint8_t kAddr = 0x29;

class Veml6031Test : public ::testing::Test {
protected:
    // Expects a word read of `reg` and answers `low`, `high`.
    void expect_word(uint8_t reg, uint8_t low, uint8_t high)
    {
        EXPECT_CALL(bus, write_read(kAddr, Bytes({reg}), SizeIs(2))).WillOnce(respond({low, high}));
    }

    StrictMock<MockI2cBus> bus;
    Veml6031 veml{bus};
};

constexpr VemlRange kLeast{true, VemlGain::X0_5, VemlIntegration::Ms50};
constexpr VemlRange kMost{false, VemlGain::X2, VemlIntegration::Ms400};

}  // namespace

// --- Registers ---------------------------------------------------------------------------------

TEST(Veml6031Registers, ConfigurationBytesAsInTheDatasheet)
{
    // ALS_IT 50 ms = 0b100 in bits 6:4, active force mode (bit 3), on (bit 0 = 0).
    EXPECT_EQ(Veml6031::conf0(kLeast), 0x48);
    EXPECT_EQ(Veml6031::conf0(kMost), 0x78);  // 400 ms = 0b111
    EXPECT_EQ(Veml6031::conf0({false, VemlGain::X1, VemlIntegration::Ms100}), 0x58);
    EXPECT_EQ(Veml6031::conf0({false, VemlGain::X1, VemlIntegration::Ms200}), 0x68);
    // Quarter photodiode (bit 6), gain x0.5 = 0b11 in bits 4:3, ALS_CAL (bit 0), on (bit 7 = 0).
    EXPECT_EQ(Veml6031::conf1(kLeast), 0x40 | 0x18 | 0x01);
    EXPECT_EQ(Veml6031::conf1(kMost), 0x08 | 0x01);  // x2 = 0b01
    EXPECT_EQ(Veml6031::conf1({false, VemlGain::X1, VemlIntegration::Ms100}), 0x01);  // x1 = 0b00
    EXPECT_EQ(Veml6031::conf1({false, VemlGain::X0_66, VemlIntegration::Ms100}), 0x11);  // x0.66 = 0b10
}

TEST(Veml6031Registers, ResolutionTable)
{
    EXPECT_EQ(sensors::resolution_e4(kMost), 26u);   // 0.0026 lx
    EXPECT_EQ(sensors::resolution_e4({false, VemlGain::X0_5, VemlIntegration::Ms50}), 822u);
    EXPECT_EQ(sensors::resolution_e4(kLeast), 3288u);  // a quarter photodiode: 4 times
    EXPECT_EQ(sensors::resolution_e4(sensors::kIrReferenceRange), 205u);
    EXPECT_EQ(sensors::max_measure_ms(VemlIntegration::Ms50), 60u);
    EXPECT_EQ(sensors::max_measure_ms(VemlIntegration::Ms400), 480u);
}

TEST_F(Veml6031Test, CheckIdAcceptsTheVeml6031x00)
{
    expect_word(0x14, 0x01, 0x00);
    EXPECT_TRUE(veml.check_id());
}

TEST_F(Veml6031Test, CheckIdRefusesAnotherPart)
{
    expect_word(0x14, 0x46, 0x00);
    EXPECT_EQ(veml.check_id().error(), SensorError::UnexpectedId);
}

TEST_F(Veml6031Test, CheckIdReportsABusError)
{
    EXPECT_CALL(bus, write_read(kAddr, _, _)).WillOnce(Return(std::unexpected(I2cError::Nack)));
    EXPECT_EQ(veml.check_id().error(), SensorError::Nack);
}

TEST_F(Veml6031Test, StartFollowsVishaysSequence)
{
    InSequence order;
    // Configured while shut down, both halves in one write.
    EXPECT_CALL(bus, write(kAddr, Bytes({0x00, 0x49, 0xD8}))).WillOnce(Return(kOk));
    // Switched on: ALS_ON_0 and ALS_ON_1 together.
    EXPECT_CALL(bus, write(kAddr, Bytes({0x00, 0x48, 0x58}))).WillOnce(Return(kOk));
    // Then the calibration bit.
    EXPECT_CALL(bus, write(kAddr, Bytes({0x00, 0x48, 0x59}))).WillOnce(Return(kOk));
    expect_word(0x17, 0x00, 0x00);
    EXPECT_TRUE(veml.start(kLeast));

    // The range is already set: the trigger alone.
    EXPECT_CALL(bus, write(kAddr, Bytes({0x00, 0x4C, 0x59}))).WillOnce(Return(kOk));
    EXPECT_TRUE(veml.trigger(kLeast));
}

TEST_F(Veml6031Test, StartStopsAtTheFirstFailure)
{
    EXPECT_CALL(bus, write(kAddr, _)).WillOnce(Return(std::unexpected(I2cError::Timeout)));
    EXPECT_EQ(veml.start(kLeast).error(), SensorError::Timeout);
}

TEST_F(Veml6031Test, ANewRangeIsWrittenBeforeTheTrigger)
{
    InSequence order;
    EXPECT_CALL(bus, write(kAddr, Bytes({0x00, 0x78, 0x09}))).WillOnce(Return(kOk));
    EXPECT_CALL(bus, write(kAddr, Bytes({0x00, 0x7C, 0x09}))).WillOnce(Return(kOk));
    EXPECT_TRUE(veml.trigger(kMost));
    // Same range again: trigger only.
    EXPECT_CALL(bus, write(kAddr, Bytes({0x00, 0x7C, 0x09}))).WillOnce(Return(kOk));
    EXPECT_TRUE(veml.trigger(kMost));
}

TEST_F(Veml6031Test, AFailedRangeWriteIsWrittenAgainNextTime)
{
    InSequence order;
    EXPECT_CALL(bus, write(kAddr, Bytes({0x00, 0x78, 0x09}))).WillOnce(Return(std::unexpected(I2cError::Nack)));
    EXPECT_EQ(veml.trigger(kMost).error(), SensorError::Nack);
    EXPECT_CALL(bus, write(kAddr, Bytes({0x00, 0x78, 0x09}))).WillOnce(Return(kOk));
    EXPECT_CALL(bus, write(kAddr, Bytes({0x00, 0x7C, 0x09}))).WillOnce(Return(kOk));
    EXPECT_TRUE(veml.trigger(kMost));
}

TEST_F(Veml6031Test, ShutDownSetsBothShutdownBits)
{
    EXPECT_CALL(bus, write(kAddr, Bytes({0x00, 0x01, 0x80}))).WillOnce(Return(kOk));
    EXPECT_TRUE(veml.shut_down());
}

TEST_F(Veml6031Test, ReadTakesBothChannelsOnceReady)
{
    InSequence order;
    expect_word(0x17, 0x08, 0x00);
    expect_word(0x10, 0x34, 0x12);  // little endian
    expect_word(0x12, 0xFF, 0xFF);
    const auto raw = veml.read();
    ASSERT_TRUE(raw);
    EXPECT_EQ(raw->als, 0x1234);
    EXPECT_EQ(raw->ir, 0xFFFF);
}

TEST_F(Veml6031Test, ReadIsNotReadyWithoutTheDataReadyFlag)
{
    expect_word(0x17, 0x00, 0x00);
    EXPECT_EQ(veml.read().error(), SensorError::NotReady);
}

// --- Automatic range ---------------------------------------------------------------------------

TEST(Veml6031Range, AutomaticLadderStartsLeastSensitiveAndStepsAtMostTwo)
{
    const Veml6031Range range;
    ASSERT_EQ(range.rungs(), 10u);
    EXPECT_EQ(range.current(), kLeast);
    EXPECT_EQ(range.rung(9), kMost);
    for (std::size_t i = 1; i < range.rungs(); ++i) {
        const uint32_t coarse = sensors::resolution_e4(range.rung(i - 1));
        const uint32_t fine = sensors::resolution_e4(range.rung(i));
        EXPECT_GT(coarse, fine) << i;
        // Smaller than the band's 55000 / 25000 = 2.2 (the table's rounding leaves 2.01 at most).
        EXPECT_LT(coarse * 100, fine * 202) << i;
    }
}

TEST(Veml6031Range, PartlyFixedLaddersRunOverTheOtherSetting)
{
    const Veml6031Range gain_fixed(VemlRangeSetting{.gain = VemlGain::X1, .integration = {}});
    ASSERT_EQ(gain_fixed.rungs(), 4u);
    EXPECT_EQ(gain_fixed.rung(0), (VemlRange{false, VemlGain::X1, VemlIntegration::Ms50}));
    EXPECT_EQ(gain_fixed.rung(3), (VemlRange{false, VemlGain::X1, VemlIntegration::Ms400}));

    const Veml6031Range time_fixed(VemlRangeSetting{.gain = {}, .integration = VemlIntegration::Ms200});
    ASSERT_EQ(time_fixed.rungs(), 4u);
    EXPECT_EQ(time_fixed.rung(0), (VemlRange{false, VemlGain::X0_5, VemlIntegration::Ms200}));
    EXPECT_EQ(time_fixed.rung(3), (VemlRange{false, VemlGain::X2, VemlIntegration::Ms200}));

    Veml6031Range fixed(VemlRangeSetting{.gain = VemlGain::X2, .integration = VemlIntegration::Ms100});
    ASSERT_EQ(fixed.rungs(), 1u);
    EXPECT_FALSE(fixed.update({0, 0}));
    EXPECT_FALSE(fixed.update({0xFFFF, 0}));
    EXPECT_EQ(fixed.current(), (VemlRange{false, VemlGain::X2, VemlIntegration::Ms100}));
}

TEST(Veml6031Range, FromTheSettings)
{
    sensors::SensorSettings s;
    EXPECT_EQ(sensors::range_setting(s), VemlRangeSetting{});
    s.veml6031_gain = sensors::LightGain::X0_5;
    s.veml6031_integration = sensors::LightIntegration::Ms400;
    EXPECT_EQ(sensors::range_setting(s), (VemlRangeSetting{VemlGain::X0_5, VemlIntegration::Ms400}));
    s.veml6031_gain = sensors::LightGain::X2;
    s.veml6031_integration = sensors::LightIntegration::Auto;
    EXPECT_EQ(sensors::range_setting(s), (VemlRangeSetting{VemlGain::X2, std::nullopt}));
    s.veml6031_gain = sensors::LightGain::Auto;
    s.veml6031_integration = sensors::LightIntegration::Ms50;
    EXPECT_EQ(sensors::range_setting(s), (VemlRangeSetting{std::nullopt, VemlIntegration::Ms50}));
}

TEST(Veml6031Range, DarknessGoesStraightToTheMostSensitiveRange)
{
    Veml6031Range range;
    EXPECT_TRUE(range.update({3, 1}));
    EXPECT_EQ(range.current(), kMost);
    EXPECT_FALSE(range.update({0, 0}));  // nothing more sensitive
}

TEST(Veml6031Range, InsideTheBandItStays)
{
    Veml6031Range range;
    EXPECT_FALSE(range.update({25'000, 100}));
    EXPECT_FALSE(range.update({55'000, 100}));
    EXPECT_FALSE(range.update({100, 40'000}));  // the larger channel counts
    EXPECT_EQ(range.current(), kLeast);
}

TEST(Veml6031Range, ALevelOutsideTheBandLandsInsideIt)
{
    // From either end of the ladder, every reading of 0 .. 65534 counts lands on a rung at which the
    // same light gives 25000 .. 55000 counts, or on the end of the ladder that is nearest to that.
    const Veml6031Range ladder;
    for (const bool from_most_sensitive : {false, true}) {
        for (uint32_t counts = 0; counts < 0xFFFF; counts += 7) {
            Veml6031Range range;
            if (from_most_sensitive) {
                range.update({0, 0});
            }
            const uint64_t light = uint64_t{counts} * sensors::resolution_e4(range.current());
            range.update({static_cast<uint16_t>(counts), 0});
            const uint64_t now = light / sensors::resolution_e4(range.current());
            const bool least = range.current() == ladder.rung(0);
            const bool most = range.current() == ladder.rung(9);
            EXPECT_TRUE((least || now >= 25'000 || most) && (most || now <= 55'000 || least))
                << from_most_sensitive << " " << counts;
            EXPECT_TRUE(least || now <= 55'000) << from_most_sensitive << " " << counts;
        }
    }
}

TEST(Veml6031Range, BrightLightStepsDownJustFarEnough)
{
    Veml6031Range range;
    range.update({0, 0});  // most sensitive: x2 / 400 ms, whole photodiode
    // 60000 counts there are 156 lx: x1 / 400 ms (0.0051 lx per count) reads 30588.
    EXPECT_TRUE(range.update({60'000, 0}));
    EXPECT_EQ(range.current(), (VemlRange{false, VemlGain::X1, VemlIntegration::Ms400}));
    // Dimmer, 10000 counts there (51 lx): x2 reads 19615, under the band but the most sensitive.
    EXPECT_TRUE(range.update({10'000, 0}));
    EXPECT_EQ(range.current(), kMost);
}

TEST(Veml6031Range, SaturationGoesBackToTheLeastSensitiveRange)
{
    Veml6031Range range;
    range.update({0, 0});
    ASSERT_EQ(range.current(), kMost);
    EXPECT_TRUE(range.update({0xFFFF, 1000}));
    EXPECT_EQ(range.current(), kLeast);
    range.update({0, 0});
    EXPECT_TRUE(range.update({1000, 0xFFFF}));  // a saturated IR channel as well
    EXPECT_EQ(range.current(), kLeast);
    EXPECT_FALSE(range.update({0xFFFF, 0}));  // already there
}

TEST(Veml6031Range, RestartGoesBackToTheLeastSensitiveRange)
{
    Veml6031Range range;
    range.update({0, 0});
    range.restart();
    EXPECT_EQ(range.current(), kLeast);
}

// --- Values ------------------------------------------------------------------------------------

TEST(Veml6031Values, SampleScalesBothChannelsAndDropsSaturatedOnes)
{
    const LightSample s = sensors::to_sample(kMost, {10'000, 5'000});
    EXPECT_EQ(s.visible_e4, 260'000u);  // 26 lx
    EXPECT_EQ(s.ir_e4, 130'000u);
    const LightSample sat = sensors::to_sample(kLeast, {0xFFFF, 0xFFFF});
    EXPECT_FALSE(sat.visible_e4);
    EXPECT_FALSE(sat.ir_e4);
    // The largest value that fits: 65534 * 0.3288 lx.
    EXPECT_EQ(sensors::to_sample(kLeast, {0xFFFE, 0}).visible_e4, 0xFFFEu * 3288u);
}

TEST(Veml6031Values, MeanOfAWindow)
{
    LightMean mean;
    EXPECT_FALSE(mean.illuminance_mlx());
    EXPECT_FALSE(mean.ir_mcounts());
    EXPECT_FALSE(mean.ir_ratio_milli());

    mean.add(sensors::to_sample(kMost, {10'000, 5'000}));                         // 26 lx, IR 13 lx-units
    mean.add(sensors::to_sample(sensors::kIrReferenceRange, {1'000, 1'000}));     // 20.5 lx, IR 1000 counts
    EXPECT_EQ(mean.count(), 2u);
    EXPECT_EQ(mean.illuminance_mlx(), 23'250u);
    // IR: (130000 + 205000) / 2 / 205 counts at the reference range = 817.073 counts.
    EXPECT_EQ(mean.ir_mcounts(), 817'073u);
    // Ratio of the sums: 335000 / 465000.
    EXPECT_EQ(mean.ir_ratio_milli(), 720u);
}

TEST(Veml6031Values, SaturatedChannelsLeaveOnlyTheirOwnValuesOut)
{
    LightMean mean;
    mean.add(sensors::to_sample(kMost, {1'000, 0xFFFF}));  // IR saturated: no IR, no ratio
    EXPECT_EQ(mean.illuminance_mlx(), 2'600u);
    EXPECT_FALSE(mean.ir_mcounts());
    EXPECT_FALSE(mean.ir_ratio_milli());
    mean.add(sensors::to_sample(kLeast, {0xFFFF, 100}));  // visible saturated: IR only
    EXPECT_EQ(mean.count(), 1u);
    EXPECT_EQ(mean.illuminance_mlx(), 2'600u);
    EXPECT_EQ(mean.ir_mcounts(), 1'603'902u);  // 100 * 3288 / 205
    EXPECT_FALSE(mean.ir_ratio_milli());
}

TEST(Veml6031Values, NoRatioInDarkness)
{
    LightMean mean;
    mean.add(sensors::to_sample(kMost, {0, 0}));
    EXPECT_EQ(mean.illuminance_mlx(), 0u);
    EXPECT_EQ(mean.ir_mcounts(), 0u);
    EXPECT_FALSE(mean.ir_ratio_milli());
}
