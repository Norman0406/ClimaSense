#include "sensors/voc_baseline.h"

#include <initializer_list>

namespace sensors {

namespace {

constexpr uint32_t kMagic = 0x564F4332;  // "VOC2" includes the RTC sample time

// FNV-1a over the state and both halves of the timestamp.
uint32_t checksum(uint32_t magic, const GasIndexState &s, uint64_t sampled_us)
{
    uint32_t hash = 2166136261u;
    for (const uint32_t word : {magic, static_cast<uint32_t>(s.mean), static_cast<uint32_t>(s.std),
                                static_cast<uint32_t>(sampled_us), static_cast<uint32_t>(sampled_us >> 32)}) {
        for (int shift = 0; shift < 32; shift += 8) {
            hash ^= (word >> shift) & 0xFFu;
            hash *= 16777619u;
        }
    }
    return hash;
}

}  // namespace

RtcVocBaseline seal(const GasIndexState &state, uint64_t sampled_us)
{
    return RtcVocBaseline{kMagic, state.mean, state.std, checksum(kMagic, state, sampled_us), sampled_us};
}

std::optional<GasIndexState> unseal(const RtcVocBaseline &copy, uint64_t now_us)
{
    const GasIndexState state{copy.mean, copy.std};
    if (copy.magic != kMagic || copy.check != checksum(copy.magic, state, copy.sampled_us) ||
        !plausible(state) || voc_expired(copy.sampled_us, now_us)) {
        return std::nullopt;
    }
    return state;
}

}  // namespace sensors
