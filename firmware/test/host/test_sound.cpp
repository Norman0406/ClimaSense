// The microphone's level path: A-weighting filter (sensors/a_weighting.h), level maths
// (sensors/sound_level.h) and the ICS-43434 helpers (sensors/ics43434.h).
#include <cmath>
#include <cstdint>
#include <numbers>
#include <optional>
#include <span>
#include <vector>

#include <gtest/gtest.h>

#include "sensors/a_weighting.h"
#include "sensors/ics43434.h"
#include "sensors/mic_stream.h"
#include "sensors/sound_level.h"

using sensors::mic::AWeighting;
using sensors::mic::BlockMeter;
using sensors::mic::LevelWindow;
using sensors::mic::MicHealth;
using sensors::mic::MicStream;
using sensors::mic::SignalCheck;
using sensors::SensorState;

namespace {

constexpr double kFullScale = 8388608.0;  // 2^23

// A sine of `dbfs` (0 = full scale) at `f` through the filter: the output's level relative to the
// input's, in dB. One second to settle (the double pole at 20.6 Hz decays in well under that), then
// two seconds measured.
double gain_db(uint32_t fs, double f, double dbfs = -20.0)
{
    AWeighting filter(sensors::mic::design_a_weighting(fs));
    const double amplitude = kFullScale * std::pow(10.0, dbfs / 20.0);
    double in = 0.0;
    double out = 0.0;
    for (uint32_t n = 0; n < 3 * fs; ++n) {
        const auto x = static_cast<int32_t>(std::lround(amplitude * std::sin(2.0 * std::numbers::pi * f * n / fs)));
        const double y = filter.process(x) / 64.0;
        if (n >= fs) {
            in += double(x) * x;
            out += y * y;
        }
    }
    return 10.0 * std::log10(out / in);
}

struct Tolerance {
    double nominal_hz;  // the frequency's name; tested at the exact base-10 frequency
    double plus;
    double minus;
};

// IEC 61672-1:2002, table 2, tolerance limits for class 1 (the 2013 edition's acceptance limits are
// wider: these are the stricter ones).
constexpr Tolerance kClass1[] = {
    {20, 2.0, 2.0},     {25, 2.0, 1.5},     {31.5, 1.5, 1.5},  {40, 1.0, 1.0},    {50, 1.0, 1.0},
    {63, 1.0, 1.0},     {80, 1.0, 1.0},     {100, 1.0, 1.0},   {125, 1.0, 1.0},   {160, 1.0, 1.0},
    {200, 1.0, 1.0},    {250, 1.0, 1.0},    {315, 1.0, 1.0},   {400, 1.0, 1.0},   {500, 1.0, 1.0},
    {630, 1.0, 1.0},    {800, 1.0, 1.0},    {1000, 0.7, 0.7},  {1250, 1.0, 1.0},  {1600, 1.0, 1.0},
    {2000, 1.0, 1.0},   {2500, 1.0, 1.0},   {3150, 1.0, 1.0},  {4000, 1.0, 1.0},  {5000, 1.5, 1.5},
    {6300, 1.5, 2.0},   {8000, 1.5, 2.5},   {10000, 2.0, 3.0}, {12500, 2.0, 5.0}, {16000, 2.5, 16.0},
};

// Class 2, 20 Hz to 5 kHz.
constexpr Tolerance kClass2[] = {
    {20, 3.0, 3.0},   {25, 3.0, 3.0},   {31.5, 3.0, 3.0}, {40, 2.0, 2.0},   {50, 2.0, 2.0},
    {63, 2.0, 2.0},   {80, 2.0, 2.0},   {100, 1.5, 1.5},  {125, 1.5, 1.5},  {160, 1.5, 1.5},
    {200, 1.5, 1.5},  {250, 1.4, 1.4},  {315, 1.4, 1.4},  {400, 1.4, 1.4},  {500, 1.4, 1.4},
    {630, 1.4, 1.4},  {800, 1.4, 1.4},  {1000, 1.0, 1.0}, {1250, 1.5, 1.5}, {1600, 2.0, 2.0},
    {2000, 2.0, 2.0}, {2500, 2.5, 2.5}, {3150, 2.5, 2.5}, {4000, 3.0, 3.0}, {5000, 3.5, 3.5},
};

// The exact base-10 frequency of a nominal one: 1000 * 10^(n/10).
double exact_hz(double nominal)
{
    const double n = std::round(10.0 * std::log10(nominal / 1000.0));
    return 1000.0 * std::pow(10.0, n / 10.0);
}

}  // namespace

// --- Filter ----------------------------------------------------------------------------------------

TEST(AWeighting, AnalogReferenceMatchesTheStandardsNominalValues)
{
    // IEC 61672-1, table 2, nominal A-weightings (rounded to 0.1 dB there).
    EXPECT_NEAR(sensors::mic::analog_a_weighting_db(exact_hz(20)), -50.5, 0.05);
    EXPECT_NEAR(sensors::mic::analog_a_weighting_db(exact_hz(100)), -19.1, 0.05);
    EXPECT_NEAR(sensors::mic::analog_a_weighting_db(1000), 0.0, 1e-9);
    EXPECT_NEAR(sensors::mic::analog_a_weighting_db(exact_hz(2500)), 1.3, 0.05);
    EXPECT_NEAR(sensors::mic::analog_a_weighting_db(exact_hz(10000)), -2.5, 0.05);
    EXPECT_NEAR(sensors::mic::analog_a_weighting_db(exact_hz(16000)), -6.6, 0.05);
}

TEST(AWeighting, ZeroDecibelsAt1kHz)
{
    EXPECT_NEAR(gain_db(16'000, 1000.0), 0.0, 0.1);
    EXPECT_NEAR(gain_db(48'000, 1000.0), 0.0, 0.1);
}

TEST(AWeighting, Class1At48kHzFrom20HzTo16kHz)
{
    for (const Tolerance &t : kClass1) {
        const double f = exact_hz(t.nominal_hz);
        const double deviation = gain_db(48'000, f) - sensors::mic::analog_a_weighting_db(f);
        EXPECT_LE(deviation, t.plus) << t.nominal_hz << " Hz";
        EXPECT_GE(deviation, -t.minus) << t.nominal_hz << " Hz";
        // And the design's own accuracy, so that a change that stays inside the class shows.
        if (t.nominal_hz <= 10'000) {
            EXPECT_NEAR(deviation, 0.0, 0.5) << t.nominal_hz << " Hz";
        }
    }
}

TEST(AWeighting, Class2At16kHzFrom20HzTo5kHz)
{
    for (const Tolerance &t : kClass2) {
        const double f = exact_hz(t.nominal_hz);
        const double deviation = gain_db(16'000, f) - sensors::mic::analog_a_weighting_db(f);
        EXPECT_LE(deviation, t.plus) << t.nominal_hz << " Hz";
        EXPECT_GE(deviation, -t.minus) << t.nominal_hz << " Hz";
        // The design is far better than class 2 here: within class 1's tightest limit everywhere.
        EXPECT_NEAR(deviation, 0.0, 0.1) << t.nominal_hz << " Hz";
    }
}

TEST(AWeighting, QuietAndLoudSinesKeepTheirGain)
{
    // -80 dBFS (40 dB SPL, near a quiet room): the filter's rounding noise does not show.
    EXPECT_NEAR(gain_db(16'000, 1000.0, -80.0), 0.0, 0.01);
    EXPECT_NEAR(gain_db(48'000, 1000.0, -80.0), 0.0, 0.01);
    // -100 dBFS, below the microphone's own noise (about -91 dBFS): still within 0.05 dB at 1 kHz.
    EXPECT_NEAR(gain_db(16'000, 1000.0, -100.0), 0.0, 0.05);
    EXPECT_NEAR(gain_db(48'000, 1000.0, -100.0), 0.0, 0.05);
    // At 100 Hz, which the weighting takes 19 dB down, the rounding shows at -100 dBFS: within 1 dB
    // (the same at -80 dBFS: within 0.1 dB).
    const double a100 = sensors::mic::analog_a_weighting_db(100.0);
    for (const uint32_t fs : {16'000u, 48'000u}) {
        EXPECT_NEAR(gain_db(fs, 100.0, -80.0), a100, 0.1) << fs;
        EXPECT_NEAR(gain_db(fs, 100.0, -100.0), a100, 1.0) << fs;
    }
    // Full scale at the filter's largest gain (2.5 kHz, +1.3 dB): not clipped.
    EXPECT_NEAR(gain_db(48'000, exact_hz(2500), 0.0), sensors::mic::analog_a_weighting_db(exact_hz(2500)), 0.5);
}

TEST(AWeighting, DcIsRemoved)
{
    AWeighting filter(sensors::mic::design_a_weighting(16'000));
    int32_t y = 0;
    for (int n = 0; n < 16'000; ++n) {
        y = filter.process(100'000);  // a constant offset
    }
    EXPECT_LT(std::abs(y), 64);  // under one 24-bit step after a second
}

TEST(AWeighting, ResetClearsTheState)
{
    AWeighting filter(sensors::mic::design_a_weighting(16'000));
    for (int n = 0; n < 100; ++n) {
        filter.process(n % 2 == 0 ? 1'000'000 : -1'000'000);
    }
    filter.reset();
    EXPECT_EQ(filter.process(0), 0);
    EXPECT_EQ(filter.process(0), 0);
}

// --- Levels ----------------------------------------------------------------------------------------

TEST(SoundLevel, FullScaleSineIs120Decibels)
{
    constexpr double kFullScaleSineMs = kFullScale * kFullScale / 2.0;
    EXPECT_EQ(sensors::mic::level_mdb(kFullScaleSineMs, 0), 120'000);
    EXPECT_EQ(sensors::mic::level_mdb(kFullScaleSineMs / 1e6, 0), 60'000);
    // The calibration offset in tenths.
    EXPECT_EQ(sensors::mic::level_mdb(kFullScaleSineMs, 35), 123'500);
    EXPECT_EQ(sensors::mic::level_mdb(kFullScaleSineMs, -200), 100'000);
}

TEST(SoundLevel, SilenceHasNoLevel)
{
    EXPECT_FALSE(sensors::mic::level_mdb(0.0, 0));
    LevelWindow window;
    EXPECT_FALSE(window.levels(0).leq_mdb);
    window.add_block(0.0);
    const auto l = window.take(0);
    EXPECT_FALSE(l.leq_mdb);
    EXPECT_FALSE(l.max_mdb);
    EXPECT_EQ(l.blocks, 1u);
}

TEST(SoundLevel, LeqOfTwoHalvesAndTheMaximum)
{
    constexpr double kFullScaleSineMs = kFullScale * kFullScale / 2.0;
    LevelWindow window;
    // 8 blocks at 90 dB, 8 at 70 dB.
    for (int i = 0; i < 8; ++i) {
        window.add_block(kFullScaleSineMs * 1e-3);
    }
    for (int i = 0; i < 8; ++i) {
        window.add_block(kFullScaleSineMs * 1e-5);
    }
    const auto l = window.take(0);
    // 10 log10((10^9 + 10^7) / 2) = 87.034 dB
    ASSERT_TRUE(l.leq_mdb);
    EXPECT_NEAR(*l.leq_mdb, 87'034, 1);
    EXPECT_EQ(l.max_mdb, 90'000);
    EXPECT_EQ(l.blocks, 16u);
    // The next interval starts empty.
    EXPECT_EQ(window.take(0).blocks, 0u);
}

TEST(SoundLevel, BlocksOf125Milliseconds)
{
    BlockMeter meter(16'000);
    EXPECT_EQ(meter.block_samples(), 2'000u);
    for (int n = 0; n < 1'999; ++n) {
        EXPECT_FALSE(meter.add(64 * 10));
    }
    EXPECT_TRUE(meter.add(64 * 10));
    EXPECT_DOUBLE_EQ(meter.block_mean_square(), 100.0);
    EXPECT_EQ(BlockMeter(48'000).block_samples(), 6'000u);
}

TEST(SoundLevel, SineThroughTheWholePath)
{
    // A 1 kHz sine at -26 dBFS (94 dB SPL by the data sheet's sensitivity) through the filter and the
    // blocks: 94.0 dB(A), the maximum the same.
    for (const uint32_t fs : {16'000u, 48'000u}) {
        AWeighting filter(sensors::mic::design_a_weighting(fs));
        BlockMeter meter(fs);
        LevelWindow window;
        const double amplitude = kFullScale * std::pow(10.0, -26.0 / 20.0);
        for (uint32_t n = 0; n < 4 * fs; ++n) {
            const auto x = static_cast<int32_t>(std::lround(amplitude * std::sin(2.0 * std::numbers::pi * 1000.0 * n / fs)));
            if (meter.add(filter.process(x)) && n > fs) {
                window.add_block(meter.block_mean_square());
            }
        }
        const auto l = window.take(0);
        ASSERT_TRUE(l.leq_mdb);
        EXPECT_NEAR(*l.leq_mdb, 94'000, 100) << fs;
        EXPECT_NEAR(*l.max_mdb, 94'000, 100) << fs;
    }
}

// --- ICS-43434 -------------------------------------------------------------------------------------

TEST(Ics43434, SampleFromTheSlot)
{
    EXPECT_EQ(sensors::mic::sample_from_slot(0x7FFFFF00), 0x7FFFFF);
    EXPECT_EQ(sensors::mic::sample_from_slot(static_cast<int32_t>(0x80000000u)), -0x800000);
    EXPECT_EQ(sensors::mic::sample_from_slot(static_cast<int32_t>(0xFFFFFF00u)), -1);
    EXPECT_EQ(sensors::mic::sample_from_slot(0x000001FF), 1);  // the low byte is not part of the sample
}

TEST(Ics43434, StartUpSamplesAreThrownAway)
{
    // 2^15 SCK cycles (32 ms at 1.024 MHz, 10.7 ms at 3.072 MHz) plus 20 ms, up to 10 ms.
    EXPECT_EQ(sensors::mic::startup_discard_ms(16'000), 60u);
    EXPECT_EQ(sensors::mic::startup_discard_ms(48'000), 40u);
    EXPECT_EQ(sensors::mic::startup_discard_samples(16'000), 960u);
    EXPECT_EQ(sensors::mic::startup_discard_samples(48'000), 1'920u);
}

TEST(Ics43434, SignalCheck)
{
    SignalCheck check;
    EXPECT_FALSE(check.alive());
    for (int i = 0; i < 1000; ++i) {
        check.add(0);  // SD held low: no microphone
    }
    EXPECT_FALSE(check.alive());
    check.add(1);
    EXPECT_FALSE(check.alive());  // one step is not a signal
    check.add(-1);
    EXPECT_TRUE(check.alive());
    check.restart();
    EXPECT_EQ(check.count(), 0u);
    check.add(-8'388'608);
    check.add(-8'388'608);
    EXPECT_FALSE(check.alive());  // stuck at one value
}

// --- The microphone task's rules (sensors/mic_stream.h) ------------------------------------------

namespace {

// Buffers of 10 ms of I2S slots: a 1 kHz sine at `dbfs`, or a constant (a dead microphone).
class Feed {
public:
    explicit Feed(uint32_t fs) : fs_(fs), buffer_(fs / 100) {}

    std::span<const int32_t> sine(double dbfs = -26.0)
    {
        const double amplitude = kFullScale * std::pow(10.0, dbfs / 20.0);
        for (int32_t &slot : buffer_) {
            const auto x = static_cast<int32_t>(std::lround(amplitude * std::sin(2.0 * std::numbers::pi * 1000.0 * n_++ / fs_)));
            slot = x * 256;  // the 24-bit sample in the slot's top bits
        }
        return buffer_;
    }
    std::span<const int32_t> constant(int32_t sample = 0)
    {
        for (int32_t &slot : buffer_) {
            slot = sample * 256;
        }
        return buffer_;
    }

private:
    uint32_t fs_;
    uint32_t n_ = 0;
    std::vector<int32_t> buffer_;
};

// Feeds buffers until one ends a second; how many buffers that took.
template <typename Make>
int until_second(MicStream &stream, Make make)
{
    for (int i = 1; i < 1000; ++i) {
        if (stream.add(make())) {
            return i;
        }
    }
    return -1;
}

}  // namespace

TEST(MicStream, FirstSecondAfterAStartIsTheSignalCheckOnly)
{
    for (const uint32_t fs : {16'000u, 48'000u}) {
        MicStream stream(fs);
        Feed feed(fs);
        // The start-up samples (60 ms at 16 kHz, 40 at 48 kHz) do not count towards the second.
        const int expected = static_cast<int>((sensors::mic::startup_discard_samples(fs) + fs + fs / 100 - 1) / (fs / 100));
        EXPECT_EQ(until_second(stream, [&] { return feed.sine(); }), expected) << fs;
        EXPECT_TRUE(stream.second_alive());
        EXPECT_TRUE(stream.blocks().empty()) << fs;  // the filter's start from rest stays out
        // The next second: its 8 blocks of 125 ms, each the sine's level.
        EXPECT_EQ(until_second(stream, [&] { return feed.sine(); }), 100) << fs;
        EXPECT_TRUE(stream.second_alive());
        ASSERT_EQ(stream.blocks().size(), 8u) << fs;
        for (const double ms : stream.blocks()) {
            EXPECT_NEAR(*sensors::mic::level_mdb(ms, 0), 94'000, 100) << fs;
        }
    }
}

TEST(MicStream, ASecondWithoutSignalAddsNoBlocks)
{
    MicStream stream(16'000);
    Feed feed(16'000);
    until_second(stream, [&] { return feed.sine(); });
    until_second(stream, [&] { return feed.sine(); });
    ASSERT_EQ(stream.blocks().size(), 8u);
    // The microphone falls silent (a constant: the filter turns it into zeros). Its 8 blocks of
    // zeros would pull the window's Leq down; they are dropped with the second.
    EXPECT_EQ(until_second(stream, [&] { return feed.constant(1234); }), 100);
    EXPECT_FALSE(stream.second_alive());
    EXPECT_TRUE(stream.blocks().empty());
    // Signal again: its blocks count at once.
    until_second(stream, [&] { return feed.sine(); });
    EXPECT_TRUE(stream.second_alive());
    EXPECT_EQ(stream.blocks().size(), 8u);
}

TEST(MicStream, BlocksAreOnlyThereRightAfterTheSecond)
{
    MicStream stream(16'000);
    Feed feed(16'000);
    until_second(stream, [&] { return feed.sine(); });
    until_second(stream, [&] { return feed.sine(); });
    ASSERT_FALSE(stream.blocks().empty());
    EXPECT_FALSE(stream.add(feed.sine()));
    EXPECT_TRUE(stream.blocks().empty());  // handed out once
}

TEST(MicStream, NoBuffersForASecondIsASecondWithoutSignal)
{
    MicStream stream(16'000);
    for (int i = 0; i < 19; ++i) {
        EXPECT_FALSE(stream.idle(50)) << i;
    }
    EXPECT_TRUE(stream.idle(50));
    EXPECT_FALSE(stream.second_alive());
    EXPECT_TRUE(stream.blocks().empty());
    // A buffer in between starts the silent time again.
    Feed feed(16'000);
    EXPECT_FALSE(stream.idle(950));
    stream.add(feed.sine());
    EXPECT_FALSE(stream.idle(950));
}

TEST(MicStream, RestartThrowsTheStartUpSamplesAwayAgain)
{
    MicStream stream(48'000);
    Feed feed(48'000);
    until_second(stream, [&] { return feed.sine(); });
    until_second(stream, [&] { return feed.sine(); });
    stream.restart();
    // As after the first start: the discarded samples, a second, and no blocks from it.
    EXPECT_EQ(until_second(stream, [&] { return feed.sine(); }), 104);  // (1920 + 48000) / 480 rounded up
    EXPECT_TRUE(stream.blocks().empty());
}

TEST(MicHealth, AWorkingMicrophoneFallsSilentAndIsStuckAfterTenSeconds)
{
    MicHealth h;
    h.run_started();
    EXPECT_EQ(h.second(true), MicHealth::Note::Signal);  // the first signal is news
    EXPECT_EQ(h.second(true), MicHealth::Note::None);
    EXPECT_EQ(h.health().state(), SensorState::Ok);
    EXPECT_EQ(h.second(false), MicHealth::Note::NoSignal);  // warned once
    for (int i = 2; i <= 10; ++i) {
        EXPECT_FALSE(h.health().stuck()) << i;
        EXPECT_EQ(h.second(false), MicHealth::Note::None) << i;
    }
    EXPECT_TRUE(h.health().stuck());
    EXPECT_EQ(h.health().state(), SensorState::Retrying);
    EXPECT_FALSE(h.give_up());  // a stuck one is not given up: the rail cycle may help
    // The rail cycle brings it back.
    EXPECT_EQ(h.rail_cycled(), MicHealth::Note::None);
    h.run_started();
    EXPECT_EQ(h.second(true), MicHealth::Note::Signal);
    EXPECT_EQ(h.health().state(), SensorState::Ok);
}

TEST(MicHealth, OneThatNeverWorkedIsMissingAfterOneRailCycle)
{
    MicHealth h;
    h.run_started();
    EXPECT_EQ(h.second(false), MicHealth::Note::NoSignal);
    EXPECT_EQ(h.health().state(), SensorState::Retrying);  // from its first failure, like the sensors
    for (int i = 2; i <= 10; ++i) {
        h.second(false);
    }
    EXPECT_TRUE(h.health().stuck());  // its one rail cycle
    EXPECT_FALSE(h.give_up());
    EXPECT_EQ(h.rail_cycled(), MicHealth::Note::Missing);  // logged once
    EXPECT_TRUE(h.health().missing());
    EXPECT_FALSE(h.health().stuck());  // no more rail cycles for it
    EXPECT_EQ(h.health().state(), SensorState::Failed);

    // Its next run (after 5 minutes or a rail cycle) is quiet and ends after its first second.
    h.run_started();
    EXPECT_FALSE(h.give_up());  // not before it had its second
    EXPECT_EQ(h.second(false), MicHealth::Note::None);
    EXPECT_TRUE(h.give_up());
    EXPECT_EQ(h.rail_cycled(), MicHealth::Note::None);  // not logged again

    // Should it answer after all, it is used from then on.
    h.run_started();
    EXPECT_EQ(h.second(true), MicHealth::Note::Signal);
    EXPECT_FALSE(h.health().missing());
    EXPECT_FALSE(h.give_up());
    EXPECT_EQ(h.health().state(), SensorState::Ok);
}

TEST(MicHealth, AClockThatDoesNotStartIsAFailedReading)
{
    MicHealth h;
    h.start_failed();
    EXPECT_EQ(h.health().failures(), 1u);
    EXPECT_EQ(h.health().state(), SensorState::Retrying);
}

TEST(MicHealth, PackedForTheOtherTasks)
{
    MicHealth h;
    EXPECT_EQ(sensors::mic::unpack_health(sensors::mic::pack_health(h.health())),
              (sensors::mic::HealthBits{SensorState::Unknown, false, false, false}));
    h.run_started();
    for (int i = 0; i < 10; ++i) {
        h.second(false);
    }
    EXPECT_EQ(sensors::mic::unpack_health(sensors::mic::pack_health(h.health())),
              (sensors::mic::HealthBits{SensorState::Retrying, true, false, true}));
    h.rail_cycled();
    EXPECT_EQ(sensors::mic::unpack_health(sensors::mic::pack_health(h.health())),
              (sensors::mic::HealthBits{SensorState::Failed, false, true, true}));
}
