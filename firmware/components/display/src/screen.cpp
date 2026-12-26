#include "display/screen.h"

#include <algorithm>
#include <charconv>

namespace display {

namespace {

// Layout of the values screen, in pixels: three large values with their labels above, a line of
// three smaller ones, the status line. In both rows the first item starts at the left margin, the
// last ends at the right one and the middle one stands halfway between them, so that wide values
// (100 % next to 1000 ppm and more) keep as much room as there is.
constexpr int kMargin = 4;
constexpr int kRight = kWidth - kMargin;
constexpr int kLabelBaseline = 15;
constexpr int kLargeBaseline = 58;
constexpr int kUpperRule = 68;
constexpr int kLowerBaseline = 89;
constexpr int kLowerRule = 97;
constexpr int kStatusBaseline = 116;
constexpr int kGap = 5;  // between a label and its value, a value and its unit

// A whole number as text, or "--" for none. `tenths`: the last digit after a decimal point.
struct Number {
    char text[16]{};
    std::size_t length = 0;
    std::string_view view() const { return {text, length}; }
};

Number number(std::optional<int32_t> value, bool tenths = false)
{
    Number n;
    if (!value) {
        n.text[0] = n.text[1] = '-';
        n.length = 2;
        return n;
    }
    char *p = n.text;
    char *const end = n.text + sizeof(n.text);
    int32_t v = *value;
    if (v < 0) {
        *p++ = '-';
        v = -v;
    }
    p = std::to_chars(p, end, tenths ? v / 10 : v).ptr;
    if (tenths) {
        *p++ = '.';
        *p++ = static_cast<char>('0' + v % 10);
    }
    n.length = static_cast<std::size_t>(p - n.text);
    return n;
}

void rule(Canvas &canvas, int y) { canvas.fill_rect(kMargin, y, kWidth - 2 * kMargin, 1); }

void centred(Canvas &canvas, int baseline, const Font &font, std::string_view text)
{
    text = fit_text(font, text, kWidth - 2 * kMargin);
    canvas.draw_text((kWidth - text_width(font, text)) / 2, baseline, font, text);
}

const char *to_text(Notice notice)
{
    switch (notice) {
    case Notice::None:        return "";
    case Notice::NoCutOff:    return "Safety cut-off faulty";
    case Notice::WeakCharger: return "Weak charger";
    case Notice::SensorFault: return "Sensor fault";
    case Notice::NoBroker:    return "No broker";
    case Notice::NoWifi:      return "No Wi-Fi";
    }
    return "";
}

// Where an item `width` wide starts that stands halfway between the end of its left neighbour and
// the start of its right one; never over the left neighbour.
int between(int left_end, int right_start, int width)
{
    return std::max(left_end + kGap, (left_end + right_start - width) / 2);
}

void render_values(const Screen &screen, Canvas &canvas)
{
    const Values &v = screen.values;
    const Font &small = font::kSmall;
    const Font &large = font::kLarge;

    // The large values, each under its label. Humidity stands between what temperature and CO2
    // take, label or value, whichever is wider.
    const Number temperature = number(v.temperature_dc, true);
    const Number humidity = number(v.humidity_pct);
    const Number co2 = number(v.co2_ppm);
    const int temperature_end = std::max(canvas.draw_text(kMargin, kLabelBaseline, small, "Temp. °C"),
                                         canvas.draw_text(kMargin, kLargeBaseline, large, temperature.view()));
    const int co2_start = std::min(canvas.draw_text_right(kRight, kLabelBaseline, small, "CO2 ppm"),
                                   canvas.draw_text_right(kRight, kLargeBaseline, large, co2.view()));
    const int humidity_width = std::max(text_width(small, "Hum. %"), text_width(large, humidity.view()));
    const int humidity_x = between(temperature_end, co2_start, humidity_width);
    canvas.draw_text(humidity_x, kLabelBaseline, small, "Hum. %");
    canvas.draw_text(humidity_x, kLargeBaseline, large, humidity.view());
    rule(canvas, kUpperRule);

    // "VOC 104", "NOx 1", "968 hPa".
    const Number voc = number(v.voc_index);
    const Number nox = number(v.nox_index);
    const Number pressure = number(v.pressure_hpa);
    int x = canvas.draw_text(kMargin, kLowerBaseline, small, "VOC");
    const int voc_end = canvas.draw_text(x + kGap, kLowerBaseline, small, voc.view());
    x = canvas.draw_text_right(kRight, kLowerBaseline, small, "hPa");
    const int pressure_start = canvas.draw_text_right(x - kGap, kLowerBaseline, small, pressure.view());
    const int nox_width = text_width(small, "NOx") + kGap + text_width(small, nox.view());
    x = canvas.draw_text(between(voc_end, pressure_start, nox_width), kLowerBaseline, small, "NOx");
    canvas.draw_text(x + kGap, kLowerBaseline, small, nox.view());
    rule(canvas, kLowerRule);

    // The notice on the right; the name gets what is left of the line.
    const std::string_view notice = screen.detail.view().empty() ? std::string_view(to_text(screen.notice))
                                                                 : fit_text(small, screen.detail.view(), kRight - kMargin);
    const int notice_x = canvas.draw_text_right(kRight, kStatusBaseline, small, notice);
    const int name_room = (notice.empty() ? kRight : notice_x - 2 * kGap) - kMargin;
    if (name_room > 0) {
        canvas.draw_text(kMargin, kStatusBaseline, small, fit_text(small, screen.name.view(), name_room));
    }
}

void render_start(const Screen &screen, Canvas &canvas)
{
    centred(canvas, 44, font::kMedium, "ClimaSense");
    centred(canvas, 72, font::kSmall, screen.name.view());
    centred(canvas, 92, font::kSmall, screen.detail.view());
}

void render_setup(const Screen &screen, Canvas &canvas)
{
    centred(canvas, 28, font::kMedium, "Setup");
    centred(canvas, 54, font::kSmall, "Join the Wi-Fi network");
    centred(canvas, 80, font::kMedium, screen.detail.view());
    centred(canvas, 104, font::kSmall, "The setup page opens by itself.");
}

void render_update(Canvas &canvas)
{
    centred(canvas, 52, font::kMedium, "Updating firmware");
    centred(canvas, 80, font::kSmall, "Do not unplug.");
}

}  // namespace

int32_t round_steady(int32_t value, int32_t step, std::optional<int32_t> shown)
{
    if (shown) {
        const int64_t distance = static_cast<int64_t>(value) - static_cast<int64_t>(*shown) * step;
        if (4 * (distance < 0 ? -distance : distance) < 3 * static_cast<int64_t>(step)) {
            return *shown;
        }
    }
    const int32_t half = step / 2;
    return value >= 0 ? (value + half) / step : -((-value + half) / step);
}

Values to_values(const sensors::SensorSnapshot &snapshot, const Values &shown)
{
    Values v;
    if (snapshot.temperature_mc) {
        v.temperature_dc = round_steady(*snapshot.temperature_mc, 100, shown.temperature_dc);
    }
    if (snapshot.humidity_mpercent) {
        v.humidity_pct = round_steady(*snapshot.humidity_mpercent, 1000, shown.humidity_pct);
    }
    if (snapshot.pressure_milli_pa) {
        v.pressure_hpa = round_steady(*snapshot.pressure_milli_pa, 100'000, shown.pressure_hpa);
    }
    if (snapshot.co2_ppm) {
        v.co2_ppm = std::min<int32_t>(*snapshot.co2_ppm, 9999);
    }
    v.voc_index = snapshot.voc_index;
    v.nox_index = snapshot.nox_index;
    return v;
}

Screen start_screen(std::string_view name, std::string_view firmware_version)
{
    Screen s;
    s.kind = ScreenKind::Start;
    s.name.set(name);
    s.detail.set(firmware_version);
    return s;
}

Screen values_screen(std::string_view name, const Values &values, Notice notice, std::string_view detail)
{
    Screen s;
    s.kind = ScreenKind::Values;
    s.name.set(name);
    s.values = values;
    s.notice = notice;
    s.detail.set(detail);
    return s;
}

Screen setup_screen(std::string_view network_name)
{
    Screen s;
    s.kind = ScreenKind::Setup;
    s.detail.set(network_name);
    return s;
}

Screen update_screen()
{
    Screen s;
    s.kind = ScreenKind::Update;
    return s;
}

void render(const Screen &screen, Canvas &canvas)
{
    canvas.clear();
    switch (screen.kind) {
    case ScreenKind::Start:
        render_start(screen, canvas);
        break;
    case ScreenKind::Values:
        render_values(screen, canvas);
        break;
    case ScreenKind::Setup:
        render_setup(screen, canvas);
        break;
    case ScreenKind::Update:
        render_update(canvas);
        break;
    }
}

}  // namespace display
