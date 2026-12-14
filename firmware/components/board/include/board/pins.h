// ClimaSense pin maps, one per board revision (ESP32-C6-WROOM-1-N8).
// Source of truth: docs/hardware/schematic.md, "ESP32-C6-WROOM-1 pin assignment" (revision 1.0),
// and docs/hardware/rev-2.0.md, "Pin map" (revision 2.0). Keep them in step.
// The firmware reads the board ID (kBoardIdPin, board/revision.h) at start and then uses the map
// of that revision: board::pins() (board/board.h). Only board.cpp, led.cpp, button.cpp and the
// sensor bus code should need these directly. Pure (GPIO numbers as int), tested on the PC.
#pragma once

#include "board/revision.h"

namespace board {

inline constexpr int kNoPin = -1;  // not on this board

// The board ID: open on revision 1.0, pulled to ground by R22 on revision 2.0.
inline constexpr int kBoardIdPin = 2;

struct PinMap {
    // Sensor bus: SHT45, SCD41, SGP41, BMP58x (and on revision 2.0 the light sensor VEML6031X00) and
    // nothing else. IO6/IO7 are the C6's low-power I2C pins. Pull-ups (4.7 kOhm) go to the switchable
    // sensor rail +3V3_SENS.
    int i2c_sens_sda = kNoPin;
    int i2c_sens_scl = kNoPin;
    // Qwiic connector (revision 1.0): own bus, pull-ups (4.7 kOhm) to the switchable rail +3V3_QWIIC.
    int i2c_qwiic_sda = kNoPin;
    int i2c_qwiic_scl = kNoPin;
    // Sensor rail enable: high = on. Revision 1.0: held high by a pull-up (R5), so the rail is on
    // during reset. Revision 2.0: held low by R21, so the rail is off until init() switches it on.
    int sens_en = kNoPin;
    // USB-C source's current advertisement (revision 2.0), an ADC input: CC1 and CC2 each through
    // 100 kOhm to one node with 100 nF to ground. The node shows 0.512 of the voltage on the CC line
    // that faces the source: below 0.338 V the source offers USB's default (500 mA from a USB 2.0
    // port), up to 0.630 V 1.5 A, above that 3.0 A; below about 0.10 V no source pull-up is seen
    // (docs/hardware/rev-2.0.md, "Firmware"). Read every 10 ms or so (board.cpp,
    // board/source_current.h).
    int cc_sense = kNoPin;
    // Qwiic rail enable: high = on, held low by a 100 kOhm pull-down until firmware turns it on.
    // Before switching either rail off, stop driving that bus's SDA/SCL: the pull-ups sit on the
    // switched rail and driven pins would feed the unpowered devices through their inputs.
    int qwiic_en = kNoPin;
    // Radar presence module J6 (revision 2.0): a Hi-Link HLK-LD2412 or HLK-LD2410S, one fitted by hand,
    // on one serial port. radar_tx is the C6's transmit line, into the module's RX pin; radar_rx the
    // C6's receive line, from the module's TX pin. radar_en switches the LD2412's 5 V (U13, TPS25200;
    // high = on, held low by R15 until firmware turns it on). The LD2410S uses U14 on +3V3, enabled by sens_en.
    // While a module's supply is off, its RX pin must not be driven high (and the chip's pull-ups on
    // IO18 and IO19 from reset must be off): both lines are plain inputs until a radar driver takes them.
    int radar_tx = kNoPin;
    int radar_rx = kNoPin;
    int radar_en = kNoPin;
    // BMP580 interrupt (revision 1.0 only). Floats until the BMP580 is configured: enable the
    // internal pull-down.
    int bmp_int = kNoPin;
    // Microphone ICS-43434 (revision 2.0), I2S: bit clock, word select, data out of the microphone.
    // The microphone is on the sensor rail: SCK and WS must not run while that rail is off (TDK), so
    // they are held low as plain outputs whenever I2S is not running. SD is high impedance outside
    // the microphone's half frame and held low by R25 (100 kOhm): a plain input, no internal pull.
    int mic_sck = kNoPin;
    int mic_ws = kNoPin;
    int mic_sd = kNoPin;
    // RGB status LED, each colour active low.
    int led_g = kNoPin;
    int led_r = kNoPin;
    int led_b = kNoPin;
    // Combined BOOT/user button: low when pressed (10 kOhm pull-up). Strapping pin: held low at
    // reset it enters USB download mode.
    int button = kNoPin;
    // E-paper display (revision 2.0): SPI, data/command, reset (active low, held high by R8),
    // busy (driven by the panel, floats without one). CS is held high by R20.
    int epd_mosi = kNoPin;
    int epd_sck = kNoPin;
    int epd_cs = kNoPin;
    int epd_dc = kNoPin;
    int epd_rst = kNoPin;
    int epd_busy = kNoPin;
};

// The LED and the button are on the same pins on every revision so far: a board whose ID the
// firmware does not know still shows its state and opens the setup portal.
inline constexpr PinMap kPinsUnknown{
    .led_g = 21, .led_r = 22, .led_b = 23,  // G, R, B on IO21..IO23 (not R, G, B)
    .button = 9,
};

inline constexpr PinMap kPinsRev1_0{
    .i2c_sens_sda = 6, .i2c_sens_scl = 7,
    .i2c_qwiic_sda = 19, .i2c_qwiic_scl = 20,
    .sens_en = 18,  // 100 kOhm pull-up
    .qwiic_en = 11,
    .bmp_int = 10,
    .led_g = 21, .led_r = 22, .led_b = 23,
    .button = 9,
};

// Changed against 1.0: the display on six pins, the microphone on three, and the BMP580's interrupt
// and UART0 dropped (decided 2026-12-06). Re-assigned on 2026-12-07 so that the board can be routed
// (docs/hardware/rev-2.0.md, "Pin map"): every line to the sensor island leaves the module's lower
// pin row (MIC_SCK IO4, MIC_SD IO5, MIC_WS IO0, SENS_EN IO1 until 2026-12-08, IO8 since), the
// display's RST and BUSY take IO10 and IO11, its MOSI, SCK, CS and DC and the Qwiic lines the upper
// row. On 2026-12-09 the Qwiic port gave way to the radar module: its bus pins carry the radar's
// serial lines (IO18 out, IO19 in) and QWIIC_EN's IO3 is RADAR_EN. Since 2026-12-08 IO1 (ADC1 channel 1) reads the USB-C source's current advertisement and
// SENS_EN was on IO8 until 2026-12-09; since then (sensor rail off by default) SENS_EN is on IO10,
// held low by R21, and the panel's reset on IO8, held high by R8 (and the strapping pin high, as before). The console is on USB
// Serial/JTAG; IO16 (DC here) is UART0's TX, which the start-up code's messages toggle while CS is
// high.
inline constexpr PinMap kPinsRev2_0{
    .i2c_sens_sda = 6, .i2c_sens_scl = 7,
    .sens_en = 10,  // R21 pull-down: the sensor rail is off until init() switches it on
    .cc_sense = 1,  // ADC1 channel 1
    .radar_tx = 18, .radar_rx = 19,
    .radar_en = 3,  // R15 pull-down
    .mic_sck = 4, .mic_ws = 0, .mic_sd = 5,
    .led_g = 21, .led_r = 22, .led_b = 23,
    .button = 9,
    .epd_mosi = 20, .epd_sck = 15, .epd_cs = 17, .epd_dc = 16, .epd_rst = 8, .epd_busy = 11,  // RST: R8 pull-up
};

constexpr const PinMap &pin_map(Revision revision)
{
    switch (revision) {
    case Revision::R1_0:
        return kPinsRev1_0;
    case Revision::R2_0:
        return kPinsRev2_0;
    case Revision::Unknown:
        break;
    }
    return kPinsUnknown;
}

// I2C addresses of the sensors: sensors/devices.h.

}  // namespace board
