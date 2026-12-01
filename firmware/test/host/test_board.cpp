#include <algorithm>
#include <set>
#include <vector>

#include <gtest/gtest.h>

#include "board/pins.h"
#include "board/revision.h"

using board::PinMap;
using board::Revision;

namespace {

std::vector<int> used_pins(const PinMap &m)
{
    std::vector<int> all{m.i2c_sens_sda, m.i2c_sens_scl, m.i2c_qwiic_sda, m.i2c_qwiic_scl, m.sens_en, m.qwiic_en,
                         m.bmp_int,      m.led_g,        m.led_r,         m.led_b,         m.button,  m.epd_mosi,
                         m.epd_sck,      m.epd_cs,       m.epd_dc,        m.epd_rst,       m.epd_busy};
    std::erase(all, board::kNoPin);
    return all;
}

}  // namespace

// --- The board ID ---------------------------------------------------------------------------------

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
    EXPECT_EQ(board::min_firmware(Revision::R2_0), board::kFirstRevisionAwareFirmware);
    EXPECT_EQ(board::min_firmware(Revision::Unknown), board::kFirstRevisionAwareFirmware);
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
    EXPECT_EQ(m.qwiic_en, 11);
    EXPECT_EQ(m.bmp_int, 10);
    EXPECT_EQ(m.led_g, 21);
    EXPECT_EQ(m.led_r, 22);
    EXPECT_EQ(m.led_b, 23);
    EXPECT_EQ(m.button, 9);
    EXPECT_EQ(m.epd_cs, board::kNoPin);  // no display
}

TEST(PinMap, Revision2AsOnTheBoard)  // docs/hardware/rev-2.0.md, "Pin map"
{
    const PinMap &m = board::pin_map(Revision::R2_0);
    EXPECT_EQ(m.sens_en, 10);
    EXPECT_EQ(m.bmp_int, 0);
    EXPECT_EQ(m.qwiic_en, 11);
    EXPECT_EQ(m.epd_mosi, 3);
    EXPECT_EQ(m.epd_sck, 18);
    EXPECT_EQ(m.epd_cs, 15);
    EXPECT_EQ(m.epd_dc, 4);
    EXPECT_EQ(m.epd_rst, 5);
    EXPECT_EQ(m.epd_busy, 1);
    // the rest as on 1.0
    const PinMap &r1 = board::pin_map(Revision::R1_0);
    EXPECT_EQ(m.i2c_sens_sda, r1.i2c_sens_sda);
    EXPECT_EQ(m.i2c_sens_scl, r1.i2c_sens_scl);
    EXPECT_EQ(m.i2c_qwiic_sda, r1.i2c_qwiic_sda);
    EXPECT_EQ(m.i2c_qwiic_scl, r1.i2c_qwiic_scl);
    EXPECT_EQ(m.led_g, r1.led_g);
    EXPECT_EQ(m.led_r, r1.led_r);
    EXPECT_EQ(m.led_b, r1.led_b);
    EXPECT_EQ(m.button, r1.button);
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
