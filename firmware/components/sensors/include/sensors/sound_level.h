// Sound level from the A-weighted samples (sensors/a_weighting.h). Pure, tested on the PC. Written, not
// run on a board.
//
// Each A-weighted sample is squared and summed in 125 ms blocks (BlockMeter, in the microphone task).
// The blocks of a publish interval give (LevelWindow, handed to the state message):
//   - Leq, the A-weighted equivalent continuous level LAeq over the interval: the mean of all blocks'
//     mean squares;
//   - the maximum, the highest 125 ms block level in the interval. IEC 61672-1's "fast" time weighting
//     is an exponential average with a 125 ms time constant; a 125 ms block mean is the usual
//     approximation of LAFmax in simple meters. It reads lower than LAFmax for impulses shorter than a
//     block that straddle two blocks (by up to 3 dB for a click), and its blocks do not overlap.
//
// Levels in dB SPL: 10 log10(mean square / mean square of a full-scale sine) + full-scale level +
// calibration offset. The ICS-43434's sensitivity is -26 dBFS at 94 dB SPL (TDK DS-000069), so a
// full-scale sine is 120 dB SPL; the calibration offset (a setting, -20.0 to +20.0 dB) corrects a
// single microphone against a reference meter. A sample window of zeros has no level (left out), as
// the logarithm of 0 is not a number: a working microphone never gives a block of exact zeros (its
// own noise is about -90 dBFS).
//
// Nothing of the audio itself leaves the microphone task: not a sample, not a block. Only the two
// levels per interval do ("The firmware publishes sound levels, never audio": docs/decisions.md,
// "Microphone").
#pragma once

#include <cstdint>
#include <optional>

namespace sensors::mic {

// The level of a full-scale sine with the ICS-43434's sensitivity (94 dB SPL + 26 dB).
inline constexpr int32_t kFullScaleMdb = 120'000;

// Squares and sums 125 ms blocks of A-weighted samples (Q6, as AWeighting::process() gives them).
class BlockMeter {
public:
    explicit BlockMeter(uint32_t sample_rate_hz) : block_samples_(sample_rate_hz / 8) {}

    // True when this sample completed a block; block_mean_square() then holds its value.
    bool add(int32_t weighted_q6)
    {
        // Back to 24-bit units, rounded; at most 2^24 after the filter's limit (+-2^30 in Q6), so a
        // block of 6000 squares (48 kHz) stays below 2^61.
        const int32_t y = (weighted_q6 + 32) >> 6;
        sum_ += static_cast<uint64_t>(int64_t{y} * y);
        if (++count_ < block_samples_) {
            return false;
        }
        last_ = static_cast<double>(sum_) / static_cast<double>(count_);
        sum_ = 0;
        count_ = 0;
        return true;
    }
    // The last complete block's mean square, in 24-bit units squared.
    double block_mean_square() const { return last_; }
    uint32_t block_samples() const { return block_samples_; }
    // Starts the current block again (after a pause in the samples).
    void restart()
    {
        sum_ = 0;
        count_ = 0;
    }

private:
    uint32_t block_samples_;
    uint32_t count_ = 0;
    uint64_t sum_ = 0;
    double last_ = 0.0;
};

// The levels of one publish interval, in milli-dB (dB(A) SPL), each empty without a block or with
// nothing but zeros.
struct SoundLevels {
    std::optional<int32_t> leq_mdb;
    std::optional<int32_t> max_mdb;
    uint32_t blocks = 0;
};

// Mean square in 24-bit units squared -> level in milli-dB SPL, with the calibration offset in
// tenths of a dB. Empty for 0.
std::optional<int32_t> level_mdb(double mean_square, int32_t offset_tenths_db);

// The blocks of one interval. Takes block mean squares (from BlockMeter), gives the interval's levels.
class LevelWindow {
public:
    void add_block(double mean_square)
    {
        sum_ += mean_square;
        max_ = blocks_ == 0 || mean_square > max_ ? mean_square : max_;
        ++blocks_;
    }

    SoundLevels levels(int32_t offset_tenths_db) const
    {
        if (blocks_ == 0) {
            return {};
        }
        return {level_mdb(sum_ / blocks_, offset_tenths_db), level_mdb(max_, offset_tenths_db), blocks_};
    }

    // The levels, and the next interval starts.
    SoundLevels take(int32_t offset_tenths_db)
    {
        const SoundLevels l = levels(offset_tenths_db);
        *this = {};
        return l;
    }

private:
    double sum_ = 0.0;
    double max_ = 0.0;
    uint32_t blocks_ = 0;
};

}  // namespace sensors::mic
