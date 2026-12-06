#include "sensors/sound_level.h"

#include <cmath>

namespace sensors::mic {

std::optional<int32_t> level_mdb(double mean_square, int32_t offset_tenths_db)
{
    if (!(mean_square > 0.0)) {
        return std::nullopt;
    }
    // Mean square of a full-scale sine: (2^23)^2 / 2.
    constexpr double kFullScaleSineMs = 8388608.0 * 8388608.0 / 2.0;
    const double db = 10.0 * std::log10(mean_square / kFullScaleSineMs);
    const double mdb = db * 1000.0 + kFullScaleMdb + offset_tenths_db * 100.0;
    return static_cast<int32_t>(std::lround(mdb));
}

}  // namespace sensors::mic
