// Slows down a unit that keeps losing power as soon as it switches its loads on (revision 2.0,
// finding F259). Pure, tested on the PC.
//
// On a supply that offers 3 A and sags under load, the board's own voltage supervisor (U16, 3.02 to
// 3.14 V) resets the chip before the chip's brownout detector (2.51 V) sees anything. Such a reset
// looks like a new plug and RTC memory does not count, so the brownout lockout never acts and the
// unit would restart every few seconds, each time with a full display refresh. This count is in
// flash instead. It slows the starts down and never stops them for good: short mains interruptions
// and plugging in a few times look just the same.
#pragma once

#include <cstdint>

namespace board {

class StartGuard {
public:
    // A start has worked once the loads have run for this long.
    static constexpr uint32_t kSettledS = 60;
    // The count stops here, and with it the writes to flash.
    static constexpr uint8_t kMaxCount = 6;

    // `stored`: starts in a row that did not get that far. `counts`: this start came from a loss of
    // power or a crash, not from a deliberate restart.
    constexpr StartGuard(uint8_t stored, bool counts)
        : before_(stored > kMaxCount ? kMaxCount : stored), counts_(counts)
    {
    }

    uint8_t before() const { return before_; }

    // How long to wait with all loads off: not after up to two failed starts, then longer each time.
    constexpr uint32_t delay_s() const
    {
        if (!counts_ || before_ < 3) {
            return 0;
        }
        return before_ == 3 ? 30 : before_ == 4 ? 120 : 600;
    }

    // The count to store before the loads go on; the same as before() if nothing is to be written.
    constexpr uint8_t started() const
    {
        return counts_ && before_ < kMaxCount ? static_cast<uint8_t>(before_ + 1) : before_;
    }

private:
    uint8_t before_;
    bool counts_;
};

}  // namespace board
