#include <algorithm>
#include <cstdint>
#include <expected>
#include <fstream>
#include <initializer_list>
#include <span>
#include <sstream>
#include <string>
#include <utility>
#include <vector>

#include <gmock/gmock.h>
#include <gtest/gtest.h>

#include "mock_i2c_bus.h"
#include "sensors/gas_index.h"
#include "sensors/sgp41.h"
#include "sensors/sensirion.h"
#include "sensors/voc_baseline.h"

using sensors::GasIndex;
using sensors::I2cError;
using sensors::I2cResult;
using sensors::SensorError;
using sensors::Sgp41;
using ::testing::_;
using ::testing::InSequence;
using ::testing::Return;
using ::testing::SizeIs;
using ::testing::StrictMock;

namespace {

const I2cResult kOk{};

auto respond(std::initializer_list<uint8_t> bytes)
{
    return [data = std::vector<uint8_t>(bytes)](uint8_t, std::span<uint8_t> rx) {
        std::copy(data.begin(), data.end(), rx.begin());
        return I2cResult{};
    };
}

class Sgp41Test : public ::testing::Test {
protected:
    StrictMock<MockI2cBus> bus;
    Sgp41 sgp{bus};
};

// Sensirion's test data: pairs of (raw VOC signal, VOC index from their floating-point variant).
std::vector<std::pair<uint16_t, int32_t>> load_voc_csv()
{
    std::vector<std::pair<uint16_t, int32_t>> rows;
    std::ifstream file(TEST_DATA_DIR "/sensirion_voc.csv");
    std::string line;
    while (std::getline(file, line)) {
        std::istringstream fields(line);
        std::string raw, index;
        if (std::getline(fields, raw, ',') && std::getline(fields, index)) {
            rows.emplace_back(static_cast<uint16_t>(std::stoi(raw)), std::stoi(index));
        }
    }
    return rows;
}

}  // namespace

// --- Compensation arguments ------------------------------------------------------------------

TEST(Sgp41Compensation, DefaultsAreFiftyPercentAndTwentyFiveDegrees)
{
    EXPECT_EQ(Sgp41::humidity_ticks(50'000), Sgp41::kDefaultHumidityTicks);       // 0x8000
    EXPECT_EQ(Sgp41::temperature_ticks(25'000), Sgp41::kDefaultTemperatureTicks); // 0x6666
}

TEST(Sgp41Compensation, RangeEndsAndClamping)
{
    EXPECT_EQ(Sgp41::humidity_ticks(0), 0);
    EXPECT_EQ(Sgp41::humidity_ticks(100'000), 65535);
    EXPECT_EQ(Sgp41::humidity_ticks(-5'000), 0);
    EXPECT_EQ(Sgp41::humidity_ticks(120'000), 65535);
    EXPECT_EQ(Sgp41::temperature_ticks(-45'000), 0);
    EXPECT_EQ(Sgp41::temperature_ticks(130'000), 65535);
    EXPECT_EQ(Sgp41::temperature_ticks(-60'000), 0);
    EXPECT_EQ(Sgp41::temperature_ticks(150'000), 65535);
}

TEST(Sgp41Compensation, IsTheInverseOfTheShtFormula)
{
    // 64 %RH -> 41942.4 -> 41942 (0xA3D6); 21.5 C -> 24903.3 -> 24903 (0x6147).
    EXPECT_EQ(Sgp41::humidity_ticks(64'000), 0xA3D6);
    EXPECT_EQ(Sgp41::temperature_ticks(21'500), 0x6147);
}

// --- Commands --------------------------------------------------------------------------------

TEST_F(Sgp41Test, MeasurementCommandCarriesHumidityAndTemperatureWithCrcs)
{
    EXPECT_CALL(bus, write(0x59, Bytes({0x26, 0x19, 0x80, 0x00, 0xA2, 0x66, 0x66, 0x93}))).WillOnce(Return(kOk));
    EXPECT_TRUE(sgp.start_measurement(0x8000, 0x6666));
}

TEST_F(Sgp41Test, ConditioningCommandCarriesTheSameArguments)
{
    EXPECT_CALL(bus, write(0x59, Bytes({0x26, 0x12, 0x80, 0x00, 0xA2, 0x66, 0x66, 0x93}))).WillOnce(Return(kOk));
    EXPECT_TRUE(sgp.start_conditioning(0x8000, 0x6666));
}

TEST_F(Sgp41Test, ReadMeasurementGivesBothRawSignals)
{
    EXPECT_CALL(bus, read(0x59, SizeIs(6))).WillOnce(respond({0x75, 0x30, 0x08, 0x4E, 0x20, 0xE3}));
    const auto r = sgp.read_measurement();
    ASSERT_TRUE(r);
    EXPECT_EQ(r->voc, 30000);
    EXPECT_EQ(r->nox, 20000);
}

TEST_F(Sgp41Test, ReadMeasurementRejectsABadCrc)
{
    EXPECT_CALL(bus, read(0x59, _)).WillOnce(respond({0x75, 0x30, 0x08, 0x4E, 0x20, 0xE4}));
    const auto r = sgp.read_measurement();
    ASSERT_FALSE(r);
    EXPECT_EQ(r.error(), SensorError::Crc);
}

TEST_F(Sgp41Test, ReadConditioningGivesOneWord)
{
    EXPECT_CALL(bus, read(0x59, SizeIs(3))).WillOnce(respond({0x75, 0x30, 0x08}));
    const auto r = sgp.read_conditioning();
    ASSERT_TRUE(r);
    EXPECT_EQ(*r, 30000);
}

TEST_F(Sgp41Test, SerialNumberIsThreeWords)
{
    InSequence order;
    EXPECT_CALL(bus, write(0x59, Bytes({0x36, 0x82}))).WillOnce(Return(kOk));
    EXPECT_CALL(bus, read(0x59, SizeIs(9)))
        .WillOnce(respond({0x12, 0x34, 0x37, 0x56, 0x78, 0x7D, 0x9A, 0xBC, 0xE0}));
    ASSERT_TRUE(sgp.request_serial());
    const auto serial = sgp.read_serial();
    ASSERT_TRUE(serial);
    EXPECT_EQ(*serial, 0x123456789ABCull);
}

TEST_F(Sgp41Test, MeasuringTooEarlyIsANack)
{
    EXPECT_CALL(bus, read(0x59, _)).WillOnce(Return(std::unexpected(I2cError::Nack)));
    const auto r = sgp.read_measurement();
    ASSERT_FALSE(r);
    EXPECT_EQ(r.error(), SensorError::Nack);
}

// --- Gas index (Sensirion's algorithm, vendored) ---------------------------------------------

TEST_F(Sgp41Test, CheckedWordsOutsideAlgorithmRangeAreStillRawMeasurements)
{
    sensors::GasIndexTracker tracker;
    sensors::RtcVocBaseline saved{};
    uint64_t now = 0;
    for (int i = 0; i < 120; ++i, now += 1'000'000) {
        tracker.process(23000, 14000, now, saved);
    }
    for (uint16_t word : {0, 65000, 65535}) {
        EXPECT_CALL(bus, read(0x59, SizeIs(6))).WillOnce([word](uint8_t, std::span<uint8_t> data) {
            sensors::sensirion::pack_word(word, data.first<3>());
            sensors::sensirion::pack_word(14000, data.last<3>());
            return kOk;
        });
        const auto raw = sgp.read_measurement();
        ASSERT_TRUE(raw);
        EXPECT_EQ(raw->voc, word);
        const auto indices = tracker.process(raw->voc, raw->nox, now, saved);
        EXPECT_EQ(indices.voc, 0);
        EXPECT_GT(indices.nox, 0);
        now += 1'000'000;
    }
    // VOC starts its blackout again. NOx never lost a sample.
    const auto next = tracker.process(23000, 14000, now, saved);
    EXPECT_EQ(next.voc, 0);
    EXPECT_GT(next.nox, 0);
}

TEST(GasIndexTracker, IgnoredWordsCannotQualifyOrExtendLearning)
{
    for (uint16_t word : {0, 65000, 65535}) {
        sensors::GasIndexTracker tracker;
        sensors::RtcVocBaseline saved{};
        constexpr uint64_t second = 1'000'000;
        for (uint64_t i = 0; i <= 10800; ++i) {
            tracker.process(i < 5400 ? 23000 : word, 14000, i * second, saved);
        }
        EXPECT_FALSE(sensors::unseal(saved, 10800 * second));
        for (uint64_t i = 10801; i <= 21601; ++i) {
            tracker.process(23000, word, i * second, saved);
        }
        constexpr uint64_t last = 21601 * second;
        ASSERT_TRUE(sensors::unseal(saved, last));
        sensors::GasIndexTracker restored;
        ASSERT_TRUE(restored.restore(saved, last));
        for (uint64_t i = 1; i <= 601; ++i) {
            EXPECT_EQ(restored.process(word, 14000, last + i * second, saved).voc, 0);
        }
        EXPECT_EQ(saved.sampled_us, last);
        EXPECT_FALSE(sensors::unseal(saved, last + 601 * second));
        EXPECT_EQ(restored.process(23000, 14000, last + 602 * second, saved).voc, 0);
        EXPECT_EQ(saved.magic, 0u);
    }
}

TEST(GasIndexTracker, NoxCannotReuseStaleInputAndBoundariesAreInclusive)
{
    sensors::GasIndexTracker tracker;
    sensors::RtcVocBaseline saved{};
    for (uint64_t i = 0; i < 120; ++i) {
        tracker.process(23000, 14000, i * 1'000'000, saved);
    }
    uint64_t now = 120'000'000;
    for (uint16_t word : {0, 65000, 65535}) {
        const auto sample = tracker.process(23000, word, now, saved);
        now += 1'000'000;
        EXPECT_GT(sample.voc, 0);
        EXPECT_EQ(sample.nox, 0);
    }
    const auto low = tracker.process(1, 1, now, saved);
    EXPECT_GT(low.voc, 0);
    EXPECT_GT(low.nox, 0);
    const auto high = tracker.process(64999, 64999, now + 1'000'000, saved);
    EXPECT_GT(high.voc, 0);
    EXPECT_GT(high.nox, 0);
}

TEST(GasIndex, VocFollowsSensirionsTestData)
{
    const auto rows = load_voc_csv();
    ASSERT_EQ(rows.size(), 600u) << "test data not found at " TEST_DATA_DIR;

    GasIndex voc{GasIndex::Kind::Voc};
    for (std::size_t i = 0; i < rows.size(); ++i) {
        const int32_t index = voc.process(rows[i].first);
        if (i < GasIndex::kBlackoutSamples) {
            EXPECT_EQ(index, 0) << "sample " << i << " is in the start-up blackout";
        } else {
            // The data comes from the floating-point variant; the fixed-point one may differ
            // slightly.
            EXPECT_NEAR(index, rows[i].second, 3) << "sample " << i;
        }
    }
}

TEST(GasIndex, VocSettlesAtOneHundredForAConstantSignal)
{
    // As in Sensirion's own test: after a few hundred samples the index is at its mean.
    GasIndex voc{GasIndex::Kind::Voc};
    for (int i = 0; i < 200; ++i) {
        voc.process(1337);
    }
    EXPECT_EQ(voc.process(1337), 100);
}

TEST(GasIndex, NoxSettlesAtOneForAConstantSignal)
{
    GasIndex nox{GasIndex::Kind::Nox};
    for (int i = 0; i < 200; ++i) {
        nox.process(1337);
    }
    EXPECT_EQ(nox.process(1337), 1);
}

TEST(GasIndex, NoxIsZeroDuringTheBlackout)
{
    GasIndex nox{GasIndex::Kind::Nox};
    for (uint32_t i = 0; i < GasIndex::kBlackoutSamples; ++i) {
        EXPECT_EQ(nox.process(15000), 0) << "sample " << i;
    }
}

TEST_F(Sgp41Test, TurnHeaterOffSendsItsCommand)
{
    EXPECT_CALL(bus, write(0x59, Bytes({0x36, 0x15}))).WillOnce(Return(kOk));
    EXPECT_TRUE(sgp.turn_heater_off());
}

TEST(Sgp41Conditioning, MicrophoneWaitsForSafeExitOnEveryPowerCycle)
{
    sensors::Conditioning phase;
    EXPECT_TRUE(phase.allows_microphone(false, false, false));
    EXPECT_FALSE(phase.allows_microphone(true, false, false));
    phase.start_us = 0;
    EXPECT_FALSE(phase.allows_microphone(true, true, false));
    EXPECT_FALSE(phase.allows_microphone(true, false, false));  // no confirmed transition
    phase.measuring = true;
    EXPECT_FALSE(phase.allows_microphone(true, true, false));
    EXPECT_TRUE(phase.allows_microphone(true, false, false));
    EXPECT_FALSE(phase.allows_microphone(true, false, true));

    phase = {};
    EXPECT_FALSE(phase.allows_microphone(true, false, false));
    phase.failed = true;  // missing at probe or heater successfully stopped
    EXPECT_TRUE(phase.allows_microphone(true, false, false));
    EXPECT_FALSE(phase.allows_microphone(true, true, false));
    EXPECT_FALSE(phase.allows_microphone(true, false, true));
    EXPECT_FALSE(phase.allows_microphone(false, false, true));
}

TEST(Sgp41Conditioning, MissingGasRetryRequiresInactiveDeadlineAndRestartsBeforeHeating)
{
    sensors::Conditioning phase;
    phase.failed = true;
    EXPECT_FALSE(phase.can_reprobe(false, false, false));
    EXPECT_FALSE(phase.can_reprobe(true, true, false));
    EXPECT_FALSE(phase.can_reprobe(true, false, true));
    EXPECT_TRUE(phase.can_reprobe(true, false, false));
    phase = {};  // serial verified and clocks parked
    EXPECT_FALSE(phase.can_reprobe(true, false, false));
    EXPECT_FALSE(phase.allows_microphone(true, false, false));
    EXPECT_EQ(phase.next(600'000'000), sensors::Conditioning::Step::Start);
}

TEST(Sgp41Conditioning, LateFirstCommandWakesForMeasurementBeforeTheNextRegularTick)
{
    using sensors::Conditioning;
    using enum Conditioning::Step;
    Conditioning phase;
    phase.start_us = 540'000;
    constexpr int64_t command_us = sensors::Sgp41::kCommandMs * 1000;
    constexpr int64_t tick = 9'000'000;  // 8.46 s into conditioning
    EXPECT_EQ(phase.next(tick), Condition);
    EXPECT_EQ(phase.next(tick + 1'000'000 + command_us), Abort);  // old schedule
    for (const int64_t prep : {0, 40'000}) {
        const auto wake = phase.raw_wake_us(tick + command_us, prep);
        ASSERT_TRUE(wake);
        EXPECT_EQ(*wake, 9'540'000 - prep);
        EXPECT_EQ(phase.next(*wake + prep), Measure);
        EXPECT_EQ(phase.next(*wake + prep + command_us), Measure);
        EXPECT_EQ(phase.next(10'040'000), Abort);
        auto confirmed = phase;
        confirmed.raw_attempted(*wake + prep, 10'000);
        EXPECT_EQ(confirmed.raw_wake_us(*wake + prep + command_us, prep), *wake + 1'000'000);
        EXPECT_EQ(confirmed.raw_target_us(), 10'540'000);
    }
}

TEST(Sgp41Conditioning, OrdinaryTickWaitingForFirstRawRebasesTheFollowingTick)
{
    using sensors::Conditioning;
    for (const int64_t prep : {0, 40'000}) {
        Conditioning phase;
        phase.start_us = 490'000;
        EXPECT_FALSE(phase.raw_wake_us(8'060'000, prep));
        ASSERT_EQ(phase.next(9'000'000), Conditioning::Step::Measure);
        EXPECT_EQ(phase.raw_target_us(), 9'490'000);
        // Include RTOS rounding and the command write, before the response wait.
        constexpr int64_t written = 9'501'000;
        phase.raw_attempted(written, 10'000);
        EXPECT_EQ(phase.raw_wake_us(written + 60'000, prep), written + 1'000'000 - prep);
        EXPECT_EQ(phase.raw_target_us(), written + 1'000'000);
        phase.raw_attempted(written + 1'000'000, 10'000);
        EXPECT_EQ(phase.raw_wake_us(written + 1'060'000, prep), written + 2'000'000 - prep);
        EXPECT_EQ(phase.raw_target_us(), written + 2'000'000);
    }
}

TEST(Sgp41Conditioning, LateEighthTickCannotTriggerAnImmediateCatchUpMeasurement)
{
    using sensors::Conditioning;
    Conditioning phase;
    phase.start_us = 0;
    ASSERT_FALSE(phase.raw_wake_us(7'060'000, 0));
    ASSERT_EQ(phase.next(8'600'000), Conditioning::Step::Measure);
    EXPECT_EQ(phase.raw_target_us(), 9'000'000);
    phase.raw_attempted(9'010'000, 10'000);
    // The old periodic wake at 9 s is already overdue when the read finishes.
    EXPECT_EQ(phase.raw_wake_us(9'070'000, 0), 10'010'000);
    EXPECT_EQ(phase.raw_wake_us(10'100'000, 0), 10'010'000);
    EXPECT_EQ(phase.raw_target_us(), 10'010'000);
    phase.raw_attempted(10'100'000, 10'000);
    EXPECT_EQ(phase.raw_target_us(), 11'100'000);
}

TEST(Sgp41Conditioning, LatePreparationOrFailedWriteNeverReplaysOverdueSlots)
{
    for (const int64_t lag : {400'000, 600'000, 1'900'000, 5'000'000}) {
        sensors::Conditioning phase;
        phase.start_us = 0;
        phase.raw_attempted(9'000'000, 10'000);
        const int64_t second = phase.raw_target_us() + lag;
        phase.raw_attempted(second, 10'000);
        EXPECT_EQ(phase.raw_target_us(), second + 1'000'000);
        EXPECT_EQ(phase.raw_wake_us(second + 60'000, 60'000), second + 940'000);
        // A later failed write consumes its slot even without a read.
        const int64_t failed = phase.raw_target_us() + lag;
        phase.raw_attempted(failed, 10'000);
        EXPECT_EQ(phase.raw_target_us(), failed + 1'000'000);
        phase.raw_attempted(phase.raw_target_us(), 10'000);
        EXPECT_EQ(phase.raw_target_us(), failed + 2'000'000);
    }
}

TEST(Sgp41Conditioning, StalledReadDoesNotDeliverBackToBackIndexSamples)
{
    sensors::Conditioning phase;
    phase.start_us = 0;
    phase.raw_attempted(9'000'000, 10'000);
    phase.raw_attempted(10'000'000, 10'000);
    phase.account_for_processing(11'960'000, 50'000, 10'000);
    EXPECT_EQ(phase.raw_target_us(), 12'900'000);
    EXPECT_EQ(phase.raw_wake_us(11'960'000, 60'000), 12'840'000);
}

TEST(Sgp41Conditioning, PostReadStallKeepsAcquisitionTimeAndSpacesIndexUpdates)
{
    sensors::Conditioning phase;
    phase.start_us = 0;
    phase.raw_attempted(9'000'000, 10'000);
    phase.raw_attempted(10'000'000, 10'000);
    constexpr int64_t read_us = 10'060'000;
    constexpr int64_t finished_us = read_us + 1'500'000;
    // RTC and scheduler have different origins. The retained state must
    // describe the sample even when the task stalls before processing it.
    constexpr uint64_t sampled_us = 80'000'000 + read_us;
    sensors::GasIndexTracker indices;
    auto saved = sensors::seal({1'234'567, 89'012}, sampled_us - 1'000'000);
    ASSERT_TRUE(indices.restore(saved, sampled_us));
    indices.process(23000, 14000, sampled_us, saved);
    phase.account_for_processing(finished_us, 50'000, 10'000);
    EXPECT_EQ(saved.sampled_us, sampled_us);
    EXPECT_EQ(phase.raw_target_us(), 12'500'000);
    EXPECT_GE(phase.raw_target_us() + 50'000 - finished_us, 990'000);
}

TEST(HeaterShutdown, ShutdownBeforeArmIsVisibleEvenIfTimerWasIdle)
{
    sensors::HeaterShutdown shutdown;
    ASSERT_FALSE(shutdown.requested());
    // Interrupt the sensor task between its initial check and timer arm.
    const bool cut = shutdown.begin([&] {
        EXPECT_TRUE(shutdown.requested());
        return false;
    });
    EXPECT_FALSE(cut);
    EXPECT_TRUE(shutdown.requested());  // post-arm check blocks the heater command
}

TEST(HeaterShutdown, ShutdownAfterArmRequestsImmediateCutoff)
{
    sensors::HeaterShutdown shutdown;
    ASSERT_FALSE(shutdown.requested());
    EXPECT_TRUE(shutdown.begin([&] {
        EXPECT_TRUE(shutdown.requested());
        return true;
    }));
    EXPECT_TRUE(shutdown.requested());
}

TEST(Sgp41Conditioning, TickRoundingDoesNotAccumulateOverAnHour)
{
    sensors::Conditioning phase;
    phase.start_us = 0;
    phase.raw_attempted(9'000'000, 10'000);
    for (int64_t n = 1; n <= 3600; ++n) {
        const auto target = 9'000'000 + n * 1'000'000;
        ASSERT_EQ(phase.raw_target_us(), target);
        const auto write = target + n % 2 * 10'000;
        phase.raw_attempted(write, 10'000);
        phase.account_for_processing(write + 60'000, 50'000, 10'000);
    }
    EXPECT_EQ(phase.raw_target_us(), 3'610'000'000LL);
}

TEST(Sgp41Conditioning, RailRestartDropsPendingSecondMeasurement)
{
    sensors::Conditioning phase;
    phase.start_us = 0;
    phase.raw_attempted(9'020'000, 10'000);
    phase = {};
    EXPECT_FALSE(phase.raw_wake_us(9'080'000, 0));
    EXPECT_EQ(phase.next(9'080'000), sensors::Conditioning::Step::Start);
    phase.start_us = 9'080'000;
    EXPECT_EQ(phase.raw_target_us(), 18'080'000);
}

TEST(Sgp41Conditioning, RawWakeFollowsConditioningAndSubsequentCommands)
{
    sensors::Conditioning phase;
    EXPECT_FALSE(phase.raw_wake_us(10'000'000, 0));
    phase.start_us = 100;
    EXPECT_FALSE(phase.raw_wake_us(7'960'099, 40'000));
    EXPECT_EQ(phase.raw_wake_us(7'960'100, 40'000), 8'960'100);
    EXPECT_EQ(phase.raw_wake_us(9'100'100, 40'000), 8'960'100);  // already due
    phase.raw_attempted(9'010'100, 10'000);
    EXPECT_EQ(phase.raw_wake_us(9'100'100, 0), 10'010'100);
    phase.failed = true;
    EXPECT_FALSE(phase.raw_wake_us(9'100'100, 0));
}

TEST(Sgp41Conditioning, DeadlineUsesElapsedTimeEvenWithFailedOrDelayedTicks)
{
    using sensors::Conditioning;
    using enum Conditioning::Step;
    Conditioning phase;
    EXPECT_EQ(phase.next(100), Start);
    phase.start_us = 100;
    EXPECT_EQ(phase.next(8'000'100), Condition);
    EXPECT_EQ(phase.next(8'500'099), Condition);
    EXPECT_EQ(phase.next(8'500'100), Measure);
    EXPECT_EQ(phase.next(9'000'100), Measure);
    EXPECT_EQ(phase.next(9'500'099), Measure);
    EXPECT_EQ(phase.next(9'500'100), Abort);
    phase.measuring = true;
    EXPECT_EQ(phase.next(15'000'100), Measure);
    phase.failed = true;
    EXPECT_EQ(phase.next(15'000'100), Abort);
}
