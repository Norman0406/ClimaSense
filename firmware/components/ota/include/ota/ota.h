// Updates over the air (docs/decisions.md, "Updates"): from a URL named in an MQTT command, or
// uploaded in the setup portal. Only images signed with our key are installed (checked by
// ESP-IDF when the image is finished), and unless forced only a newer version, not the running
// one and not one that failed its trial on this board before (ota/logic.h, decide()), so a
// retained command can name the version a board should run. A new firmware then runs on trial
// (ota/logic.h, TrialGuard) under a supervisor independent of normal startup.
#pragma once

#include <array>
#include <cstdint>
#include <span>
#include <string>
#include <string_view>

#include "esp_err.h"

#include "ota/logic.h"

namespace ota {

// Where status messages go ({"state":...}, ota/logic.h status_json); may be nullptr.
using StatusFn = bool (*)(const std::string &json);

// The oldest release this board takes (ota/logic.h, below_floor), from board::min_firmware().
// Call once at start, before an update can begin; empty (the default) holds nothing back.
void set_version_floor(std::string_view floor);

// This board's bit (board::revision_bit; 0: not known) and the running image's own marker, for the
// check that an update is built for this board (ota/logic.h, image_fit). Call once at start, before
// an update can begin. Logs an error if the marker is not where the next update looks for it.
void set_board(uint32_t board, const BoardMarker &marker);

// Call once at start, after NVS is initialised and before an update can begin: finds out whether
// the running firmware is signed (unsigned_build), reads the version that failed its trial on this
// board from NVS, and remembers the one the board has just returned from, if it has
// (ota/logic.h, failed_at_start).
void init();

// True if the running firmware carries no signature (a local or CI build): it has no key to check
// an image against, so every update is refused at once, even a forced one, instead of failing
// after the whole download. Such a board is updated over USB.
bool unsigned_build();

// Downloads and installs in a task of its own, reporting progress, then restarts. Refused while
// another update runs or the running firmware is still on trial.
esp_err_t start_from_url(const UpdateCommand &command, StatusFn status);

bool busy();

// --- Upload in the setup portal --------------------------------------------------------------

class Upload {
public:
    // Starts writing to the free update slot.
    esp_err_t begin(bool force);
    // The image in pieces, in order. The version is checked once its start has arrived.
    esp_err_t write(std::span<const uint8_t> data);
    // Checks the whole image (including its signature) and makes it the one to boot next.
    esp_err_t finish();
    void abort();

    const std::string &error() const { return error_; }  // why the last call failed, for the page
    const std::string &version() const { return version_; }

private:
    esp_err_t fail(esp_err_t err, std::string why);

    uint32_t handle_ = 0;
    const void *partition_ = nullptr;
    bool open_ = false;
    bool force_ = false;
    bool version_checked_ = false;
    std::array<uint8_t, kImageHeadBytes> head_{};
    std::size_t head_length_ = 0;
    std::string error_;
    std::string version_;
};

// --- The trial after an update -----------------------------------------------------------------

// True while the running firmware is a new one not yet confirmed (rollback pending).
bool on_trial();
// Call once before startup can enter a restricted mode or stall waiting for hardware.
esp_err_t supervise_trial();
// Only the normal application loop can report health. Returns true only after
// ESP-IDF has successfully confirmed this boot.
bool report_trial_health(bool healthy);

}  // namespace ota
