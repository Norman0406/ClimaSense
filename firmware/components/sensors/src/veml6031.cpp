#include "sensors/veml6031.h"

#include <algorithm>

namespace sensors {

SensorResult<void> Veml6031::write_conf(uint8_t c0, uint8_t c1)
{
    const std::array<uint8_t, 3> tx{kRegConf, c0, c1};
    return check(bus_.write(kAddress, tx));
}

SensorResult<uint16_t> Veml6031::read_word(uint8_t reg)
{
    const std::array<uint8_t, 1> tx{reg};
    std::array<uint8_t, 2> rx{};
    if (auto r = check(bus_.write_read(kAddress, tx, rx)); !r) {
        return std::unexpected(r.error());
    }
    return static_cast<uint16_t>(rx[0] | rx[1] << 8);
}

SensorResult<void> Veml6031::check_id()
{
    const auto id = read_word(kRegId);
    if (!id) {
        return std::unexpected(id.error());
    }
    if (*id != kIdLow) {
        return std::unexpected(SensorError::UnexpectedId);
    }
    return {};
}

SensorResult<void> Veml6031::start(const VemlRange &range)
{
    written_.reset();
    const uint8_t c0 = conf0(range);
    const uint8_t c1 = static_cast<uint8_t>(conf1(range) & ~kConf1Cal);
    // Configured while shut down, switched on (both ALS_ON bits in one write), then ALS_CAL.
    if (auto r = write_conf(c0 | kConf0ShutDown, c1 | kConf1ShutDown); !r) {
        return r;
    }
    if (auto r = write_conf(c0, c1); !r) {
        return r;
    }
    if (auto r = write_conf(c0, c1 | kConf1Cal); !r) {
        return r;
    }
    written_ = range;
    // Clears the interrupt flags, as Vishay's sequence does.
    if (auto flags = read_word(kRegIntFlag); !flags) {
        return std::unexpected(flags.error());
    }
    return {};
}

SensorResult<void> Veml6031::shut_down()
{
    written_.reset();
    return write_conf(kConf0ShutDown, kConf1ShutDown);
}

SensorResult<void> Veml6031::trigger(const VemlRange &range)
{
    if (written_ != range) {
        if (auto r = write_conf(conf0(range), conf1(range)); !r) {
            written_.reset();
            return r;
        }
        written_ = range;
    }
    return write_conf(conf0(range) | kConf0Trigger, conf1(range));
}

SensorResult<Veml6031Raw> Veml6031::read()
{
    const auto flags = read_word(kRegIntFlag);
    if (!flags) {
        return std::unexpected(flags.error());
    }
    if ((*flags & kIntDataReady) == 0) {
        return std::unexpected(SensorError::NotReady);
    }
    const auto als = read_word(kRegAlsData);
    if (!als) {
        return std::unexpected(als.error());
    }
    const auto ir = read_word(kRegIrData);
    if (!ir) {
        return std::unexpected(ir.error());
    }
    return Veml6031Raw{*als, *ir};
}

Veml6031Range::Veml6031Range(VemlRangeSetting setting)
{
    using G = VemlGain;
    using I = VemlIntegration;
    const auto add = [this](bool quarter, G gain, I integration) { ladder_[count_++] = {quarter, gain, integration}; };
    if (setting.gain && setting.integration) {
        add(false, *setting.gain, *setting.integration);
    } else if (setting.gain) {
        for (const I i : {I::Ms50, I::Ms100, I::Ms200, I::Ms400}) {
            add(false, *setting.gain, i);
        }
    } else if (setting.integration) {
        for (const G g : {G::X0_5, G::X0_66, G::X1, G::X2}) {
            add(false, g, *setting.integration);
        }
    } else {
        for (const I i : {I::Ms50, I::Ms100, I::Ms200, I::Ms400}) {
            add(true, G::X0_5, i);
        }
        for (const G g : {G::X0_66, G::X1, G::X2}) {
            add(true, g, I::Ms400);
        }
        for (const G g : {G::X0_66, G::X1, G::X2}) {
            add(false, g, I::Ms400);
        }
    }
}

bool Veml6031Range::update(const Veml6031Raw &raw)
{
    const std::size_t was = index_;
    if (raw.als == Veml6031::kFullScale || raw.ir == Veml6031::kFullScale) {
        index_ = 0;
        return index_ != was;
    }
    const uint32_t peak = std::max(raw.als, raw.ir);
    if (peak >= kLow && peak <= kHigh) {
        return false;
    }
    const uint64_t light = uint64_t{peak} * resolution_e4(ladder_[index_]);  // lux * 1e4, scaled
    std::size_t best = 0;
    for (std::size_t i = 0; i < count_; ++i) {
        // The counts this reading would give at rung i.
        if (light <= uint64_t{kHigh} * resolution_e4(ladder_[i])) {
            best = i;  // the ladder grows more sensitive: the last that fits is the most sensitive
        }
    }
    index_ = best;
    return index_ != was;
}

}  // namespace sensors
