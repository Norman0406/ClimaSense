#include "ota/logic.h"

#include <algorithm>

namespace ota {

namespace {

std::optional<uint32_t> parse_number(std::string_view text)
{
    if (text.empty() || text.size() > 9) {
        return std::nullopt;
    }
    uint32_t value = 0;
    for (const char c : text) {
        if (c < '0' || c > '9') {
            return std::nullopt;
        }
        value = value * 10 + static_cast<uint32_t>(c - '0');
    }
    return value;
}

std::string escape(std::string_view text)
{
    std::string out;
    for (const char c : text) {
        if (c == '"' || c == '\\') {
            out.push_back('\\');
            out.push_back(c);
        } else if (static_cast<unsigned char>(c) >= 0x20) {
            out.push_back(c);
        }
    }
    return out;
}

uint32_t word_at(std::span<const uint8_t> data, std::size_t at)
{
    return static_cast<uint32_t>(data[at]) | (static_cast<uint32_t>(data[at + 1]) << 8) |
           (static_cast<uint32_t>(data[at + 2]) << 16) | (static_cast<uint32_t>(data[at + 3]) << 24);
}

// 0xE9: the ESP image header's magic byte. The second word opens the app description.
bool is_image(std::span<const uint8_t> head)
{
    return head.size() >= kImageHeadBytes && head[0] == 0xE9 && word_at(head, kImageVersionOffset - 16) == 0xABCD5432u;
}

// A text field of the app description: 32 bytes, ended by a NUL if shorter.
std::string_view text_at(std::span<const uint8_t> head, std::size_t at)
{
    const std::string_view field(reinterpret_cast<const char *>(head.data() + at), 32);
    return field.substr(0, field.find('\0'));
}

}  // namespace

std::optional<Version> parse_version(std::string_view text)
{
    if (!text.empty() && (text.front() == 'v' || text.front() == 'V')) {
        text.remove_prefix(1);
    }
    // Build metadata after '+' (the commit hash of a release, "0.2.0+1a2b3c4") does not count.
    if (const std::size_t plus = text.find('+'); plus != std::string_view::npos) {
        if (plus + 1 == text.size()) {
            return std::nullopt;  // "1.2.3+" with nothing after it
        }
        text = text.substr(0, plus);
    }
    const std::size_t a = text.find('.');
    if (a == std::string_view::npos) {
        return std::nullopt;
    }
    const std::size_t b = text.find('.', a + 1);
    if (b == std::string_view::npos) {
        return std::nullopt;
    }
    const auto major = parse_number(text.substr(0, a));
    const auto minor = parse_number(text.substr(a + 1, b - a - 1));
    const auto patch = parse_number(text.substr(b + 1));
    if (!major || !minor || !patch) {
        return std::nullopt;
    }
    return Version{*major, *minor, *patch};
}

VersionCheck check_version(std::string_view running, std::string_view candidate)
{
    const auto r = parse_version(running);
    const auto c = parse_version(candidate);
    if (!c) {
        return VersionCheck::Unknown;
    }
    if (!r) {
        return VersionCheck::Newer;  // the running one is not comparable: nothing to protect
    }
    if (*c > *r) return VersionCheck::Newer;
    if (*c == *r) return VersionCheck::Same;
    return VersionCheck::Older;
}

bool below_floor(std::string_view candidate, std::string_view floor)
{
    const auto f = parse_version(floor);
    const auto c = parse_version(candidate);
    return f && c && *c < *f;
}

std::string floor_reason(std::string_view candidate, std::string_view floor)
{
    return "version " + std::string(candidate) + " does not know this board (the oldest it can run is " +
           std::string(floor) + "); not installed, not even when forced";
}

std::optional<UpdateCommand> parse_update_command(std::string_view payload, bool retained)
{
    while (!payload.empty() && (payload.back() == ' ' || payload.back() == '\n' || payload.back() == '\r')) {
        payload.remove_suffix(1);
    }
    while (!payload.empty() && payload.front() == ' ') {
        payload.remove_prefix(1);
    }
    UpdateCommand command;
    const std::size_t space = payload.find(' ');
    std::string_view url = payload.substr(0, space);
    if (space != std::string_view::npos) {
        std::string_view rest = payload.substr(space + 1);
        while (!rest.empty() && rest.front() == ' ') {
            rest.remove_prefix(1);
        }
        if (rest != "force") {
            return std::nullopt;
        }
        command.force = !retained;
        command.force_ignored = retained;
    }
    const bool http = url.starts_with("http://") && url.size() > 7;
    const bool https = url.starts_with("https://") && url.size() > 8;
    if (!http && !https) {
        return std::nullopt;
    }
    if (std::any_of(url.begin(), url.end(), [](char c) { return static_cast<unsigned char>(c) <= 0x20; })) {
        return std::nullopt;
    }
    command.url = std::string(url);
    return command;
}

Decision decide(std::string_view running, std::string_view candidate, bool force, std::string_view floor,
                std::string_view failed)
{
    // A force request cannot establish compatibility for an unversioned image.
    if (!floor.empty() && !parse_version(candidate)) {
        return Decision::NotComparable;
    }
    if (below_floor(candidate, floor)) {
        return Decision::BelowFloor;
    }
    if (force) {
        return Decision::Install;
    }
    const VersionCheck check = check_version(running, candidate);
    // The same release (its commit hash does not count), or exactly the same development build.
    if (check == VersionCheck::Same || candidate == running) {
        return Decision::Current;
    }
    if (!failed.empty() && candidate == failed) {
        return Decision::FailedBefore;
    }
    switch (check) {
    case VersionCheck::Newer:
        return Decision::Install;
    case VersionCheck::Older:
        return Decision::Older;
    case VersionCheck::Same:
    case VersionCheck::Unknown:
        break;
    }
    return Decision::NotComparable;
}

std::string decision_detail(Decision decision, std::string_view running, std::string_view candidate,
                            std::string_view floor, std::string_view force_hint)
{
    std::string why;
    switch (decision) {
    case Decision::Install:
        return {};
    case Decision::Current:
        return std::string(candidate);
    case Decision::BelowFloor:
        return floor_reason(candidate, floor);  // forcing does not help
    case Decision::FailedBefore:
        why = std::string(candidate) + " failed its trial before";
        break;
    case Decision::Older:
        why = "version " + std::string(candidate) + " is older than " + std::string(running);
        break;
    case Decision::NotComparable:
        if (!floor.empty() && !parse_version(candidate)) {
            return "this board requires a numbered release at or above " + std::string(floor);
        }
        why = "version " + std::string(candidate) + " is not comparable with " + std::string(running);
        break;
    }
    if (!force_hint.empty()) {
        why += "; " + std::string(force_hint);
    }
    return why;
}

std::string failed_at_start(std::string_view remembered, std::string_view returned_from, std::string_view running,
                            bool on_trial)
{
    if (!returned_from.empty()) {
        return std::string(returned_from);
    }
    if (!on_trial && remembered == running) {
        return {};
    }
    return std::string(remembered);
}

std::string failed_after_install(std::string_view remembered, std::string_view installed)
{
    return remembered == installed ? std::string() : std::string(remembered);
}

std::optional<std::string> image_version(std::span<const uint8_t> head)
{
    if (!is_image(head)) {
        return std::nullopt;
    }
    return std::string(text_at(head, kImageVersionOffset));
}

std::optional<Fit> image_fit(std::span<const uint8_t> head, std::string_view project, uint32_t board)
{
    if (!is_image(head)) {
        return std::nullopt;
    }
    if (text_at(head, kImageProjectOffset) != project) {
        return Fit::OtherProject;
    }
    const auto marker = head.subspan(kImageMarkerOffset);
    const bool marked = std::equal(kMarkerMagic.begin(), kMarkerMagic.end(), marker.begin(),
                                   [](char a, uint8_t b) { return static_cast<uint8_t>(a) == b; });
    if (!marked || board == 0) {
        return Fit::Fits;
    }
    const uint32_t boards = word_at(marker, 8);
    const bool intact = word_at(marker, 12) == ~boards;
    return intact && (boards & board) != 0 ? Fit::Fits : Fit::OtherBoard;
}

std::string_view fit_reason(Fit fit)
{
    switch (fit) {
    case Fit::Fits:
        break;
    case Fit::OtherProject:
        return "this is another project's firmware; not installed, not even when forced";
    case Fit::OtherBoard:
        return "this firmware is not built for this board revision; not installed, not even when forced";
    }
    return {};
}

std::string status_json(std::string_view state, std::optional<int> progress, std::string_view detail)
{
    std::string out = "{\"state\":\"" + escape(state) + "\"";
    if (progress) {
        out += ",\"progress\":" + std::to_string(*progress);
    }
    if (!detail.empty()) {
        out += ",\"detail\":\"" + escape(detail) + "\"";
    }
    out += '}';
    return out;
}

}  // namespace ota
