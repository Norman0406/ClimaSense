#include <algorithm>
#include <set>
#include <vector>

#include <gtest/gtest.h>

#include "board/load_interlock.h"
#include "board/pins.h"
#include "board/revision.h"
#include "ota/logic.h"

using board::PinMap;
using board::Revision;

TEST(LoadInterlock, OrderlyStopAllowsPeripheralCleanupUntilForced)
{
    board::LoadInterlock loads;
    EXPECT_FALSE(loads.blocked());
    EXPECT_FALSE(loads.forced());
    loads.block();
    EXPECT_TRUE(loads.blocked());
    EXPECT_FALSE(loads.forced());
    loads.force();
    EXPECT_TRUE(loads.blocked());
    EXPECT_TRUE(loads.forced());
}

TEST(LoadInterlock, DirectCutoffSurvivesLateStopRequestsAndIsolationRetries)
{
    board::LoadInterlock loads;
    loads.force();
    EXPECT_TRUE(loads.blocked());
    EXPECT_TRUE(loads.forced());
    loads.block();
    EXPECT_TRUE(loads.forced());
    loads.force();
    EXPECT_TRUE(loads.blocked());
    EXPECT_TRUE(loads.forced());
}

namespace {

std::vector<int> used_pins(const PinMap &m)
{
    std::vector<int> all{m.i2c_sens_sda, m.i2c_sens_scl, m.i2c_qwiic_sda, m.i2c_qwiic_scl, m.sens_en, m.qwiic_en,
                         m.bmp_int,      m.led_g,        m.led_r,         m.led_b,         m.button,  m.epd_mosi,
                         m.epd_sck,      m.epd_cs,       m.epd_en_n,        m.epd_rst,       m.epd_busy,
                         m.mic_sck,      m.mic_ws,       m.mic_sd,        m.cc_sense,
                         m.radar_tx,     m.radar_rx,     m.radar_en};
    std::erase(all, board::kNoPin);
    return all;
}

}  // namespace

// --- The board ID ---------------------------------------------------------------------------------

TEST(BoardId, RejectAmbiguousAndChangedIdentityBeforeSelectingPins)
{
    using enum board::Revision;
    EXPECT_TRUE(board::valid_identity(R1_0, R1_0, 0));
    EXPECT_TRUE(board::valid_identity(R2_0, R2_0, static_cast<uint8_t>(R2_0)));
    EXPECT_FALSE(board::valid_identity(R1_0, R1_0, static_cast<uint8_t>(R2_0)));
    EXPECT_FALSE(board::valid_identity(R2_0, R1_0, 0));
    EXPECT_FALSE(board::valid_identity(Unknown, Unknown, 0));
    EXPECT_FALSE(board::valid_identity(R2_0, R2_0, 255));
}

TEST(BoardId, OpenPinIsRevision1)
{
    EXPECT_EQ(board::classify_board_id(true, false), Revision::R1_0);
}

TEST(BoardId, PinHeldLowIsRevision2)
{
    EXPECT_EQ(board::classify_board_id(false, false), Revision::R2_0);
}

TEST(BoardId, AnythingElseIsUnknown)
{
    EXPECT_EQ(board::classify_board_id(true, true), Revision::Unknown);    // pulled high: a later board
    EXPECT_EQ(board::classify_board_id(false, true), Revision::Unknown);   // against both pulls: not a board
}

TEST(BoardId, Names)
{
    EXPECT_EQ(board::to_string(Revision::R1_0), "1.0");
    EXPECT_EQ(board::to_string(Revision::R2_0), "2.0");
    EXPECT_EQ(board::to_string(Revision::Unknown), "unknown");
}

TEST(BoardId, OnlyRevision1TakesFirmwareThatDoesNotReadTheId)
{
    EXPECT_EQ(board::min_firmware(Revision::R1_0), "");
    EXPECT_EQ(board::min_firmware(Revision::Unknown), board::kFirstRevisionAwareFirmware);
}

TEST(BoardId, Revision2RequiresPowerAdmission)
{
    EXPECT_EQ(board::min_firmware(Revision::R2_0), board::kFirstRevision2Firmware);
    // 0.9.0 to 0.14.0 read the ID but carry 2.0's map from before 2026-12-07.
    EXPECT_TRUE(ota::below_floor("0.14.0", board::min_firmware(Revision::R2_0)));
    EXPECT_TRUE(ota::below_floor("0.9.0", board::min_firmware(Revision::R2_0)));
    const auto floor = board::min_firmware(Revision::R2_0);
    EXPECT_TRUE(ota::below_floor("0.15.0", floor));
    EXPECT_EQ(ota::decide("0.20.0", "0.19.1+abcdef", true, floor, ""), ota::Decision::BelowFloor);
    EXPECT_EQ(ota::decide("0.20.0", "main-abcdef", true, floor, ""), ota::Decision::NotComparable);
    EXPECT_FALSE(ota::below_floor("0.20.0", floor));
    // The first firmware that reads the ID stays what CLAUDE.md and the README say.
    EXPECT_EQ(board::kFirstRevisionAwareFirmware, "0.9.0");
}

// --- Pin maps -------------------------------------------------------------------------------------

TEST(PinMap, NoPinTwiceAndNeverTheBoardIdPin)
{
    for (const Revision r : {Revision::R1_0, Revision::R2_0, Revision::Unknown}) {
        const auto pins = used_pins(board::pin_map(r));
        EXPECT_EQ(std::set<int>(pins.begin(), pins.end()).size(), pins.size()) << board::to_string(r);
        EXPECT_EQ(std::count(pins.begin(), pins.end(), board::kBoardIdPin), 0) << board::to_string(r);
    }
}

TEST(PinMap, Revision1AsOnTheBoard)  // docs/hardware/schematic.md
{
    const PinMap &m = board::pin_map(Revision::R1_0);
    EXPECT_EQ(m.i2c_sens_sda, 6);
    EXPECT_EQ(m.i2c_sens_scl, 7);
    EXPECT_EQ(m.i2c_qwiic_sda, 19);
    EXPECT_EQ(m.i2c_qwiic_scl, 20);
    EXPECT_EQ(m.sens_en, 18);
    EXPECT_EQ(m.cc_sense, board::kNoPin);
    EXPECT_EQ(m.qwiic_en, 11);
    EXPECT_EQ(m.bmp_int, 10);
    EXPECT_EQ(m.led_g, 21);
    EXPECT_EQ(m.led_r, 22);
    EXPECT_EQ(m.led_b, 23);
    EXPECT_EQ(m.button, 9);
    EXPECT_EQ(m.epd_cs, board::kNoPin);  // no display
    EXPECT_EQ(m.mic_sd, board::kNoPin);  // no microphone
    EXPECT_EQ(m.radar_en, board::kNoPin);  // no radar
}

TEST(PinMap, Revision2AsOnTheBoard)  // docs/hardware/rev-2.0.md, "Pin map"
{
    const PinMap &m = board::pin_map(Revision::R2_0);
    EXPECT_EQ(m.sens_en, 10);  // IO1 until 2026-12-08, IO8 until 2026-12-09
    EXPECT_EQ(m.cc_sense, 1);  // the USB-C source's current, on an ADC1 pin
    EXPECT_EQ(m.bmp_int, board::kNoPin);  // dropped for the microphone (2026-12-06)
    EXPECT_EQ(m.mic_sck, 4);
    EXPECT_EQ(m.mic_ws, 0);
    EXPECT_EQ(m.mic_sd, 5);
    // the radar on the Qwiic port's pins (2026-12-09): IO18 out to its RX, IO19 in from its TX
    EXPECT_EQ(m.radar_tx, 18);
    EXPECT_EQ(m.radar_rx, 19);
    EXPECT_EQ(m.radar_en, 3);
    EXPECT_EQ(m.qwiic_en, board::kNoPin);
    EXPECT_EQ(m.i2c_qwiic_sda, board::kNoPin);
    EXPECT_EQ(m.i2c_qwiic_scl, board::kNoPin);
    EXPECT_EQ(m.epd_mosi, 16);
    EXPECT_EQ(m.epd_sck, 15);
    EXPECT_EQ(m.epd_cs, 17);
    EXPECT_EQ(m.epd_en_n, 20);
    EXPECT_EQ(m.epd_rst, 8);   // IO10 until 2026-12-09
    EXPECT_EQ(m.epd_busy, 6);
    EXPECT_EQ(m.i2c_sens_sda, 11);
    // the rest as on 1.0
    const PinMap &r1 = board::pin_map(Revision::R1_0);
    EXPECT_EQ(m.i2c_sens_scl, r1.i2c_sens_scl);
    EXPECT_EQ(m.led_g, r1.led_g);
    EXPECT_EQ(m.led_r, r1.led_r);
    EXPECT_EQ(m.led_b, r1.led_b);
    EXPECT_EQ(m.button, r1.button);
}

TEST(BoardParts, OnlyRevision2HasTheMicrophoneAndTheLightSensor)
{
    EXPECT_FALSE(board::parts(Revision::R1_0).microphone);
    EXPECT_FALSE(board::parts(Revision::R1_0).light_sensor);
    EXPECT_TRUE(board::parts(Revision::R2_0).microphone);
    EXPECT_TRUE(board::parts(Revision::R2_0).light_sensor);
    EXPECT_FALSE(board::parts(Revision::Unknown).microphone);
    EXPECT_FALSE(board::parts(Revision::Unknown).light_sensor);
    EXPECT_EQ(board::parts(Revision::R1_0).pressure_sensor, "BMP580");
    EXPECT_EQ(board::parts(Revision::R2_0).pressure_sensor, "BMP581");
    EXPECT_EQ(board::parts(Revision::Unknown).pressure_sensor, "BMP58x");
    // The microphone's pins are where the board says it has one.
    for (const Revision r : {Revision::R1_0, Revision::R2_0, Revision::Unknown}) {
        EXPECT_EQ(board::pin_map(r).mic_sd != board::kNoPin, board::parts(r).microphone) << board::to_string(r);
    }
}

TEST(PinMap, UnknownBoardHasOnlyWhatEveryRevisionShares)
{
    const PinMap &m = board::pin_map(Revision::Unknown);
    EXPECT_EQ(used_pins(m).size(), 4u);  // the LED's three colours and the button
    for (const Revision r : {Revision::R1_0, Revision::R2_0}) {
        const PinMap &k = board::pin_map(r);
        EXPECT_EQ(m.led_g, k.led_g);
        EXPECT_EQ(m.led_r, k.led_r);
        EXPECT_EQ(m.led_b, k.led_b);
        EXPECT_EQ(m.button, k.button);
    }
    EXPECT_EQ(m.sens_en, board::kNoPin);
    EXPECT_EQ(m.i2c_sens_sda, board::kNoPin);
}

TEST(SwitchedPower, WarmBootParksClocksAndReleasesEnablesLast)
{
    std::vector<int> clocks, inputs, off, released;
    const int result = board::prepare_rev2_pins(
        [&](int pin, bool clock) {
            EXPECT_TRUE(off.empty());
            (clock ? clocks : inputs).push_back(pin);
            return 0;
        },
        [&](int pin) {
            EXPECT_TRUE(released.empty());
            off.push_back(pin);
            return 0;
        },
        [&](int pin) {
            EXPECT_EQ(off.size(), 2u);
            released.push_back(pin);
            return 0;
        });
    EXPECT_EQ(result, 0);
    EXPECT_EQ(clocks, (std::vector<int>{4, 0}));
    EXPECT_EQ(inputs, (std::vector<int>{5, 11, 7, 18, 19}));
    EXPECT_EQ(off, (std::vector<int>{10, 3}));
    EXPECT_EQ(released, (std::vector<int>{4, 0, 5, 11, 7, 18, 19, 10, 3}));
}

TEST(SwitchedPower, EverySetupFailureReturnsToEmergencyIsolation)
{
    for (int fail = 1; fail <= 18; ++fail) {
        int calls = 0;
        auto step = [&](int) { return ++calls == fail ? -fail : 0; };
        EXPECT_EQ(board::prepare_rev2_pins([&](int pin, bool) { return step(pin); }, step, step), -fail);
        EXPECT_EQ(calls, fail);
    }
}
