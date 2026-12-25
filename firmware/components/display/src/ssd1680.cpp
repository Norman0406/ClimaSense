#include "display/ssd1680.h"

#include <initializer_list>
#include <optional>
#include <span>

namespace display {

namespace {

// Commands (specification, pages 15 to 24).
constexpr uint8_t kDriverOutputControl = 0x01;
constexpr uint8_t kDeepSleepMode = 0x10;
constexpr uint8_t kDataEntryMode = 0x11;
constexpr uint8_t kSoftwareReset = 0x12;
constexpr uint8_t kSupplyDetection = 0x14;  // "HV ready detection"
constexpr uint8_t kTemperatureSensor = 0x18;
constexpr uint8_t kMasterActivation = 0x20;
constexpr uint8_t kDisplayUpdateControl1 = 0x21;
constexpr uint8_t kDisplayUpdateControl2 = 0x22;
constexpr uint8_t kWriteRamNew = 0x24;  // "black/white RAM": the picture to show
constexpr uint8_t kWriteRamOld = 0x26;  // "red RAM": on this panel the picture shown before
constexpr uint8_t kReadStatus = 0x2F;
constexpr uint8_t kBorderWaveform = 0x3C;
constexpr uint8_t kRamXRange = 0x44;
constexpr uint8_t kRamYRange = 0x45;
constexpr uint8_t kRamXCounter = 0x4E;
constexpr uint8_t kRamYCounter = 0x4F;

// Border waveform (0x3C): 0x05 lets the border follow the full refresh's waveform, as Good
// Display's sample sets it; 0x80 holds it at VCOM during a partial refresh, so it does not flicker.
constexpr uint8_t kBorderFull = 0x05;
constexpr uint8_t kBorderPartial = 0x80;

// Update sequences (0x22): clock and analog on, read the temperature, load the waveform, drive
// the panel, analog and clock off. 0xF7 with display mode 1 (full), 0xFF with mode 2 (partial).
constexpr uint8_t kSequenceFull = 0xF7;
constexpr uint8_t kSequencePartial = 0xFF;
constexpr uint8_t kSequenceSupplyOn = 0xC0;   // clock and analog on, nothing else
constexpr uint8_t kSequenceSupplyOff = 0x03;  // analog and clock off

// Supply detection (SSD1680 Rev 1.4, p.25): up to 5 looks, 50 ms apart (10 ms x (4 + 1)); it ends
// when the voltages are there. The status byte (p.30): bit 5 set = not ready, bits 1..0 the chip ID,
// always 01, which tells a real answer from a line that nobody drives.
constexpr uint8_t kDetectFiveTimes50Ms = 0x45;
constexpr uint8_t kStatusNotReady = 0x20;
constexpr uint8_t kStatusChipIdMask = 0x03;
constexpr uint8_t kStatusChipId = 0x01;

// How long BUSY may take to go high after a command that sets it.
constexpr uint32_t kAssertTimeoutMs = 250;

constexpr uint8_t kLastGate = kPanelGates - 1;        // 249: fits one byte, the high byte is 0
constexpr uint8_t kLastRowByte = kPanelRowBytes - 1;  // 15

}  // namespace

PanelResult Ssd1680::send(uint8_t command, std::initializer_list<uint8_t> data)
{
    if (!bus_.command(command, std::span<const uint8_t>(data.begin(), data.size()))) {
        return std::unexpected(PanelError::Bus);
    }
    return {};
}

// Wakes the controller and sets it up for this panel; ends with the RAM address at its start.
PanelResult Ssd1680::start(uint8_t border)
{
    bus_.reset();
    if (!bus_.wait_idle(kResetTimeoutMs)) {
        return std::unexpected(PanelError::Timeout);
    }
    answered_ = true;
    if (auto r = send(kSoftwareReset); !r) {
        return r;
    }
    bus_.delay_ms(10);
    if (!bus_.wait_idle(kResetTimeoutMs)) {
        return std::unexpected(PanelError::Timeout);
    }
    // 250 gate lines, scanned in their natural order.
    if (auto r = send(kDriverOutputControl, {kLastGate, 0x00, 0x00}); !r) {
        return r;
    }
    // The address runs along a row of source lines first, then to the next gate line, both
    // counting up: the order of display::Frame.
    if (auto r = send(kDataEntryMode, {0x03}); !r) {
        return r;
    }
    if (auto r = send(kRamXRange, {0x00, kLastRowByte}); !r) {
        return r;
    }
    if (auto r = send(kRamYRange, {0x00, 0x00, kLastGate, 0x00}); !r) {
        return r;
    }
    if (auto r = send(kBorderWaveform, {border}); !r) {
        return r;
    }
    // Both RAMs as they are (not inverted); source output mode "S8 to S167", as Good Display's
    // sample sets it for this panel.
    if (auto r = send(kDisplayUpdateControl1, {0x00, 0x80}); !r) {
        return r;
    }
    // The controller's own temperature sensor; at reset it expects an external one.
    return send(kTemperatureSensor, {0x80});
}

PanelResult Ssd1680::write_ram(uint8_t command, const Frame &picture)
{
    if (auto r = send(kRamXCounter, {0x00}); !r) {
        return r;
    }
    if (auto r = send(kRamYCounter, {0x00, 0x00}); !r) {
        return r;
    }
    if (!bus_.command(command, picture)) {
        return std::unexpected(PanelError::Bus);
    }
    return {};
}

// Runs the update sequence, waits for it and sends the controller to sleep.
PanelResult Ssd1680::update(uint8_t sequence, uint32_t timeout_ms)
{
    if (auto r = send(kDisplayUpdateControl2, {sequence}); !r) {
        return r;
    }
    // Even a failed SPI transfer might have delivered the activation command.
    // SSD1680 pp.22,24: activation asserts BUSY, completion releases it and
    // sleep holds it high until reset. A stuck-low line must not look like success.
    // kAssertTimeoutMs is a firmware deadline, not a guaranteed controller response time.
    // Allow one extra reset-timeout window for a late BUSY release within
    // the 21 s startup budget. Never repeat activation or sleep blindly.
    bool off = false;
    if (!send(kMasterActivation)) {
        failed_step_ = "activation command not sent";
    } else if (!bus_.wait_busy(kAssertTimeoutMs)) {
        failed_step_ = "BUSY not high after activation";
    } else if (!bus_.wait_idle(timeout_ms) && !bus_.wait_idle(kResetTimeoutMs)) {
        failed_step_ = "BUSY not released after the refresh";
        // The controller hangs with its high voltages on, perhaps driving the panel. It takes no
        // command while BUSY is high, so one reset pulse has to end that: it puts every register
        // back to its start value. Nothing follows until the next start.
        bus_.reset();
    } else if (const char *problem = check_supply(off); problem != nullptr) {
        failed_step_ = problem;
        if (off) {
            (void)send(kDeepSleepMode, {0x01});
        } else {
            bus_.reset();  // the voltages may still be on, as above
        }
    } else if (!send(kDeepSleepMode, {0x01})) {
        failed_step_ = "sleep command not sent";
    } else if (!bus_.wait_busy(kAssertTimeoutMs)) {
        failed_step_ = "BUSY not high after the sleep command";
    } else {
        return {};
    }
    return std::unexpected(PanelError::PowerUnknown);
}

// Whether the controller's high voltages come up: nullptr, or what is wrong. `off`: they are switched
// off again. False if the controller hangs; no further command is sent then.
const char *Ssd1680::check_supply(bool &off)
{
    off = false;
    const auto sequence = [this](uint8_t steps) {
        return send(kDisplayUpdateControl2, {steps}) && send(kMasterActivation) && bus_.wait_idle(kSupplyTimeoutMs);
    };
    if (!sequence(kSequenceSupplyOn)) {
        return "supply check: analog supply not switched on";
    }
    // Good voltages end the detection at its first look, and BUSY is high for only 50 ms. Erasing
    // flash during an update can stop this task for longer than that: then look again.
    bool detected = false;
    for (int tries = 0; tries < 3 && !detected; ++tries) {
        if (!send(kSupplyDetection, {kDetectFiveTimes50Ms})) {
            break;
        }
        if (!bus_.wait_busy(kAssertTimeoutMs)) {
            continue;
        }
        if (!bus_.wait_idle(kSupplyTimeoutMs)) {
            return "supply check: detection not finished";
        }
        detected = true;
    }
    const char *problem = nullptr;
    if (!detected) {
        problem = "supply check: detection not run";
    } else if (const auto status = bus_.read(kReadStatus);
               !status || (*status & kStatusChipIdMask) != kStatusChipId) {
        problem = "supply check: status not readable";
    } else if ((*status & kStatusNotReady) != 0) {
        problem = "display supply not ready (fuse F1 tripped, or a fault behind it)";
    }
    off = sequence(kSequenceSupplyOff);
    if (!off && problem == nullptr) {
        problem = "supply check: analog supply not switched off";
    }
    return problem;
}

PanelResult Ssd1680::show_full(const Frame &picture)
{
    if (auto r = start(kBorderFull); !r) {
        return r;
    }
    if (auto r = write_ram(kWriteRamOld, picture); !r) {
        return r;
    }
    if (auto r = write_ram(kWriteRamNew, picture); !r) {
        return r;
    }
    return update(kSequenceFull, kFullTimeoutMs);
}

PanelResult Ssd1680::show_partial(const Frame &picture, const Frame &shown)
{
    if (auto r = start(kBorderPartial); !r) {
        return r;
    }
    if (auto r = write_ram(kWriteRamOld, shown); !r) {
        return r;
    }
    if (auto r = write_ram(kWriteRamNew, picture); !r) {
        return r;
    }
    return update(kSequencePartial, kPartialTimeoutMs);
}

}  // namespace display
