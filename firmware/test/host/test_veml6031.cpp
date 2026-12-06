#include <algorithm>
#include <cstdint>
#include <initializer_list>
#include <span>
#include <string>
#include <vector>

#include <gmock/gmock.h>
#include <gtest/gtest.h>

#include "mock_i2c_bus.h"
#include "sensors/light_schedule.h"
#include "sensors/veml6031.h"

using sensors::I2cError;
using sensors::I2cResult;
using sensors::LightMean;
using sensors::LightSchedule;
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
    // Derived from 0.6574 lx (x2, 6.25 ms, a quarter photodiode) / 256, in nano-lux.
    EXPECT_EQ(sensors::resolution_nlx(kMost), 2'567'969u);  // 0.0026 lx in the table
    EXPECT_EQ(sensors::resolution_nlx({false, VemlGain::X0_5, VemlIntegration::Ms50}), 82'175'000u);
    EXPECT_EQ(sensors::resolution_nlx(kLeast), 328'700'000u);  // a quarter photodiode: 4 times
    EXPECT_EQ(sensors::resolution_nlx(sensors::kIrReferenceRange), 20'543'750u);
    EXPECT_EQ(sensors::max_measure_ms(VemlIntegration::Ms50), 60u);
    EXPECT_EQ(sensors::max_measure_ms(VemlIntegration::Ms400), 480u);
}

// Every range against the datasheet's tables 11 and 12 (rev. 1.4), which round to four decimals.
TEST(Veml6031Registers, ResolutionMatchesTheDatasheetToItsLastDigit)
{
    // [integration 50, 100, 200, 400 ms][gain x0.5, x0.66, x1, x2], whole photodiode, in 1e-4 lx.
    constexpr int kWhole[4][4] = {{822, 623, 411, 205}, {411, 311, 205, 103}, {205, 156, 103, 51}, {103, 78, 51, 26}};
    // A quarter photodiode (table 12), same order.
    constexpr int kQuarter[4][4] = {
        {3287, 2490, 1644, 822}, {1644, 1245, 822, 411}, {822, 623, 411, 205}, {411, 311, 205, 103}};
    for (int i = 0; i < 4; ++i) {
        for (int g = 0; g < 4; ++g) {
            for (const bool quarter : {false, true}) {
                const VemlRange range{quarter, static_cast<VemlGain>(g), static_cast<VemlIntegration>(i)};
                const double table = (quarter ? kQuarter : kWhole)[i][g] * 1e-4;
                EXPECT_NEAR(sensors::resolution_nlx(range) * 1e-9, table, 0.5e-4 + 1e-9) << i << g << quarter;
            }
        }
    }
}

TEST(Veml6031Registers, NeighbouringRangesAreExactMultiples)
{
    // Halving the integration time doubles the resolution, to the rounding of one nano-lux, so the
    // same light reads the same after a range change.
    for (int g = 0; g < 4; ++g) {
        for (int i = 1; i < 4; ++i) {
            const auto longer =
                sensors::resolution_nlx({false, static_cast<VemlGain>(g), static_cast<VemlIntegration>(i)});
            const auto shorter =
                sensors::resolution_nlx({false, static_cast<VemlGain>(g), static_cast<VemlIntegration>(i - 1)});
            EXPECT_NEAR(static_cast<double>(shorter), 2.0 * longer, 1.0) << g << i;
        }
    }
    const auto at = [](bool quarter, VemlGain gain) {
        return static_cast<double>(sensors::resolution_nlx({quarter, gain, VemlIntegration::Ms100}));
    };
    EXPECT_NEAR(at(false, VemlGain::X1), 2.0 * at(false, VemlGain::X2), 1.0);
    EXPECT_NEAR(at(false, VemlGain::X0_5), 4.0 * at(false, VemlGain::X2), 1.0);
    EXPECT_NEAR(at(false, VemlGain::X0_66), 2.0 / 0.66 * at(false, VemlGain::X2), 1.0);
    EXPECT_NEAR(at(true, VemlGain::X2), 4.0 * at(false, VemlGain::X2), 1.0);
    // The same light, 25680 counts at x2 / 400 ms, gives the same lux at x1 / 400 ms (12840 counts).
    const auto a = sensors::to_sample(kMost, {25'680, 0}).visible_ulx;
    const auto b = sensors::to_sample({false, VemlGain::X1, VemlIntegration::Ms400}, {12'840, 0}).visible_ulx;
    ASSERT_TRUE(a && b);
    EXPECT_NEAR(static_cast<double>(*a), static_cast<double>(*b), 1.0);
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
        const uint64_t coarse = sensors::resolution_nlx(range.rung(i - 1));
        const uint64_t fine = sensors::resolution_nlx(range.rung(i));
        EXPECT_GT(coarse, fine) << i;
        // At most 2, smaller than the band's 55000 / 25000 = 2.2.
        EXPECT_LE(coarse, fine * 2 + 1) << i;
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
            const uint64_t light = uint64_t{counts} * sensors::resolution_nlx(range.current());
            range.update({static_cast<uint16_t>(counts), 0});
            const uint64_t now = light / sensors::resolution_nlx(range.current());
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
    EXPECT_EQ(s.visible_ulx, 25'679'690u);  // 25.68 lx
    EXPECT_EQ(s.ir_ulx, 12'839'845u);
    const LightSample sat = sensors::to_sample(kLeast, {0xFFFF, 0xFFFF});
    EXPECT_FALSE(sat.visible_ulx);
    EXPECT_FALSE(sat.ir_ulx);
    // The largest value: 65534 * 0.3287 lx.
    EXPECT_EQ(sensors::to_sample(kLeast, {0xFFFE, 0}).visible_ulx, 21'541'025'800u);
}

TEST(Veml6031Values, MeanOfAWindow)
{
    LightMean mean;
    EXPECT_FALSE(mean.illuminance_mlx());
    EXPECT_FALSE(mean.ir_mcounts());
    EXPECT_FALSE(mean.ir_ratio_milli());

    mean.add(sensors::to_sample(kMost, {10'000, 5'000}));  // 25.68 lx, IR 625 counts at x1 / 100 ms
    mean.add(sensors::to_sample(sensors::kIrReferenceRange, {1'000, 1'000}));  // 20.54 lx, IR 1000 counts
    EXPECT_EQ(mean.count(), 2u);
    EXPECT_EQ(mean.illuminance_mlx(), 23'112u);
    // IR: (625 + 1000) / 2 counts at the reference range, exactly: the ranges are exact multiples.
    EXPECT_EQ(mean.ir_mcounts(), 812'500u);
    // Ratio of the sums: (5000 / 8 + 1000) / (10000 / 8 + 1000) = 1625 / 2250.
    EXPECT_EQ(mean.ir_ratio_milli(), 722u);
}

TEST(Veml6031Values, SaturatedChannelsLeaveOnlyTheirOwnValuesOut)
{
    LightMean mean;
    mean.add(sensors::to_sample(kMost, {1'000, 0xFFFF}));  // IR saturated: no IR, no ratio
    EXPECT_EQ(mean.illuminance_mlx(), 2'568u);
    EXPECT_FALSE(mean.ir_mcounts());
    EXPECT_FALSE(mean.ir_ratio_milli());
    mean.add(sensors::to_sample(kLeast, {0xFFFF, 100}));  // visible saturated: IR only
    EXPECT_EQ(mean.count(), 1u);
    EXPECT_EQ(mean.illuminance_mlx(), 2'568u);
    EXPECT_EQ(mean.ir_mcounts(), 1'600'000u);  // 100 counts at 16 times the reference's lux per count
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

// --- Schedule on the sensor task's tick (sensors/light_schedule.h) -------------------------------

namespace {

// What the sensor task does in each tick, as the letters R (read) and T (trigger); "-" for neither.
// `changes` lists the ticks whose reading changes the range; `failing` the ticks whose trigger fails.
std::vector<std::string> run_ticks(LightSchedule &s, int ticks, std::vector<int> changes = {},
                                   std::vector<int> failing = {})
{
    const auto has = [](const std::vector<int> &v, int t) { return std::find(v.begin(), v.end(), t) != v.end(); };
    std::vector<std::string> out;
    for (int t = 1; t <= ticks; ++t) {
        std::string what;
        if (s.read_due()) {
            what += 'R';
            if (has(changes, t)) {
                s.range_changed();
            }
        }
        if (s.trigger_due()) {
            what += 'T';
            s.triggered(!has(failing, t));
        }
        out.push_back(what.empty() ? "-" : what);
    }
    return out;
}

}  // namespace

TEST(LightSchedule, FirstTriggerOneTickAfterStartThenEveryInterval)
{
    LightSchedule s(5);
    s.started();
    // Triggered in ticks 1, 6, 11; each read one tick later.
    EXPECT_THAT(run_ticks(s, 12), ::testing::ElementsAre("T", "R", "-", "-", "-", "T", "R", "-", "-", "-", "T", "R"));
}

TEST(LightSchedule, ARangeChangeMeasuresAgainAtOnce)
{
    LightSchedule s(5);
    s.started();
    // The readings of ticks 2 and 3 change the range: read and triggered again in the same tick, until
    // the range holds; then the interval again from the last trigger.
    EXPECT_THAT(run_ticks(s, 9, {2, 3}), ::testing::ElementsAre("T", "RT", "RT", "R", "-", "-", "-", "T", "R"));
}

TEST(LightSchedule, AFailedTriggerIsNotReadAndTriedAnIntervalLater)
{
    LightSchedule s(3);
    s.started();
    EXPECT_THAT(run_ticks(s, 8, {}, {1}), ::testing::ElementsAre("T", "-", "-", "T", "R", "-", "T", "R"));
}

TEST(LightSchedule, EverySecondAtTheShortestInterval)
{
    LightSchedule s(1);
    s.started();
    EXPECT_THAT(run_ticks(s, 4), ::testing::ElementsAre("T", "RT", "RT", "RT"));
}

TEST(LightSchedule, StartedAgainDropsAPendingReading)
{
    // A rail cycle between trigger and read: the measurement is gone with the sensor's power.
    LightSchedule s(5);
    s.started();
    EXPECT_THAT(run_ticks(s, 1), ::testing::ElementsAre("T"));
    s.started();
    EXPECT_THAT(run_ticks(s, 2), ::testing::ElementsAre("T", "R"));
}
