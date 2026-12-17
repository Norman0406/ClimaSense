// Keeping the VOC algorithm's learned baseline across software resets, so the VOC index does not
// start learning the room again after every update, crash or settings change. Pure, tested on the PC.
//
// Sensirion's rules (sensirion_gas_index_algorithm.h): the state may be saved once the algorithm
// has run for 3 hours, and restored only after an interruption of at most 10 minutes. NOx has
// no saved state; it learns again after each reboot.
//
// The sensor task keeps a copy in RTC memory, written every second: it survives a software reset
// (update, crash, watchdog, restart after saving settings), not a power cut, and is restored at
// once at start. After a power cut the algorithm learns again.
#pragma once

#include <cstdint>
#include <optional>
#include <type_traits>

#include "sensors/gas_index.h"

namespace sensors {

inline constexpr uint32_t kVocMatureSamples = 3 * 3600;  // 3 h of 1 s samples
inline constexpr int64_t kVocMaxGapS = 10 * 60;

// A state the algorithm can have produced: both values positive.
constexpr bool plausible(const GasIndexState &s) { return s.mean > 0 && s.std > 0; }

// The copy in RTC memory. After some resets RTC memory holds garbage that can look valid, so it
// carries a magic number and a checksum. Plain words without initialisers: a constructor would
// clear it at every start, before the firmware could read it.
struct RtcVocBaseline {
    uint32_t magic;
    int32_t mean;
    int32_t std;
    uint32_t check;
    uint64_t sampled_us;
};
static_assert(std::is_trivially_default_constructible_v<RtcVocBaseline>);

RtcVocBaseline seal(const GasIndexState &state, uint64_t sampled_us);
// The state, if the copy is intact and plausible.
std::optional<GasIndexState> unseal(const RtcVocBaseline &copy, uint64_t now_us);

constexpr bool voc_expired(uint64_t sampled_us, uint64_t now_us)
{
    return now_us < sampled_us || now_us - sampled_us > kVocMaxGapS * 1'000'000ULL;
}

// Observe each valid raw reading immediately before feeding the algorithms.
// A missing tick breaks initial learning. A mature baseline gets the separate
// ten-minute restoration allowance, including across a software restart.
class VocBaselineKeeper {
public:
    void restored(uint64_t sampled_us)
    {
        last_us_ = sampled_us;
        mature_ = true;
    }

    void missed() { missed_ = true; }

    // True requests fresh VOC learning before processing this sample.
    bool sample(uint64_t now_us)
    {
        constexpr uint64_t second = 1'000'000;
        const bool reset = mature_ ? voc_expired(last_us_, now_us)
                                   : samples_ && (missed_ || now_us <= last_us_ || now_us - last_us_ >= 2 * second);
        if (reset) {
            *this = {};
        }
        missed_ = false;
        last_us_ = now_us;
        if (!mature_) {
            if (!samples_) {
                first_us_ = now_us;
            }
            if (samples_ < kVocMatureSamples) {
                ++samples_;
            }
            // Neither a burst of catch-up ticks nor slow sampling can qualify early.
            mature_ = samples_ >= kVocMatureSamples && now_us - first_us_ >= kVocMatureSamples * second;
        }
        return reset;
    }

    bool mature() const { return mature_; }

private:
    uint64_t first_us_ = 0;
    uint64_t last_us_ = 0;
    uint32_t samples_ = 0;
    bool missed_ = false;
    bool mature_ = false;
};

// A valid I2C frame can carry a word the index algorithm would ignore.
// Keep the two channels independent, including their gaps and warm-up.
struct GasIndices {
    int32_t voc;
    int32_t nox;
};

class GasIndexTracker {
public:
    bool restore(const RtcVocBaseline &saved, uint64_t now_us);
    void missed() { keeper_.missed(); }
    GasIndices process(uint16_t voc, uint16_t nox, uint64_t now_us, RtcVocBaseline &saved);

private:
    VocBaselineKeeper keeper_;
    GasIndex voc_{GasIndex::Kind::Voc};
    GasIndex nox_{GasIndex::Kind::Nox};
    std::optional<uint64_t> last_nox_us_;
};

}  // namespace sensors
