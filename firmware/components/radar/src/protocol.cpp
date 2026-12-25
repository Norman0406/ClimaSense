#include "radar/protocol.h"

#include <algorithm>

namespace radar {

namespace {

constexpr std::array<uint8_t, 4> kReportHead{0xF4, 0xF3, 0xF2, 0xF1};
constexpr std::array<uint8_t, 4> kReportTail{0xF8, 0xF7, 0xF6, 0xF5};
constexpr std::array<uint8_t, 4> kCommandHead{0xFD, 0xFC, 0xFB, 0xFA};
constexpr std::array<uint8_t, 4> kCommandTail{0x04, 0x03, 0x02, 0x01};
constexpr uint8_t kShortHead = 0x6E;
constexpr uint8_t kShortTail = 0x62;
constexpr std::size_t kShortSize = 5;
constexpr std::size_t kHeadAndLength = 6;
constexpr std::size_t kTailSize = 4;
// The longest frame of either module has 70 bytes of data. A length beyond the limit is noise.
constexpr std::size_t kMaxData = 110;
// The LD2410S can be set to 11.2 m. The short report has no more to tell it from noise.
constexpr uint16_t kMaxDistanceCm = 1200;

uint16_t le16(std::span<const uint8_t> d, std::size_t at)
{
    return static_cast<uint16_t>(d[at] | (d[at + 1] << 8));
}

std::optional<uint16_t> distance(uint16_t cm) { return cm > 0 ? std::optional<uint16_t>(cm) : std::nullopt; }

std::optional<Report> ld2412_report(std::span<const uint8_t> d)
{
    // 01/02 AA state distance(2) energy distance(2) energy ... 55 00
    if (d.size() < 11 || (d[0] != 0x01 && d[0] != 0x02) || d[1] != 0xAA || d[2] > 6 || d[d.size() - 2] != 0x55 ||
        d[d.size() - 1] != 0x00) {
        return std::nullopt;
    }
    Report r;
    r.module = Module::Ld2412;
    const uint8_t state = d[2];  // 0 nobody, 1 moving, 2 still, 3 both, 4 to 6 measuring the background
    if (state > 3) {
        return r;
    }
    r.presence = state != 0;
    r.moving = (state & 1) != 0;
    r.still = (state & 2) != 0;
    r.moving_energy = d[5];
    r.still_energy = d[8];
    if (state != 0) {
        const uint16_t moving_cm = le16(d, 3);
        const uint16_t still_cm = le16(d, 6);
        // Hi-Link's own example gives a still target its distance in the moving field.
        const uint16_t first = state == 2 ? still_cm : moving_cm;
        const uint16_t second = state == 2 ? moving_cm : still_cm;
        r.distance_cm = distance(first > 0 ? first : second);
    }
    return r;
}

Report ld2410s_report(uint8_t state, uint16_t cm)
{
    Report r;
    r.module = Module::Ld2410s;
    r.presence = state >= 2;  // 0 and 1: nobody
    if (*r.presence) {
        r.distance_cm = distance(cm);
    }
    return r;
}

Frame report_frame(std::span<const uint8_t> d)
{
    Frame frame;
    if (const auto r = ld2412_report(d)) {
        frame.report = r;
    } else if (d.size() == 70 && d[0] == 0x01 && d[1] <= 3) {
        frame.report = ld2410s_report(d[1], le16(d, 2));
    } else if (d.size() == 37 && d[0] <= 3) {
        frame.report = ld2410s_report(d[0], le16(d, 1));
    }
    return frame;
}

Frame ack_frame(std::span<const uint8_t> d)
{
    Frame frame;
    if (d.size() >= 4 && (le16(d, 0) & 0x0100) != 0) {
        frame.ack = Ack{static_cast<uint16_t>(le16(d, 0) & ~0x0100), le16(d, 2)};
    }
    return frame;
}

// Whether the bytes so far agree with `pattern`.
bool matches(std::span<const uint8_t> bytes, const std::array<uint8_t, 4> &pattern)
{
    const std::size_t n = std::min(bytes.size(), pattern.size());
    return std::equal(bytes.begin(), bytes.begin() + static_cast<std::ptrdiff_t>(n), pattern.begin());
}

struct Match {
    enum class Kind : uint8_t { Invalid, Incomplete, Complete } kind = Kind::Invalid;
    std::size_t size = 0;
    Frame frame{};
};

// What the bytes at the front of `b` (at least one) are.
Match match(std::span<const uint8_t> b)
{
    using enum Match::Kind;
    if (b[0] == kShortHead) {
        if (b.size() > 1 && b[1] > 3) {
            return {};
        }
        if (b.size() < kShortSize) {
            return {Incomplete};
        }
        const uint16_t cm = le16(b, 2);
        if (b[4] != kShortTail || cm > kMaxDistanceCm) {
            return {};
        }
        return {Complete, kShortSize, Frame{ld2410s_report(b[1], cm), std::nullopt}};
    }
    const bool report = matches(b, kReportHead);
    if (!report && !matches(b, kCommandHead)) {
        return {};
    }
    if (b.size() < kHeadAndLength) {
        return {Incomplete};
    }
    const std::size_t length = le16(b, 4);
    if (length == 0 || length > kMaxData) {
        return {};
    }
    const std::size_t total = kHeadAndLength + length + kTailSize;
    if (b.size() < total) {
        return {Incomplete};
    }
    if (!matches(b.subspan(kHeadAndLength + length, kTailSize), report ? kReportTail : kCommandTail)) {
        return {};
    }
    const auto data = b.subspan(kHeadAndLength, length);
    return {Complete, total, report ? report_frame(data) : ack_frame(data)};
}

}  // namespace

const char *to_string(Module module)
{
    switch (module) {
    case Module::Ld2410s: return "ld2410s";
    case Module::Ld2412:  return "ld2412";
    case Module::None:    break;
    }
    return "none";
}

std::optional<Frame> Parser::feed(uint8_t byte)
{
    static_assert(kHeadAndLength + kMaxData + kTailSize <= std::tuple_size_v<decltype(buffer_)>);
    const auto drop = [this](std::size_t n) {
        std::copy(buffer_.begin() + static_cast<std::ptrdiff_t>(n), buffer_.begin() + static_cast<std::ptrdiff_t>(size_),
                  buffer_.begin());
        size_ -= n;
    };
    buffer_[size_++] = byte;  // never full: the longest incomplete frame is shorter than the buffer
    while (size_ > 0) {
        const Match m = match({buffer_.data(), size_});
        if (m.kind == Match::Kind::Incomplete) {
            break;
        }
        if (m.kind == Match::Kind::Complete) {
            drop(m.size);
            return m.frame;
        }
        drop(1);
    }
    return std::nullopt;
}

CommandFrame command_frame(uint16_t word, std::optional<uint16_t> value)
{
    CommandFrame frame;
    const auto add = [&frame](uint8_t byte) { frame.bytes[frame.size++] = byte; };
    const auto add16 = [&add](uint16_t v) {
        add(static_cast<uint8_t>(v & 0xFF));
        add(static_cast<uint8_t>(v >> 8));
    };
    std::ranges::for_each(kCommandHead, add);
    add16(value ? 4 : 2);
    add16(word);
    if (value) {
        add16(*value);
    }
    std::ranges::for_each(kCommandTail, add);
    return frame;
}

}  // namespace radar
