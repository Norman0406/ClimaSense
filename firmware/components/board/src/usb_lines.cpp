#include "usb_lines.h"

#include "board/board.h"

#include "esp_rom_sys.h"
#include "soc/gpio_reg.h"
#include "soc/gpio_sig_map.h"
#include "soc/io_mux_reg.h"
#include "soc/soc.h"
#include "soc/usb_serial_jtag_reg.h"

namespace board {

namespace {

constexpr int kDm = 12;
constexpr int kDp = 13;
constexpr uint32_t kBoth = BIT(kDm) | BIT(kDp);

// 45 kOhm and a few hundred picofarads of cable: some 20 us each.
constexpr uint32_t kSettleUs = 500;
constexpr int kReadings = 5;
constexpr uint32_t kReadingUs = 50;

constexpr uint32_t kPulls = USB_SERIAL_JTAG_DP_PULLUP | USB_SERIAL_JTAG_DP_PULLDOWN | USB_SERIAL_JTAG_DM_PULLUP |
                            USB_SERIAL_JTAG_DM_PULLDOWN;

uint32_t mux_reg(int pin) { return IO_MUX_GPIO0_REG + 4 * pin; }
uint32_t out_sel_reg(int pin) { return GPIO_FUNC0_OUT_SEL_CFG_REG + 4 * pin; }

// Registers and not the GPIO driver: every register is put back exactly as it was, and the hand-over is a
// single write, so that a sleeping computer sees D+ stay high.
class Pins {
public:
    Pins()
        : conf0_(REG_READ(USB_SERIAL_JTAG_CONF0_REG)), mux_{REG_READ(mux_reg(kDm)), REG_READ(mux_reg(kDp))},
          out_sel_{REG_READ(out_sel_reg(kDm)), REG_READ(out_sel_reg(kDp))}
    {
    }

    ~Pins()
    {
        // The USB port first, while D+ is still held, then the pins.
        REG_WRITE(USB_SERIAL_JTAG_CONF0_REG, conf0_);
        REG_WRITE(GPIO_ENABLE_W1TC_REG, kBoth);
        REG_WRITE(GPIO_OUT_W1TC_REG, kBoth);
        for (const int pin : {kDm, kDp}) {
            REG_WRITE(mux_reg(pin), mux_[pin - kDm]);
            REG_WRITE(out_sel_reg(pin), out_sel_[pin - kDm]);
        }
    }

    Pins(const Pins &) = delete;
    Pins &operator=(const Pins &) = delete;

    void drive_high(UsbLine line)
    {
        const int driven = line == UsbLine::Dp ? kDp : kDm;
        const int other = line == UsbLine::Dp ? kDm : kDp;
        REG_WRITE(GPIO_ENABLE_W1TC_REG, BIT(other));
        set_mux(other, FUN_PD);
        REG_WRITE(GPIO_OUT_W1TS_REG, BIT(driven));
        REG_WRITE(GPIO_ENABLE_W1TS_REG, BIT(driven));
        set_mux(driven, 0);
        take();
        esp_rom_delay_us(kSettleUs);
    }

    void release()
    {
        REG_WRITE(GPIO_ENABLE_W1TC_REG, kBoth);
        set_mux(kDm, FUN_PD);
        set_mux(kDp, FUN_PD);
        take();
        esp_rom_delay_us(kSettleUs);
    }

    bool steady(UsbLine line, bool high) const
    {
        const uint32_t mask = BIT(line == UsbLine::Dp ? kDp : kDm);
        for (int i = 0; i < kReadings; ++i) {
            if (((REG_READ(GPIO_IN_REG) & mask) != 0) != high) {
                return false;
            }
            esp_rom_delay_us(kReadingUs);
        }
        return true;
    }

private:
    // A plain pin with its input on, the weakest drive strength (some 5 mA) and only this pull.
    static void set_mux(int pin, uint32_t pull)
    {
        REG_WRITE(out_sel_reg(pin), GPIO_FUNC0_OEN_SEL | SIG_GPIO_OUT_IDX);
        constexpr uint32_t drive = static_cast<uint32_t>(FUN_DRV_V) << FUN_DRV_S;
        constexpr uint32_t function = static_cast<uint32_t>(MCU_SEL_V) << MCU_SEL_S;
        const uint32_t rest = REG_READ(mux_reg(pin)) & ~(FUN_PU | FUN_PD | drive | function);
        REG_WRITE(mux_reg(pin), rest | FUN_IE | pull | (static_cast<uint32_t>(PIN_FUNC_GPIO) << MCU_SEL_S));
    }

    // The USB port off the pins, with its own pull-up on D+. That one stays on by itself: without the
    // override it would hold D+ up against the pull-down.
    void take() const
    {
        REG_WRITE(USB_SERIAL_JTAG_CONF0_REG,
                  (conf0_ & ~(USB_SERIAL_JTAG_USB_PAD_ENABLE | kPulls)) | USB_SERIAL_JTAG_PAD_PULL_OVERRIDE);
    }

    uint32_t conf0_;
    uint32_t mux_[2];
    uint32_t out_sel_[2];
};

}  // namespace

DataLines probe_usb_lines()
{
    Pins pins;
    return probe_data_lines(pins);
}

void recover_usb_lines()
{
    const uint32_t conf0 = REG_READ(USB_SERIAL_JTAG_CONF0_REG);
    if ((conf0 & USB_SERIAL_JTAG_USB_PAD_ENABLE) != 0) {
        return;
    }
    // The values from a power-on reset (reference manual, register 32.3).
    REG_WRITE(USB_SERIAL_JTAG_CONF0_REG, (conf0 & ~(kPulls | USB_SERIAL_JTAG_PAD_PULL_OVERRIDE)) |
                                             USB_SERIAL_JTAG_DP_PULLUP | USB_SERIAL_JTAG_USB_PAD_ENABLE);
    REG_WRITE(GPIO_ENABLE_W1TC_REG, kBoth);
    REG_WRITE(GPIO_OUT_W1TC_REG, kBoth);
    REG_CLR_BIT(mux_reg(kDm), FUN_PD);
    REG_CLR_BIT(mux_reg(kDp), FUN_PD);
}

}  // namespace board
