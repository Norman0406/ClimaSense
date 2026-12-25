#pragma once

#include "board/source_current.h"

namespace board {

// Only completed conversions count. Never treat a failed ADC read as zero volts.
struct CcPoll {
    std::array<int, 4> mv;
    unsigned count;

    SourceCurrent reading() const
    {
        return count == mv.size() ? classify_cc_poll(mv) : SourceCurrent::Unknown;
    }
};

struct CcRange {
    uint32_t polls = 0;
    uint32_t errors = 0;
    uint32_t ambiguous = 0;
    int min_mv = 0;
    int max_mv = 0;

    void record(const CcPoll &poll, SourceCurrent reading)
    {
        if (poll.count != poll.mv.size()) {
            if (errors != UINT32_MAX) ++errors;
            return;
        }
        if (!polls) min_mv = max_mv = poll.mv.front();
        for (int mv : poll.mv) {
            if (mv < min_mv) min_mv = mv;
            if (mv > max_mv) max_mv = mv;
        }
        if (polls != UINT32_MAX) ++polls;
        if (reading == SourceCurrent::Unknown && ambiguous != UINT32_MAX) ++ambiguous;
    }
};

struct CcDiagnostics {
    CcRange startup;
    CcRange wifi;
    // The longest time between two polls since start: 10 ms, and more while a flash write stops
    // the processor (it cannot answer a weaker source meanwhile).
    uint32_t longest_gap_ms = 0;
};

// Trivial RTC storage, never consulted by admission or recovery.
struct CcWithdrawal {
    static constexpr uint32_t kTag = 0x43435731;
    uint32_t tag;
    CcPoll poll;
    uint8_t wifi;
    uint8_t host;
    PowerMode mode;

    bool valid(bool software_reset) const
    {
        return software_reset && tag == kTag && poll.count <= poll.mv.size() && wifi <= 1 && host <= 1;
    }
};

}  // namespace board
