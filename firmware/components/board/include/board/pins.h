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
    // Sensor bus: SHT45, SCD41, SGP41, BMP580 (and on revision 2.0 the light sensor VEML6031X00) and
    // nothing else. IO6/IO7 are the C6's low-power I2C pins. Pull-ups (4.7 kOhm) go to the switchable
    // sensor rail +3V3_SENS.
    int i2c_sens_sda = kNoPin;
    int i2c_sens_scl = kNoPin;
    // Qwiic connector: own bus, pull-ups (4.7 kOhm) to the switchable rail +3V3_QWIIC.
    int i2c_qwiic_sda = kNoPin;
    int i2c_qwiic_scl = kNoPin;
    // Sensor rail enable: high = on, held high by a pull-up, so the rail is on during reset.
    int sens_en = kNoPin;
    // Qwiic rail enable: high = on, held low by a 100 kOhm pull-down until firmware turns it on.
    // Before switching either rail off, stop driving that bus's SDA/SCL: the pull-ups sit on the
    // switched rail and driven pins would feed the unpowered devices through their inputs.
    int qwiic_en = kNoPin;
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
    // E-paper display (revision 2.0): SPI, data/command, reset (active low, held high by R21),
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

// Changed against 1.0: SENS_EN IO18 -> IO10, the display on six pins, and (decided 2026-12-06) the
// BMP580's interrupt and UART0 dropped for the microphone: MIC_SD on IO0 (module pin 8, BMP_INT's
// track), MIC_SCK on IO16 (pin 25) and MIC_WS on IO17 (pin 24). The console is on USB Serial/JTAG.
inline constexpr PinMap kPinsRev2_0{
    .i2c_sens_sda = 6, .i2c_sens_scl = 7,
    .i2c_qwiic_sda = 19, .i2c_qwiic_scl = 20,
    .sens_en = 10,  // R5 pull-up
    .qwiic_en = 11,
    .mic_sck = 16, .mic_ws = 17, .mic_sd = 0,
    .led_g = 21, .led_r = 22, .led_b = 23,
    .button = 9,
    .epd_mosi = 3, .epd_sck = 18, .epd_cs = 15, .epd_dc = 4, .epd_rst = 5, .epd_busy = 1,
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
