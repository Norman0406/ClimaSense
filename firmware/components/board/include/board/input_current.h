// The current of the whole board and its cut-off (revision 2.0). Pure, tested on the PC.
//
// The input switch (U15) gives a voltage of 0.30 V per ampere on IO2, the board ID pin. If the mean
// over ten seconds stays above a limit, the firmware raises IO2 (board/cut_ramp.h), which trips U15 at any load:
// a partial short that draws less than U15's own 2 A must not heat an unattended unit
// (docs/decisions.md, "Rev 2.0 input current reading and cut-off on 25 December 2026"). U15 should
// then stay off until the plug has been pulled. That is not proven, so the firmware writes a record
// before it cuts, and a start that finds one keeps the loads off until it knows better.
#pragma once

#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>
#include <optional>
#include <string_view>

namespace board {

// 182 uA per A typical (165 to 200) through R42, 1.65 kOhm: 0.272 / 0.300 / 0.330 V per A. The ADC
// adds +-12 mV, 40 mA. TI gives the gain from 0.5 A up; below, the reading is a rough figure.
constexpr uint32_t input_ma(int mv) { return mv <= 0 ? 0U : static_cast<uint32_t>(mv) * 10U / 3U; }

// Whether IO2 is really connected to U15. Without it a fault of R22 or a short would read as no current,
// and the unit would never cut off. Tested at every start while all loads are off: the pin is read
// without a pull and then with the chip's own pull-up (45 kOhm typical), which lifts it by about 0.41 V
// through R22 and R42 (6.35 kOhm). An open R22 lets the pin rise to 3.3 V, a short holds it at 0 V.
enum class InputPath : uint8_t {
    Unchecked,  // no usable readings, or a board without the circuit
    Ok,
    Open,     // R22 has no contact, or far too much resistance
    Shorted,  // IO2, C49 or R22's end at IO2 is on ground
};

// The step lies between 0.18 V (100 kOhm, 3.0 V) and 0.87 V (20 kOhm, 3.6 V). Espressif names only the
// typical pull-up, so these limits are assumed and wide. The ADC ends at 1.3 V: more reads as that.
inline constexpr int kMinPathStepMv = 120;
inline constexpr int kMaxPathStepMv = 900;

constexpr InputPath input_path(int released_mv, int pulled_mv)
{
    const int step = pulled_mv - released_mv;
    return step < kMinPathStepMv ? InputPath::Shorted : step > kMaxPathStepMv ? InputPath::Open : InputPath::Ok;
}

// With one of these faults the readings mean nothing, and IO2 cannot trip U15.
constexpr bool faulty(InputPath path) { return path == InputPath::Open || path == InputPath::Shorted; }

constexpr std::string_view to_string(InputPath path)
{
    switch (path) {
    case InputPath::Unchecked: return "unchecked";
    case InputPath::Ok:        return "ok";
    case InputPath::Open:      return "open";
    case InputPath::Shorted:   return "shorted";
    }
    return "unchecked";
}

// The limit for the ten-second mean, in mA as read. Normal use needs at most 0.81 A in such a mean
// (0.96 A if every refresh really took the display's assumed 0.5 A), read as at most 1.10 A. A
// reading of 1.1 A is a true 0.96 to 1.26 A. No reason to allow more: the default is the highest value as well
// (docs/firmware/architecture.md, "Input current and cut-off").
inline constexpr uint16_t kMinInputLimitMa = 500;
inline constexpr uint16_t kMaxInputLimitMa = 1100;
inline constexpr uint16_t kDefaultInputLimitMa = 1100;
// For the test over MQTT, until the next restart.
inline constexpr uint16_t kMinTestInputLimitMa = 10;

// The lowest, mean and highest reading since the last message. R22 and C49 smooth IO2 with 0.64 ms, so
// the ADC reads it four times, 0.1 ms apart, in every 0.8 ms (board/adc_frame.h): a spike of 3 ms or more
// then shows at least 98 % of its height, one of 1 ms at least 63 %, a much shorter one hardly at all.
struct InputInterval {
    uint32_t min_ma = 0;
    uint32_t avg_ma = 0;
    uint32_t max_ma = 0;
};

class InputStats {
public:
    // The readings of one frame.
    void add(const InputInterval &frame)
    {
        min_ = count_ == 0 ? frame.min_ma : std::min(min_, frame.min_ma);
        max_ = count_ == 0 ? frame.max_ma : std::max(max_, frame.max_ma);
        sum_ += frame.avg_ma;
        ++count_;
    }
    // nullopt without a reading. Starts the next interval.
    std::optional<InputInterval> take()
    {
        std::optional<InputInterval> interval;
        if (count_ > 0) {
            interval = InputInterval{min_, static_cast<uint32_t>(sum_ / count_), max_};
        }
        *this = InputStats{};
        return interval;
    }

private:
    uint64_t sum_ = 0;
    uint32_t count_ = 0;
    uint32_t min_ = 0;
    uint32_t max_ = 0;
};

// The mean of the last ten whole seconds, each second itself a mean of its frames (about 100).
class InputWatch {
public:
    static constexpr std::size_t kSeconds = 10;

    // Call with the mean of every frame (nullopt: it failed). Returns the mean once a second, when ten
    // seconds in a row have had readings.
    std::optional<uint32_t> feed(std::optional<int> mv, int64_t now_us)
    {
        if (second_start_us_ < 0) {
            second_start_us_ = now_us;
        }
        if (mv) {
            sum_ += input_ma(*mv);
            ++count_;
        }
        const int64_t elapsed = now_us - second_start_us_;
        if (elapsed < 1'000'000) {
            return std::nullopt;
        }
        // A second without a reading, or a gap of a whole second, breaks the row.
        const bool whole = count_ > 0 && elapsed < 2'000'000;
        const uint32_t mean = count_ > 0 ? static_cast<uint32_t>(sum_ / count_) : 0;
        second_start_us_ = now_us;
        sum_ = 0;
        count_ = 0;
        if (!whole) {
            filled_ = 0;
            return std::nullopt;
        }
        seconds_[next_] = mean;
        next_ = (next_ + 1) % kSeconds;
        if (filled_ < kSeconds) {
            ++filled_;
        }
        if (filled_ < kSeconds) {
            return std::nullopt;
        }
        uint32_t total = 0;
        for (const uint32_t ma : seconds_) {
            total += ma;
        }
        return total / kSeconds;
    }

private:
    int64_t second_start_us_ = -1;
    uint64_t sum_ = 0;
    uint32_t count_ = 0;
    std::array<uint32_t, kSeconds> seconds_{};
    std::size_t next_ = 0;
    std::size_t filled_ = 0;
};

// Stored as these numbers: never reuse one.
enum class CutState : uint8_t {
    None = 0,      // never cut off
    Cut = 1,       // cut off; nobody knows yet whether the plug has been out since
    Settled = 2,   // the unit then ran for a minute with its loads off: the next power-on is a replug
    Released = 3,  // back to normal; the record is history
};

enum class CutReason : uint8_t { Limit = 0, TestLimit = 1, Command = 2 };

constexpr std::string_view to_string(CutReason reason)
{
    switch (reason) {
    case CutReason::Limit:     return "limit";
    case CutReason::TestLimit: return "test_limit";
    case CutReason::Command:   return "command";
    }
    return "unknown";
}

// The last cut-off, in flash. Fixed layout: a change needs a new version.
struct CutOffRecord {
    static constexpr uint8_t kVersion = 1;
    static constexpr uint8_t kMaxTries = 3;
    static constexpr uint32_t kSettledS = 60;
    static constexpr uint32_t kNormalRunS = 600;  // a normal run this long ends the row of tries
    static constexpr int64_t kReplugS = 5;

    uint8_t version = kVersion;
    CutState state = CutState::None;
    CutReason reason = CutReason::Limit;
    uint8_t tries = 0;     // cut-offs by the limit without a ten-minute normal run between them
    uint8_t held = 0;      // 1: the unit was found to have been without power for a while after it
    uint8_t failed = 0;    // 0, or one of these two
    static constexpr uint8_t kStillRunning = 1;  // two seconds after it, or did not try
    static constexpr uint8_t kCameBack = 2;      // U15 opened but did not stay off
    uint16_t mean_ma = 0;  // the ten-second mean that led to it, or at the command
    uint16_t limit_ma = 0;
    uint16_t reserved = 0;
    uint32_t reserved2 = 0;
    int64_t time_s = 0;  // Unix time; 0: the clock was not set

    constexpr bool valid() const
    {
        return version == kVersion && state <= CutState::Released && reason <= CutReason::Command;
    }
    constexpr bool holds_loads() const { return state == CutState::Cut || state == CutState::Settled; }
};
static_assert(sizeof(CutOffRecord) == 24);

// The record to store right before a cut-off.
constexpr CutOffRecord cut_off(const CutOffRecord &before, CutReason reason, uint32_t mean_ma, uint16_t limit_ma,
                               int64_t time_s)
{
    CutOffRecord r;
    r.state = CutState::Cut;
    r.reason = reason;
    r.tries = before.tries;
    if (reason == CutReason::Limit && r.tries < UINT8_MAX) {
        ++r.tries;
    }
    r.mean_ma = static_cast<uint16_t>(mean_ma > UINT16_MAX ? UINT16_MAX : mean_ma);
    r.limit_ma = limit_ma;
    r.time_s = time_s;
    return r;
}

// What to do when the mean is above the limit.
enum class OverLimit : uint8_t {
    CutOff,    // switch the unit off at U15
    HoldOnly,  // U15 does not stay off: restart with the loads held off instead
    Nothing,   // the loads are off already and U15 does not stay off: nothing is left to do
};

// After three cut-offs in a row U15 is only used again if it is known to have kept the unit without
// power after the last one. Otherwise cutting would just restart the unit for ever.
constexpr OverLimit over_limit(const CutOffRecord &last)
{
    if (last.tries < CutOffRecord::kMaxTries || last.held != 0) {
        return OverLimit::CutOff;
    }
    return last.holds_loads() ? OverLimit::Nothing : OverLimit::HoldOnly;
}

// At start: a power-on after the unit had settled is somebody's replug (or RESET), so it may run
// normally again. True if the record changed and must be stored.
constexpr bool release_at_start(CutOffRecord &r, bool power_on)
{
    if (r.state != CutState::Settled || !power_on) {
        return false;
    }
    r.state = CutState::Released;
    return true;
}

// At a start that followed the cut-off within a moment: U15 did not stay off. True if the record changed.
constexpr bool came_back_at_start(CutOffRecord &r)
{
    if (r.state != CutState::Cut || r.failed != 0) {
        return false;
    }
    r.failed = CutOffRecord::kCameBack;
    return true;
}

// Once a second while the loads are held off. `now_s`: Unix time if the clock is set. `power_on`: this
// start was a power-on. True if the record changed: store it, and restart if it no longer holds.
//
// If U15 lets go by itself, the unit is back within a fraction of a second. If it was without power
// for five seconds or more, U15 stayed off and somebody pulled the plug (or the mains failed).
constexpr bool step_hold(CutOffRecord &r, uint32_t uptime_s, std::optional<int64_t> now_s, bool power_on)
{
    if (r.state != CutState::Cut) {
        return false;
    }
    if (power_on && r.failed == 0 && r.time_s > 0 && now_s) {
        if (*now_s - static_cast<int64_t>(uptime_s) - r.time_s < CutOffRecord::kReplugS) {
            return came_back_at_start(r);
        }
        r.held = 1;
        r.state = r.tries < CutOffRecord::kMaxTries ? CutState::Released : CutState::Settled;
        return true;
    }
    if (uptime_s >= CutOffRecord::kSettledS) {
        r.state = CutState::Settled;
        return true;
    }
    return false;
}

}  // namespace board
