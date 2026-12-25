// The USB data lines D- (IO12) and D+ (IO13) as plain pins, for board/usb_charger.h. Internal to the component.
#pragma once

#include "board/usb_charger.h"

namespace board {

// One probe: takes the lines from the USB port, looks, and gives them back. About 15 ms, in which the
// console and flashing over USB do not work. Only while no computer is connected.
DataLines probe_usb_lines();

}  // namespace board
