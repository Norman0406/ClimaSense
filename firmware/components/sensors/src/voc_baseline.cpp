#include "sensors/voc_baseline.h"

#include <initializer_list>

namespace sensors {

namespace {

constexpr uint32_t kMagic = 0x564F4334;  // VOC4 excludes baselines extended by ignored raw words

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

bool GasIndexTracker::restore(const RtcVocBaseline &saved, uint64_t now_us)
{
    const auto state = unseal(saved, now_us);
    if (!state) {
        return false;
    }
    voc_.restore(*state);
    keeper_.restored(saved.sampled_us);
    return true;
}

GasIndices GasIndexTracker::process(uint16_t voc, uint16_t nox, uint64_t now_us, RtcVocBaseline &saved)
{
    // GasIndexAlgorithm_process reuses the previous raw value outside this
    // interval. Skip the call entirely, including during the initial blackout.
    constexpr auto usable = [](uint16_t word) { return word > 0 && word < 65000; };
    GasIndices result{};
    if (usable(voc)) {
        if (keeper_.sample(now_us)) {
            voc_ = GasIndex(GasIndex::Kind::Voc);
            saved = {};
        }
        result.voc = voc_.process(voc);
        if (keeper_.mature()) {
            saved = seal(voc_.state(), now_us);
        }
    } else {
        keeper_.missed();
    }
    if (usable(nox)) {
        if (last_nox_us_ && voc_expired(*last_nox_us_, now_us)) {
            nox_ = GasIndex(GasIndex::Kind::Nox);
        }
        last_nox_us_ = now_us;
        result.nox = nox_.process(nox);
    }
    return result;
}

}  // namespace sensors
