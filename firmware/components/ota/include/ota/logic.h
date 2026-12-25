// The decisions around updates: versions, the MQTT command, the image's version, and the trial
// after an update. Pure, tested on the PC.
#pragma once

#include <array>
#include <cstdint>
#include <optional>
#include <span>
#include <string>
#include <string_view>

namespace ota {

// --- Versions --------------------------------------------------------------------------------

struct Version {
    uint32_t major = 0;
    uint32_t minor = 0;
    uint32_t patch = 0;
    auto operator<=>(const Version &) const = default;
};

// "1.2.3" (exactly three numbers; a leading "v" is allowed), optionally followed by build metadata
// after '+', which is ignored: a release's version is "1.2.3+<commit hash>" (cmake/version.cmake).
// Nothing for anything else, such as a development build's "main-1a2b3c4".
std::optional<Version> parse_version(std::string_view text);

enum class VersionCheck : uint8_t {
    Newer,       // install
    Same,        // already running: not again unless forced (a development rebuild of the same
                 // version). A retained command names the version a board should run and arrives
                 // again at every reconnect, so installing it again would loop.
    Older,       // refuse, unless forced
    Unknown,     // a version that is not x.y.z: refuse, unless forced
};

VersionCheck check_version(std::string_view running, std::string_view candidate);

// True if an image with this check may be installed: a newer version; the same, an older or an
// unknown one only when forced. decide() adds the board's floor and a version that failed its
// trial before.
constexpr bool allowed(VersionCheck check, bool force)
{
    return force || check == VersionCheck::Newer;
}

// The oldest release a board takes at all, even when forced (board::min_firmware): an older one
// does not know the board and would drive its pins as another revision's. True if the candidate
// is a release older than the floor. An empty floor holds nothing back; neither does a candidate
// that is not x.y.z (a development build), which decide() refuses on boards with a floor.
bool below_floor(std::string_view candidate, std::string_view floor);

// Why a candidate below the floor is refused, for the status message and the portal.
std::string floor_reason(std::string_view candidate, std::string_view floor);

// --- The MQTT command ------------------------------------------------------------------------

struct UpdateCommand {
    std::string url;
    bool force = false;          // install even an older version, the same one, or one that failed before
    bool force_ignored = false;  // "force" in a retained command: not followed (parse_update_command)
};

// "<url>" or "<url> force", the URL starting with http:// or https://. Nothing otherwise.
// `retained`: the broker delivered a command it keeps, as it does at every (re)connect. Its "force"
// is ignored, or the board would install the same version again after every reconnect: "force"
// counts only in a command that arrives live (one not retained, or a retained one published while
// the board is connected, which the broker passes on as a live message).
std::optional<UpdateCommand> parse_update_command(std::string_view payload, bool retained = false);

// --- The decision on an image --------------------------------------------------------------------

enum class Decision : uint8_t {
    Install,
    Current,        // the running version: nothing to do (status "current"), unless forced
    FailedBefore,   // failed its trial on this board before: refused, unless forced
    Older,          // refused, unless forced
    NotComparable,  // not x.y.z: refused, unless forced
    BelowFloor,     // older than the board's floor (below_floor): refused, even when forced
};

// What to do with an image of version `candidate`, read from its header before anything is
// written. `failed`: the version that failed its trial on this board, empty if none.
Decision decide(std::string_view running, std::string_view candidate, bool force, std::string_view floor,
                std::string_view failed);

// The status detail for a decision other than Install: the version for Current, else why it is
// refused, followed by "; <force_hint>" where forcing would install it.
std::string decision_detail(Decision decision, std::string_view running, std::string_view candidate,
                            std::string_view floor, std::string_view force_hint);

// --- A version that failed its trial ---------------------------------------------------------------

// The version a board returned from (no healthy connection within the trial, a crash on trial, or a
// rollback by the bootloader) is remembered in NVS (ota.cpp), so that a retained command for it is
// not tried again at every reconnect. Each function returns what to remember from then on; empty
// means nothing.

// At start. `returned_from`: the version in the slot the board last returned from
// (esp_ota_get_last_invalid_partition), empty if none; the slot keeps it until the next update
// writes over it. A remembered version that runs here and is not on trial (flashed over USB) is
// forgotten.
std::string failed_at_start(std::string_view remembered, std::string_view returned_from, std::string_view running,
                            bool on_trial);

// Once an image has been written and checked, before the restart into it. Installing the
// remembered version (which takes "force") forgets it; should it fail again, the next start
// remembers it again.
std::string failed_after_install(std::string_view remembered, std::string_view installed);

// Once the running firmware has been confirmed after its trial, a version that works has been
// installed: nothing is remembered any more.
inline std::string failed_after_confirm() { return {}; }

// --- The image ---------------------------------------------------------------------------------

// The start of an image holds its version (after the 24-byte image header and the first 8-byte
// segment header comes the app description: magic word 0xABCD5432, then at offset 16 the version).
// At offset 48 follows the project's name. Right behind the 256-byte description comes the board
// marker (BoardMarker), which the linker script of ESP-IDF places there (.rodata_custom_desc).
inline constexpr std::size_t kImageVersionOffset = 24 + 8 + 16;
inline constexpr std::size_t kImageProjectOffset = kImageVersionOffset + 32;
inline constexpr std::size_t kImageMarkerOffset = 24 + 8 + 256;
inline constexpr std::size_t kImageHeadBytes = kImageMarkerOffset + 16;

// The version from the first kImageHeadBytes of an image, or nothing if it is not an ESP image.
std::optional<std::string> image_version(std::span<const uint8_t> head);

// Which board revisions an image supports: one bit per revision (board::revision_bit). Every image
// carries it since this check exists; older ones have other data in its place.
struct BoardMarker {
    std::array<char, 8> magic{};
    uint32_t boards = 0;
    uint32_t inverse = 0;  // ~boards
};
static_assert(sizeof(BoardMarker) == 16);

inline constexpr std::array<char, 8> kMarkerMagic{'C', 'S', '-', 'B', 'O', 'A', 'R', 'D'};

constexpr BoardMarker board_marker(uint32_t boards) { return {kMarkerMagic, boards, ~boards}; }

enum class Fit : uint8_t {
    Fits,          // or not known: an image without a marker follows the version rules alone
    OtherProject,  // another project's firmware: its name is not the running one's
    OtherBoard,    // the marker does not name this board, or is damaged
};

// Whether an image is for this board, from its first kImageHeadBytes. `project`: the running
// firmware's project name. `board`: this board's bit, 0 if the board is not known (then the marker
// is not judged). Nothing if it is not an ESP image. A refusal holds even when forced.
std::optional<Fit> image_fit(std::span<const uint8_t> head, std::string_view project, uint32_t board);

// Why an image that does not fit is refused, for the status message and the portal.
std::string_view fit_reason(Fit fit);

// --- The trial after an update -----------------------------------------------------------------

// A new firmware runs on trial: it is accepted once it has been healthy (connected to what it is
// configured to connect to) after at least kMinTrialS, and rejected (back to the old firmware) if
// that has not happened within kMaxTrialS. Called once a second.
class TrialGuard {
public:
    static constexpr uint32_t kMinTrialS = 3 * 60;
    static constexpr uint32_t kMaxTrialS = 10 * 60;

    enum class Verdict : uint8_t { Wait, Accept, Reject };

    Verdict check(uint32_t uptime_s, bool healthy) const
    {
        if (uptime_s >= kMaxTrialS) {
            return Verdict::Reject;
        }
        return healthy && uptime_s >= kMinTrialS ? Verdict::Accept : Verdict::Wait;
    }
};

// What "healthy" means for a firmware on trial, from what is configured: the MQTT connection if a
// broker is set, else the Wi-Fi connection if a network is set, else nothing to check.
constexpr bool trial_healthy(bool mqtt_configured, bool mqtt_connected, bool wifi_configured, bool wifi_connected)
{
    if (mqtt_configured) {
        return mqtt_connected;
    }
    if (wifi_configured) {
        return wifi_connected;
    }
    return true;
}

// --- Status messages -------------------------------------------------------------------------------

// {"state":"downloading","progress":40} and the like, for <base>/<id>/ota.
std::string status_json(std::string_view state, std::optional<int> progress = std::nullopt,
                        std::string_view detail = {});

}  // namespace ota
