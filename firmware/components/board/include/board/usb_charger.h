// Tells a USB-A wall charger from a computer by the two USB data lines (revision 2.0). Pure, tested on
// the PC against a model of what can be at the other end; the pins are in src/usb_lines.cpp.
//
// Behind an A-to-C cable both show the default class on CC. A dedicated charging port joins D+ and D-
// with at most 200 Ohm (USB BC 1.2, 1.4.7; TI TPS2513A, 8.3.2). A computer does not: each line has its
// own pull-down of about 15 kOhm there, also while it sleeps, and a cable without data wires leaves both
// open. So one line is driven high, the other gets the chip's weak pull-down (45 kOhm) and is read:
//
//   charger with joined lines   2.6 V or more   high for certain (0.75 VDD = 2.48 V)
//   computer, or no data wires  0 V             low for certain (0.25 VDD = 0.83 V)
//   divider (Apple and others)  1.2 to 1.6 V    between the two: unclear, may read either way
//
// Then the same the other way round, with both released in between, several times. Anything but a clear
// answer every time counts as no charger.
//
// D+ is driven first: that is what a computer sees from the USB port anyway (its pull-up is on D+). It
// fails the first reading, so D- is never driven towards a computer, which could take that for a
// wake-up signal.
//
// NOT RUN ON A BOARD.
#pragma once

#include <cstdint>
#include <initializer_list>

namespace board {

enum class UsbLine : uint8_t { Dp, Dm };

enum class DataLines : uint8_t {
    NotJoined,  // D- does not follow D+: a computer, a cable without data wires, or a divider
    Unclear,    // it did once, but not every time
    Joined,     // a dedicated charging port
};

constexpr const char *to_string(DataLines lines)
{
    switch (lines) {
    case DataLines::NotJoined: return "not joined";
    case DataLines::Unclear:   return "unclear";
    case DataLines::Joined:    return "joined: a charger";
    }
    return "?";
}

inline constexpr int kDataLineRounds = 3;

// `Lines` has drive_high(line): that line high, weakly, the other with a pull-down; release(): both with a
// pull-down; and steady(line, high): whether every one of several readings gives that level. The first two
// wait until the lines have settled.
template <typename Lines>
DataLines probe_data_lines(Lines &lines)
{
    const auto both = [&lines](bool high) { return lines.steady(UsbLine::Dp, high) && lines.steady(UsbLine::Dm, high); };
    lines.drive_high(UsbLine::Dp);
    if (!both(true)) {
        return DataLines::NotJoined;
    }
    for (int round = 0; round < kDataLineRounds; ++round) {
        for (const UsbLine line : {UsbLine::Dm, UsbLine::Dp}) {
            // Released, both must fall: a line that is high by itself proves nothing.
            lines.release();
            if (!both(false)) {
                return DataLines::Unclear;
            }
            lines.drive_high(line);
            if (!both(true)) {
                return DataLines::Unclear;
            }
        }
    }
    return DataLines::Joined;
}

}  // namespace board
