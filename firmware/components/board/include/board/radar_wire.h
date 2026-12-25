// The wire test of the radar connector J6 without a module (revision 2.0, finding F203): a wire from
// the C6's transmit line to its receive line, J6 pins 1 and 2 or test pads TP25 and TP16, must carry
// levels and serial data. Without the wire the same test must say "open", or the two are shorted.
// Pure part, tested on the PC.
#pragma once

#include <cstdint>
#include <string_view>

namespace board {

struct RadarWireLevels {
    // Both lines inputs, with the chip's pull-ups and then its pull-downs.
    bool tx_pulled_up = false;
    bool rx_pulled_up = false;
    bool tx_pulled_down = false;
    bool rx_pulled_down = false;
    // The receive line pulled against the driven transmit line. Not measured if a line is stuck.
    bool rx_at_tx_low = false;
    bool rx_at_tx_high = false;
};

enum class RadarWire : uint8_t {
    NotRun,
    Wired,        // levels and data come back
    Open,         // the receive line does not follow
    TxStuckLow,   // a short to ground
    TxStuckHigh,  // a short to a supply
    RxStuckLow,
    RxStuckHigh,
    Unclear,      // follows one level only
    EchoFailed,   // the levels follow, the data does not
};

constexpr bool stuck(const RadarWireLevels &l)
{
    return !l.tx_pulled_up || l.tx_pulled_down || !l.rx_pulled_up || l.rx_pulled_down;
}

// What the levels say; Wired is then confirmed with data.
constexpr RadarWire judge(const RadarWireLevels &l)
{
    if (!l.tx_pulled_up) return RadarWire::TxStuckLow;
    if (l.tx_pulled_down) return RadarWire::TxStuckHigh;
    if (!l.rx_pulled_up) return RadarWire::RxStuckLow;
    if (l.rx_pulled_down) return RadarWire::RxStuckHigh;
    if (!l.rx_at_tx_low && l.rx_at_tx_high) return RadarWire::Wired;
    // Not connected, the line follows its own pull: high at TX low, low at TX high.
    if (l.rx_at_tx_low && !l.rx_at_tx_high) return RadarWire::Open;
    return RadarWire::Unclear;
}

constexpr std::string_view to_string(RadarWire wire)
{
    switch (wire) {
    case RadarWire::NotRun:      return "not_run";
    case RadarWire::Wired:       return "wired";
    case RadarWire::Open:        return "open";
    case RadarWire::TxStuckLow:  return "tx_stuck_low";
    case RadarWire::TxStuckHigh: return "tx_stuck_high";
    case RadarWire::RxStuckLow:  return "rx_stuck_low";
    case RadarWire::RxStuckHigh: return "rx_stuck_high";
    case RadarWire::Unclear:     return "unclear";
    case RadarWire::EchoFailed:  return "echo_failed";
    }
    return "not_run";
}

}  // namespace board
