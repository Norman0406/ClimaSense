// The e-paper display's hardware-independent parts: the picture and its place in the panel's RAM,
// fonts and text, the screens, the refresh rules and the SSD1680 command sequences.
#include <algorithm>
#include <cstdint>
#include <optional>
#include <span>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

#include <gtest/gtest.h>

#include "display/canvas.h"
#include "display/font.h"
#include "display/panel_bus.h"
#include "display/recovery.h"
#include "display/refresh_policy.h"
#include "display/screen.h"
#include "display/ssd1680.h"

using namespace display;

namespace {

int black_pixels(const Canvas &canvas, int x0 = 0, int y0 = 0, int x1 = kWidth, int y1 = kHeight)
{
    int count = 0;
    for (int y = y0; y < y1; ++y) {
        for (int x = x0; x < x1; ++x) {
            count += canvas.black(x, y) ? 1 : 0;
        }
    }
    return count;
}

// --- The picture in the panel's RAM ---

TEST(DisplayCanvas, PictureCornersInThePanelsRam)
{
    // Tail on the right: the picture's x runs along the gate lines, its y against the source lines.
    EXPECT_EQ(to_panel(0, 0, Orientation::TailRight).source, 121);
    EXPECT_EQ(to_panel(0, 0, Orientation::TailRight).gate, 0);
    EXPECT_EQ(to_panel(249, 121, Orientation::TailRight).source, 0);
    EXPECT_EQ(to_panel(249, 121, Orientation::TailRight).gate, 249);
    // Turned by 180 degrees: every pixel lands on the opposite one.
    for (const auto &[x, y] : {std::pair{0, 0}, std::pair{249, 0}, std::pair{17, 100}}) {
        const PanelPixel a = to_panel(x, y, Orientation::TailRight);
        const PanelPixel b = to_panel(kWidth - 1 - x, kHeight - 1 - y, Orientation::TailLeft);
        EXPECT_EQ(a.source, b.source);
        EXPECT_EQ(a.gate, b.gate);
    }
}

TEST(DisplayCanvas, StartsWhiteAndKeepsWhatIsSet)
{
    Canvas canvas;
    EXPECT_TRUE(std::ranges::all_of(canvas.frame(), [](uint8_t byte) { return byte == 0xFF; }));
    canvas.set(3, 5);
    EXPECT_TRUE(canvas.black(3, 5));
    EXPECT_EQ(black_pixels(canvas), 1);
    canvas.set(3, 5, false);
    EXPECT_EQ(black_pixels(canvas), 0);
}

TEST(DisplayCanvas, OneRowOfSixteenBytesPerGateLineFirstSourceInBitSeven)
{
    Canvas canvas;
    const PanelPixel p = to_panel(10, 20);
    canvas.set(10, 20);
    const std::size_t index = static_cast<std::size_t>(p.gate) * 16 + static_cast<std::size_t>(p.source) / 8;
    for (std::size_t i = 0; i < kFrameBytes; ++i) {
        const uint8_t expected = i == index ? static_cast<uint8_t>(~(0x80 >> (p.source % 8))) : 0xFF;
        ASSERT_EQ(canvas.frame()[i], expected) << "byte " << i;
    }
}

TEST(DisplayCanvas, IgnoresPixelsOutsideThePicture)
{
    Canvas canvas;
    canvas.set(-1, 0);
    canvas.set(0, -1);
    canvas.set(kWidth, 0);
    canvas.set(0, kHeight);
    canvas.fill_rect(-10, -10, 12, 12);  // only its 2 x 2 corner is in the picture
    EXPECT_EQ(black_pixels(canvas), 4);
    EXPECT_FALSE(canvas.black(-1, 0));
    EXPECT_FALSE(canvas.black(kWidth, 0));
}

TEST(DisplayCanvas, FillsARectangle)
{
    Canvas canvas;
    canvas.fill_rect(10, 20, 30, 4);
    EXPECT_EQ(black_pixels(canvas), 120);
    EXPECT_EQ(black_pixels(canvas, 10, 20, 40, 24), 120);
    canvas.fill_rect(10, 20, 30, 4, false);
    EXPECT_EQ(black_pixels(canvas), 0);
}

// --- Fonts and text ---

TEST(DisplayFont, DecodesUtf8)
{
    std::string_view text = "a\xC3\xBC\xE2\x82\xAC\xF0\x9F\x98\x80z";  // a, u umlaut, euro sign, an emoji, z
    EXPECT_EQ(next_codepoint(text), U'a');
    EXPECT_EQ(next_codepoint(text), char32_t{0xFC});
    EXPECT_EQ(next_codepoint(text), char32_t{0x20AC});
    EXPECT_EQ(next_codepoint(text), char32_t{0x1F600});
    EXPECT_EQ(next_codepoint(text), U'z');
    EXPECT_TRUE(text.empty());
}

TEST(DisplayFont, MalformedBytesGiveOneReplacementEach)
{
    constexpr char32_t kReplacement = 0xFFFD;
    std::string_view text = "\xFC" "a\xC3";  // a Latin-1 byte, 'a', a sequence cut short
    EXPECT_EQ(next_codepoint(text), kReplacement);
    EXPECT_EQ(next_codepoint(text), U'a');
    EXPECT_EQ(next_codepoint(text), kReplacement);
    EXPECT_TRUE(text.empty());

    std::string_view overlong = "\xC0\xAF";  // '/' in two bytes: not allowed
    EXPECT_EQ(next_codepoint(overlong), kReplacement);
    EXPECT_EQ(next_codepoint(overlong), kReplacement);
    EXPECT_TRUE(overlong.empty());
}

TEST(DisplayFont, FontsHaveWhatTheScreensNeed)
{
    for (const char c : std::string_view("0123456789.-")) {
        EXPECT_NE(find_glyph(font::kLarge, static_cast<char32_t>(c)), nullptr) << c;
    }
    for (char32_t c = 0x20; c < 0x7F; ++c) {
        EXPECT_NE(find_glyph(font::kMedium, c), nullptr) << static_cast<uint32_t>(c);
        EXPECT_NE(find_glyph(font::kSmall, c), nullptr) << static_cast<uint32_t>(c);
    }
    EXPECT_NE(find_glyph(font::kSmall, char32_t{0xB0}), nullptr);  // the degree sign
    EXPECT_EQ(find_glyph(font::kLarge, U'A'), nullptr);
    // The accented letters of Latin-1, for names: all of U+00C0 to U+00FF.
    for (char32_t c = 0xC0; c <= 0xFF; ++c) {
        EXPECT_NE(find_glyph(font::kSmall, c), nullptr) << static_cast<uint32_t>(c);
    }
}

// The number of separate runs of black in a glyph's first row.
int runs_in_first_row(const Font &font, const Glyph &glyph)
{
    int runs = 0;
    bool before = false;
    for (int x = 0; x < glyph.width; ++x) {
        const bool black = (font.bits[glyph.offset + x / 8] & (0x80 >> (x % 8))) != 0;
        runs += black && !before ? 1 : 0;
        before = black;
    }
    return runs;
}

TEST(DisplayFont, UmlautsAreThePlainLetterWithItsDots)
{
    // FreeType draws "ü" as a shape of its own: at 16 px a row higher than "u" and with a thinner
    // stem. The font script puts the dots on the plain letter's bitmap instead.
    const std::pair<char32_t, char> pairs[] = {{0xC4, 'A'}, {0xD6, 'O'}, {0xDC, 'U'},
                                               {0xE4, 'a'}, {0xF6, 'o'}, {0xFC, 'u'}};
    for (const auto &[umlaut, letter] : pairs) {
        const Glyph *with = find_glyph(font::kSmall, umlaut);
        const Glyph *plain = find_glyph(font::kSmall, static_cast<char32_t>(letter));
        ASSERT_NE(with, nullptr) << letter;
        ASSERT_NE(plain, nullptr) << letter;
        EXPECT_EQ(with->advance, plain->advance) << letter;
        EXPECT_EQ(with->left, plain->left) << letter;
        ASSERT_EQ(with->width, plain->width) << letter;
        ASSERT_GT(with->height, plain->height) << letter;
        EXPECT_EQ(with->top + with->height, plain->top + plain->height) << letter;  // on the same baseline
        const int row_bytes = (plain->width + 7) / 8;
        const uint8_t *lower = font::kSmall.bits + with->offset + (with->height - plain->height) * row_bytes;
        EXPECT_TRUE(std::equal(lower, lower + plain->height * row_bytes, font::kSmall.bits + plain->offset)) << letter;
    }
}

TEST(DisplayFont, UmlautsHaveTwoSeparateDots)
{
    // At 16 px the hinter draws the two dots as one bar: the font script draws them itself.
    for (const char32_t c : {0xC4, 0xD6, 0xDC, 0xE4, 0xF6, 0xFC}) {  // Ä Ö Ü ä ö ü
        const Glyph *glyph = find_glyph(font::kSmall, c);
        ASSERT_NE(glyph, nullptr) << static_cast<uint32_t>(c);
        EXPECT_EQ(runs_in_first_row(font::kSmall, *glyph), 2) << static_cast<uint32_t>(c);
    }
}

TEST(DisplayFont, GlyphTablesAreSortedAndInsideTheLine)
{
    for (const Font *font : {&font::kLarge, &font::kMedium, &font::kSmall}) {
        ASSERT_FALSE(font->glyphs.empty());
        for (std::size_t i = 0; i < font->glyphs.size(); ++i) {
            const Glyph &glyph = font->glyphs[i];
            if (i > 0) {
                EXPECT_LT(font->glyphs[i - 1].codepoint, glyph.codepoint);
            }
            EXPECT_GE(glyph.top, 0);
            EXPECT_LE(glyph.top + glyph.height, font->line_height);
            EXPECT_GT(glyph.advance, 0);
        }
    }
}

TEST(DisplayFont, DrawsALetterWithoutItsAccentAndAnythingElseAsAQuestionMark)
{
    const Glyph *question = find_glyph(font::kSmall, U'?');
    ASSERT_NE(question, nullptr);
    // The small font has the umlauts: each is drawn as itself.
    const Glyph *umlaut = find_glyph(font::kSmall, char32_t{0xFC});
    ASSERT_NE(umlaut, nullptr);
    EXPECT_EQ(glyph_or_fallback(font::kSmall, char32_t{0xFC}), umlaut);
    EXPECT_NE(umlaut, find_glyph(font::kSmall, U'u'));
    // The medium font has ASCII and the degree sign only: there the letter stands without its accent.
    const Glyph *u = find_glyph(font::kMedium, U'u');
    ASSERT_NE(u, nullptr);
    ASSERT_EQ(find_glyph(font::kMedium, char32_t{0xFC}), nullptr);
    EXPECT_EQ(glyph_or_fallback(font::kMedium, U'u'), u);
    EXPECT_EQ(glyph_or_fallback(font::kMedium, char32_t{0xFC}), u);
    EXPECT_EQ(glyph_or_fallback(font::kMedium, char32_t{0xC4}), find_glyph(font::kMedium, U'A'));
    EXPECT_EQ(glyph_or_fallback(font::kMedium, char32_t{0xF7}), find_glyph(font::kMedium, U'?'));  // the division sign
    EXPECT_EQ(glyph_or_fallback(font::kSmall, char32_t{0x20AC}), question);
    EXPECT_EQ(glyph_or_fallback(font::kSmall, char32_t{0xFFFD}), question);
    // The large font has no '?': such a character is left out.
    EXPECT_EQ(glyph_or_fallback(font::kLarge, U'A'), nullptr);
}

TEST(DisplayFont, MeasuresAndCutsText)
{
    const int a = find_glyph(font::kSmall, U'a')->advance;
    const int b = find_glyph(font::kSmall, U'b')->advance;
    EXPECT_EQ(text_width(font::kSmall, ""), 0);
    EXPECT_EQ(text_width(font::kSmall, "ab"), a + b);
    EXPECT_EQ(fit_text(font::kSmall, "abab", 1000), "abab");
    EXPECT_EQ(fit_text(font::kSmall, "abab", a + b), "ab");
    EXPECT_EQ(fit_text(font::kSmall, "abab", a + b + a - 1), "ab");
    EXPECT_EQ(fit_text(font::kSmall, "abab", 0), "");
    // Never in the middle of a character.
    const std::string_view kueche = "K\xC3\xBC" "che";
    const int k = find_glyph(font::kSmall, U'K')->advance;
    EXPECT_EQ(fit_text(font::kSmall, kueche, k), "K");
    const int umlaut = find_glyph(font::kSmall, char32_t{0xFC})->advance;
    EXPECT_EQ(text_width(font::kSmall, kueche.substr(0, 3)), k + umlaut);
    EXPECT_EQ(fit_text(font::kSmall, kueche, k + umlaut - 1), "K");
    EXPECT_EQ(fit_text(font::kSmall, kueche, k + umlaut), "K\xC3\xBC");
}

TEST(DisplayCanvas, DrawsTextAboveItsBaselineAndMovesThePen)
{
    Canvas canvas;
    const int end = canvas.draw_text(20, 60, font::kLarge, "18");
    EXPECT_EQ(end, 20 + text_width(font::kLarge, "18"));
    EXPECT_GT(black_pixels(canvas), 100);
    // Digits stand on the baseline and stay inside the line.
    EXPECT_EQ(black_pixels(canvas), black_pixels(canvas, 20, 60 - font::kLarge.ascent, end, 61));

    Canvas right;
    const int start = right.draw_text_right(200, 60, font::kLarge, "18");
    EXPECT_EQ(start, 200 - text_width(font::kLarge, "18"));
    EXPECT_EQ(black_pixels(right), black_pixels(canvas));
}

// --- What a screen holds ---

TEST(DisplayScreen, FixedTextCutsBetweenCharacters)
{
    FixedText<6> text("K\xC3\xBC" "che");  // 6 bytes: fits
    EXPECT_EQ(text.view(), "K\xC3\xBC" "che");
    text.set("abcde\xC3\xBC");  // the umlaut would be cut in half
    EXPECT_EQ(text.view(), "abcde");
    text.set("ab");
    EXPECT_EQ(text.view(), "ab");
    EXPECT_EQ(text, FixedText<6>("ab"));  // what was there before does not count
    EXPECT_NE(text, FixedText<6>("abc"));
}

TEST(DisplayScreen, RoundsToTheNearestStep)
{
    EXPECT_EQ(round_steady(21'449, 100, std::nullopt), 214);
    EXPECT_EQ(round_steady(21'450, 100, std::nullopt), 215);
    EXPECT_EQ(round_steady(-1'250, 100, std::nullopt), -13);  // half away from zero
    EXPECT_EQ(round_steady(-1'249, 100, std::nullopt), -12);
    EXPECT_EQ(round_steady(0, 100, std::nullopt), 0);
}

TEST(DisplayScreen, StaysOnTheShownValueWhileTheReadingHovers)
{
    // Shown 21.4: readings up to three quarters of a step away keep it.
    EXPECT_EQ(round_steady(21'474, 100, 214), 214);
    EXPECT_EQ(round_steady(21'326, 100, 214), 214);
    // Further away, the value is rounded as usual.
    EXPECT_EQ(round_steady(21'475, 100, 214), 215);
    EXPECT_EQ(round_steady(21'325, 100, 214), 213);
    EXPECT_EQ(round_steady(22'000, 100, 214), 220);
    EXPECT_EQ(round_steady(-1'274, 100, -12), -12);
    EXPECT_EQ(round_steady(-1'275, 100, -12), -13);
}

TEST(DisplayScreen, TakesTheValuesOfASnapshot)
{
    sensors::SensorSnapshot snapshot;
    snapshot.temperature_mc = 21'449;
    snapshot.humidity_mpercent = 45'500;
    snapshot.pressure_milli_pa = 96'849'000;  // 968.49 hPa
    snapshot.co2_ppm = 612;
    snapshot.voc_index = 104;
    snapshot.nox_index = 1;
    const Values values = to_values(snapshot, Values{});
    EXPECT_EQ(values.temperature_dc, 214);
    EXPECT_EQ(values.humidity_pct, 46);
    EXPECT_EQ(values.pressure_hpa, 968);
    EXPECT_EQ(values.co2_ppm, 612);
    EXPECT_EQ(values.voc_index, 104);
    EXPECT_EQ(values.nox_index, 1);

    // The next minute's means hover: the shown digits stay.
    snapshot.temperature_mc = 21'460;
    snapshot.humidity_mpercent = 45'400;
    snapshot.pressure_milli_pa = 96'855'000;
    EXPECT_EQ(to_values(snapshot, values), values);
}

TEST(DisplayScreen, MissingReadingsStayEmptyAndCo2IsCappedAtFourDigits)
{
    sensors::SensorSnapshot snapshot;
    snapshot.co2_ppm = 40'000;
    Values shown;
    shown.temperature_dc = 214;  // a value shown before does not come back without a reading
    const Values values = to_values(snapshot, shown);
    EXPECT_FALSE(values.temperature_dc);
    EXPECT_FALSE(values.humidity_pct);
    EXPECT_FALSE(values.pressure_hpa);
    EXPECT_FALSE(values.voc_index);
    EXPECT_FALSE(values.nox_index);
    EXPECT_EQ(values.co2_ppm, 9999);
}

Values usual_values()
{
    Values values;
    values.temperature_dc = 214;
    values.humidity_pct = 45;
    values.co2_ppm = 612;
    values.voc_index = 104;
    values.nox_index = 1;
    values.pressure_hpa = 968;
    return values;
}

TEST(DisplayScreen, EqualScreensAreEqualPictures)
{
    const Screen a = values_screen("Wohnzimmer", usual_values(), Notice::None);
    Screen b = values_screen("Wohnzimmer", usual_values(), Notice::None);
    EXPECT_EQ(a, b);
    Canvas first;
    Canvas second;
    render(a, first);
    second.fill_rect(0, 0, kWidth, kHeight);  // render() starts from white whatever was there
    render(b, second);
    EXPECT_EQ(first.frame(), second.frame());

    b.values.co2_ppm = 613;
    EXPECT_NE(a, b);
    render(b, second);
    EXPECT_NE(first.frame(), second.frame());
    EXPECT_NE(a, values_screen("Wohnzimmer", usual_values(), Notice::NoWifi));
    EXPECT_NE(a, values_screen("Bad", usual_values(), Notice::None));
    // A kind's unused fields are empty, whatever the screen before held.
    EXPECT_EQ(setup_screen("ClimaSense-a1b2c3").name.view(), "");
    EXPECT_EQ(update_screen(), update_screen());
    EXPECT_NE(start_screen("Bad", "0.13.0"), start_screen("Bad", "0.13.1"));
}

constexpr std::string_view kLongestWeakText = "Weak charger: no radar/tags/CO2";  // board::weak_charger_text()

TEST(DisplayScreen, TheWholeWeakChargerTextFits)
{
    EXPECT_LE(text_width(font::kSmall, kLongestWeakText), kWidth - 8);
    EXPECT_LE(text_width(font::kSmall, "Safety cut-off faulty"), kWidth - 8);  // Notice::NoCutOff
    EXPECT_LE(text_width(font::kSmall, "Safety cut-off untested"), kWidth - 8);
    const Screen s = values_screen("a", usual_values(), Notice::WeakCharger, kLongestWeakText);
    EXPECT_EQ(s.detail.view(), kLongestWeakText);
    EXPECT_NE(s, values_screen("a", usual_values(), Notice::WeakCharger, "Weak charger"));
}

TEST(DisplayRefresh, StartsBetweenTwoMessages)
{
    using display::quiet_for_refresh;
    EXPECT_FALSE(quiet_for_refresh(0, 15'000));
    EXPECT_TRUE(quiet_for_refresh(500, 15'000));
    EXPECT_TRUE(quiet_for_refresh(10'500, 15'000));
    EXPECT_FALSE(quiet_for_refresh(10'501, 15'000));
    EXPECT_TRUE(quiet_for_refresh(2'000, 5'000));  // a short interval still leaves a window
    EXPECT_FALSE(quiet_for_refresh(3'000, 5'000));
}

TEST(DisplayScreen, EveryScreenDrawsSomethingAndLeavesTheEdgesFree)
{
    Values widest;
    widest.temperature_dc = 288;
    widest.humidity_pct = 100;
    widest.co2_ppm = 2000;
    widest.voc_index = 500;
    widest.nox_index = 500;
    widest.pressure_hpa = 1084;
    const Screen screens[] = {
        start_screen("Wohnzimmer", "0.13.0+1a2b3c4"),
        values_screen("Wohnzimmer", usual_values(), Notice::None),
        values_screen("A name as long as a name may be!", widest, Notice::SensorFault),
        values_screen("", Values{}, Notice::NoBroker),
        values_screen("Wohnzimmer", widest, Notice::WeakCharger, kLongestWeakText),
        values_screen("Wohnzimmer", widest, Notice::NoCutOff),
        setup_screen("ClimaSense-a1b2c3"),
        update_screen(),
    };
    Canvas canvas;
    for (const Screen &screen : screens) {
        render(screen, canvas);
        EXPECT_GT(black_pixels(canvas), 300) << static_cast<int>(screen.kind);
        // Two pixels of white all round: nothing was drawn up to, or cut off at, an edge.
        EXPECT_EQ(black_pixels(canvas, 0, 0, kWidth, 2), 0) << static_cast<int>(screen.kind);
        EXPECT_EQ(black_pixels(canvas, 0, kHeight - 2, kWidth, kHeight), 0) << static_cast<int>(screen.kind);
        EXPECT_EQ(black_pixels(canvas, 0, 0, 2, kHeight), 0) << static_cast<int>(screen.kind);
        EXPECT_EQ(black_pixels(canvas, kWidth - 2, 0, kWidth, kHeight), 0) << static_cast<int>(screen.kind);
    }
}

TEST(DisplayScreen, WideValuesDoNotRunIntoEachOther)
{
    // 28.8 degrees, 100 %, 2000 ppm: between the three large values a column of white is left.
    Values wide = usual_values();
    wide.temperature_dc = 288;
    wide.humidity_pct = 100;
    wide.co2_ppm = 2000;
    Canvas canvas;
    render(values_screen("x", wide, Notice::None), canvas);
    const int temperature_end = 4 + text_width(font::kLarge, "28.8");
    const int co2_start = kWidth - 4 - text_width(font::kLarge, "2000");
    const int top = 58 - font::kLarge.ascent;
    int gaps = 0;
    bool in_gap = false;
    for (int x = temperature_end - 2; x < co2_start + 2; ++x) {
        const bool white = black_pixels(canvas, x, top, x + 1, 59) == 0;  // the large line, below the labels
        gaps += white && !in_gap ? 1 : 0;
        in_gap = white;
    }
    EXPECT_GE(gaps, 4);  // 28.8 | 1 | 0 | 0 | 2000: a gap before each digit of 100, and one after it
}

// --- When the panel is refreshed ---

constexpr uint32_t kRefreshS = 60;  // the refresh interval the tests run with

TEST(DisplayRefresh, FirstPictureIsAFullRefresh)
{
    RefreshPolicy policy(kRefreshS);
    EXPECT_EQ(policy.decide(start_screen("a", "1"), 0).refresh, Refresh::Full);
    EXPECT_FALSE(policy.shown());
}

TEST(DisplayRefresh, StaticImageHasAWakeupEvenAcrossClockWrap)
{
    RefreshPolicy policy(kRefreshS);
    const Screen screen = values_screen("a", usual_values(), Notice::None);
    constexpr uint32_t start = UINT32_MAX - 100;
    policy.done(screen, Refresh::Full, start);
    constexpr uint32_t due = start + RefreshPolicy::kStaticIntervalS;
    EXPECT_EQ(policy.decide(screen, due - 1).retry_in_s, 1u);
    EXPECT_EQ(policy.decide(screen, due).refresh, Refresh::Full);
}

TEST(DisplayRefresh, AnotherKindOfScreenIsAFullRefreshAtOnce)
{
    RefreshPolicy policy(kRefreshS);
    policy.done(start_screen("a", "1"), Refresh::Full, 100);
    EXPECT_EQ(policy.decide(values_screen("a", usual_values(), Notice::None), 101).refresh, Refresh::Full);
    EXPECT_EQ(policy.decide(setup_screen("ClimaSense-a1b2c3"), 101).refresh, Refresh::Full);
}

TEST(DisplayRefresh, NewValuesWaitForTheRefreshIntervalThenRefreshPartially)
{
    RefreshPolicy policy(kRefreshS);
    policy.done(values_screen("a", usual_values(), Notice::None), Refresh::Full, 100);
    Values changed = usual_values();
    changed.temperature_dc = 215;
    const Screen wanted = values_screen("a", changed, Notice::None);

    auto decision = policy.decide(wanted, 110);
    EXPECT_EQ(decision.refresh, Refresh::None);
    EXPECT_EQ(decision.retry_in_s, kRefreshS - 10);
    decision = policy.decide(wanted, 100 + kRefreshS - 1);
    EXPECT_EQ(decision.refresh, Refresh::None);
    EXPECT_EQ(decision.retry_in_s, 1u);
    EXPECT_EQ(policy.decide(wanted, 100 + kRefreshS).refresh, Refresh::Partial);

    // A notice counts like a value: the same kind of screen.
    EXPECT_EQ(policy.decide(values_screen("a", usual_values(), Notice::NoWifi), 200).refresh, Refresh::Partial);
}

TEST(DisplayRecovery, LateStartupAndNotificationsCannotAdvanceRetry)
{
    display::RetryGate retry;
    EXPECT_EQ(retry.wait_us(0, -1), 0);  // first screen must run before the app starts
    retry.failed(1'000'000);
    EXPECT_EQ(retry.wait_us(90'000'000, -1), -1);
    constexpr int64_t ready = 100'000'000;
    for (int64_t t : {ready, ready + 1, ready + 59'999'999}) {
        EXPECT_EQ(retry.wait_us(t, ready), ready + 60'000'000 - t);
    }
    EXPECT_EQ(retry.wait_us(ready + 60'000'000, ready), 0);
}

TEST(DisplayRecovery, APanelThatNeverAnsweredIsMissingAndNotAFault)
{
    display::PanelHealth health;
    EXPECT_FALSE(health.failed());
    EXPECT_FALSE(health.failed());
    EXPECT_TRUE(health.failed());
    EXPECT_EQ(health.failures(), 3);
    EXPECT_EQ(health.fault(), "");
}

TEST(DisplayRecovery, APanelThatStopsAnsweringAfterItWorkedIsAFault)
{
    display::PanelHealth health;
    EXPECT_FALSE(health.failed());
    EXPECT_FALSE(health.failed());
    health.worked();  // the row starts again
    EXPECT_FALSE(health.failed());
    EXPECT_FALSE(health.failed());
    EXPECT_TRUE(health.failed());
    EXPECT_EQ(health.fault(), "panel stopped answering");
}

TEST(DisplayRecovery, APanelThatAnsweredButNeverWorkedIsAFault)
{
    display::PanelHealth health;
    health.answered();
    EXPECT_FALSE(health.failed());
    EXPECT_FALSE(health.failed());  // an answer alone does not start the row again
    EXPECT_TRUE(health.failed());
    EXPECT_EQ(health.fault(), "panel stopped answering");
}

TEST(DisplayRecovery, ARememberedPanelThatNeverAnswersIsAFault)
{
    display::PanelHealth health(true);
    EXPECT_FALSE(health.failed());
    EXPECT_FALSE(health.failed());
    EXPECT_TRUE(health.failed());
    EXPECT_EQ(health.fault(), "panel does not answer, but one worked here before");
    health.answered();
    EXPECT_EQ(health.fault(), "panel stopped answering");
}

TEST(DisplayRecovery, ManualRequestAndNewScreenWaitForEachFailureDeadline)
{
    display::RefreshPolicy policy(3600);
    display::RetryGate retry;
    const auto screen = values_screen("latest", usual_values(), Notice::None);
    for (int64_t t : {100'000'000LL, 160'000'001LL}) {
        policy.failed();
        retry.failed(t);
        policy.request_full();
        EXPECT_GT(retry.wait_us(t + 1, 0), 0);
        EXPECT_EQ(retry.wait_us(t + 59'999'999, 0), 1);
        EXPECT_EQ(retry.wait_us(t + 60'000'000, 0), 0);
        EXPECT_EQ(policy.decide(screen, 200).refresh, Refresh::Full);
    }
}

TEST(DisplayRefresh, TheRefreshIntervalIsTheOneGiven)
{
    Values changed = usual_values();
    changed.co2_ppm = 613;
    const Screen wanted = values_screen("a", changed, Notice::None);
    for (const uint32_t interval : {10u, 300u, 3600u}) {
        RefreshPolicy policy(interval);
        policy.done(values_screen("a", usual_values(), Notice::None), Refresh::Full, 1000);
        EXPECT_EQ(policy.decide(wanted, 1000 + interval - 1).refresh, Refresh::None) << interval;
        EXPECT_EQ(policy.decide(wanted, 1000 + interval - 1).retry_in_s, 1u) << interval;
        // With an hour between refreshes, every one is a full refresh.
        EXPECT_EQ(policy.decide(wanted, 1000 + interval).refresh,
                  interval >= RefreshPolicy::kFullIntervalS ? Refresh::Full : Refresh::Partial)
            << interval;
        // Another kind of screen does not wait.
        EXPECT_EQ(policy.decide(update_screen(), 1001).refresh, Refresh::Full) << interval;
    }
}

TEST(DisplayRefresh, SixthChangeIsFullAndResetsTheCount)
{
    RefreshPolicy policy(kRefreshS);
    Values values = usual_values();
    policy.done(values_screen("a", values, Notice::None), Refresh::Full, 1000);
    uint32_t now = 1000;
    for (int minute = 1; minute <= 5; ++minute) {
        now += 60;
        values.co2_ppm = 600 + minute;
        const Screen wanted = values_screen("a", values, Notice::None);
        ASSERT_EQ(policy.decide(wanted, now).refresh, Refresh::Partial) << minute;
        policy.done(wanted, Refresh::Partial, now);
    }
    now += 60;
    values.co2_ppm = 700;
    const Screen wanted = values_screen("a", values, Notice::None);
    EXPECT_EQ(policy.decide(wanted, now).refresh, Refresh::Full);
    policy.done(wanted, Refresh::Full, now);
    values.co2_ppm = 701;
    EXPECT_EQ(policy.decide(values_screen("a", values, Notice::None), now + 60).refresh, Refresh::Partial);
}

TEST(DisplayRefresh, AfterAFailureTheNextRefreshIsFull)
{
    RefreshPolicy policy(kRefreshS);
    const Screen screen = values_screen("a", usual_values(), Notice::None);
    policy.done(screen, Refresh::Full, 100);
    policy.failed();
    EXPECT_FALSE(policy.shown());
    EXPECT_EQ(policy.decide(screen, 101).refresh, Refresh::Full);  // even for the same screen
}

TEST(DisplayRefresh, AFullRefreshAskedForComesEvenForTheSameScreen)
{
    RefreshPolicy policy(kRefreshS);
    const Screen screen = values_screen("a", usual_values(), Notice::None);
    policy.done(screen, Refresh::Full, 100);
    policy.done(screen, Refresh::Partial, 400);
    policy.request_full();
    // One second after a refresh, with the screen unchanged: neither waits.
    auto decision = policy.decide(screen, 401);
    EXPECT_EQ(decision.refresh, Refresh::Full);
    EXPECT_EQ(decision.retry_in_s, 0u);
    // A full refresh done ends the request: the same screen then needs nothing again.
    policy.done(screen, Refresh::Full, 404);
    EXPECT_EQ(policy.decide(screen, 1000).refresh, Refresh::None);
}

TEST(DisplayRefresh, FullRefreshesAskedForAreAtLeastThreeMinutesApart)
{
    RefreshPolicy policy(kRefreshS);
    const Screen screen = values_screen("a", usual_values(), Notice::None);
    policy.request_full();
    EXPECT_EQ(policy.decide(screen, 1).refresh, Refresh::Full);  // the first picture never waits
    policy.done(screen, Refresh::Full, 1);
    int refreshes = 0;
    for (uint32_t now = 2; now <= 1 + 3600; ++now) {
        policy.request_full();  // a command every second for an hour
        const auto decision = policy.decide(screen, now);
        if (decision.refresh == Refresh::Full) {
            policy.done(screen, Refresh::Full, now);
            ++refreshes;
        } else {
            EXPECT_GT(decision.retry_in_s, 0u);
            EXPECT_LE(decision.retry_in_s, 180u);
        }
    }
    EXPECT_EQ(refreshes, 20);
}

TEST(DisplayRefresh, AWaitingRequestDoesNotHoldUpNewValues)
{
    RefreshPolicy policy(kRefreshS);
    policy.done(values_screen("a", usual_values(), Notice::None), Refresh::Full, 100);
    policy.request_full();
    Values changed = usual_values();
    changed.temperature_dc = 215;
    const Screen wanted = values_screen("a", changed, Notice::None);
    EXPECT_EQ(policy.decide(wanted, 101).retry_in_s, 59u);  // the value's turn comes first
    EXPECT_EQ(policy.decide(wanted, 160).refresh, Refresh::Partial);
    policy.done(wanted, Refresh::Partial, 160);
    EXPECT_EQ(policy.decide(wanted, 161).retry_in_s, 119u);
    EXPECT_EQ(policy.decide(wanted, 280).refresh, Refresh::Full);
    // Another kind of screen is shown at once, request or not.
    EXPECT_EQ(policy.decide(update_screen(), 161).refresh, Refresh::Full);
}

TEST(DisplayRefresh, AFullRefreshAskedForOutlastsAPartialOne)
{
    RefreshPolicy policy(kRefreshS);
    policy.done(values_screen("a", usual_values(), Notice::None), Refresh::Full, 100);
    policy.request_full();
    Values changed = usual_values();
    changed.temperature_dc = 215;
    const Screen wanted = values_screen("a", changed, Notice::None);
    // A partial refresh meanwhile: the request still stands.
    policy.done(wanted, Refresh::Partial, 279);
    EXPECT_EQ(policy.decide(wanted, 280).refresh, Refresh::Full);
}

// --- The controller ---

// Records what the driver does with the panel's lines, as text: "reset", "wait 1000", "delay 10",
// "12", "01 F9 00 00"; a whole picture as "24 <picture 1>" with the number it was registered under.
class RecordingBus : public PanelBus {
public:
    std::vector<std::string> log;
    int fail_command = -1;  // this command byte is refused
    int late_once = -1;
    int busy_after = -1;    // BUSY never falls after this many waits
    int missing_high = -1;  // 0 = activation, 1 = supply detection, 2 = sleep
    int missing_count = 1;  // this many in a row from there on
    std::optional<uint8_t> status = 0x01;  // what the status read gives: chip ID 01, supply ready
    int assertions = 0;

    void know(const Frame &frame, int number) { frames_.push_back({&frame, number}); }

    void reset() override { log.push_back("reset"); }

    bool command(uint8_t command, std::span<const uint8_t> data) override
    {
        static const char *const kHex = "0123456789ABCDEF";
        std::string line{kHex[command >> 4], kHex[command & 15]};
        if (data.size() == kFrameBytes) {
            line += " <picture ?>";
            for (const auto &[frame, number] : frames_) {
                if (std::ranges::equal(data, *frame)) {
                    line = line.substr(0, 2) + " <picture " + std::to_string(number) + ">";
                }
            }
        } else {
            for (const uint8_t byte : data) {
                line += ' ';
                line += kHex[byte >> 4];
                line += kHex[byte & 15];
            }
        }
        log.push_back(line);
        return command != fail_command;
    }

    std::optional<uint8_t> read(uint8_t command) override
    {
        log.push_back(command == 0x2F ? "read 2F" : "read ?");
        return status;
    }

    bool wait_busy(uint32_t timeout_ms) override
    {
        log.push_back("busy " + std::to_string(timeout_ms));
        const int index = assertions++;
        return missing_high < 0 || index < missing_high || index >= missing_high + missing_count;
    }

    bool wait_idle(uint32_t timeout_ms) override
    {
        log.push_back("wait " + std::to_string(timeout_ms));
        const int index = waits_++;
        return index != late_once && (busy_after < 0 || index < busy_after);
    }

    void delay_ms(uint32_t ms) override { log.push_back("delay " + std::to_string(ms)); }

private:
    std::vector<std::pair<const Frame *, int>> frames_;
    int waits_ = 0;
};

// Reset, software reset and the panel's setup, the same before every refresh but for the border.
std::vector<std::string> setup_with_border(const char *border)
{
    return {
        "reset",       "wait 1000",   "12",    "delay 10", "wait 1000",
        "01 F9 00 00",  // 250 gate lines
        "11 03",        // x and y counting up
        "44 00 0F",     // 16 bytes a row
        "45 00 00 F9 00",
        border,
        "21 00 80",
        "18 80",  // the built-in temperature sensor
    };
}

std::vector<std::string> plus(std::vector<std::string> first, const std::vector<std::string> &more)
{
    first.insert(first.end(), more.begin(), more.end());
    return first;
}

TEST(DisplaySsd1680, FullRefreshWritesThePictureToBothRamsAndSleeps)
{
    RecordingBus bus;
    Ssd1680 panel(bus);
    Canvas picture;
    picture.fill_rect(0, 0, 10, 10);
    bus.know(picture.frame(), 1);

    ASSERT_TRUE(panel.show_full(picture.frame()));
    EXPECT_EQ(bus.log, plus(setup_with_border("3C 05"), {
                                "4E 00", "4F 00 00", "26 <picture 1>",
                                "4E 00", "4F 00 00", "24 <picture 1>",
                                "22 F7", "20", "busy 250", "wait 15000",
                                "22 C0", "20", "wait 400", "14 45", "busy 250", "wait 400",
                                "read 2F", "22 03", "20", "wait 400",
                                "10 01", "busy 250",
                            }));
}

TEST(DisplaySsd1680, PartialRefreshGivesTheControllerTheShownPictureToo)
{
    RecordingBus bus;
    Ssd1680 panel(bus);
    Canvas shown;
    shown.fill_rect(0, 0, 10, 10);
    Canvas picture;
    picture.fill_rect(5, 5, 10, 10);
    bus.know(shown.frame(), 1);
    bus.know(picture.frame(), 2);

    ASSERT_TRUE(panel.show_partial(picture.frame(), shown.frame()));
    EXPECT_EQ(bus.log, plus(setup_with_border("3C 80"), {
                                "4E 00", "4F 00 00", "26 <picture 1>",
                                "4E 00", "4F 00 00", "24 <picture 2>",
                                "22 FF", "20", "busy 250", "wait 5000",
                                "22 C0", "20", "wait 400", "14 45", "busy 250", "wait 400",
                                "read 2F", "22 03", "20", "wait 400",
                                "10 01", "busy 250",
                            }));
}

TEST(DisplaySsd1680, AReleasedBusyLineShowsThatAPanelIsThere)
{
    Canvas picture;
    RecordingBus nothing;
    nothing.busy_after = 0;
    Ssd1680 missing(nothing);
    EXPECT_FALSE(missing.show_full(picture.frame()).has_value());
    EXPECT_FALSE(missing.answered());

    RecordingBus hangs;
    hangs.busy_after = 1;  // answers the reset, then hangs
    Ssd1680 panel(hangs);
    EXPECT_FALSE(panel.show_full(picture.frame()).has_value());
    EXPECT_TRUE(panel.answered());
}

TEST(DisplaySsd1680, NoPanelIsATimeoutBeforeAnythingIsSent)
{
    RecordingBus bus;
    bus.busy_after = 0;  // BUSY high from the start: the pull-up on a board without a panel
    Ssd1680 panel(bus);
    Canvas picture;
    const PanelResult result = panel.show_full(picture.frame());
    ASSERT_FALSE(result);
    EXPECT_EQ(result.error(), PanelError::Timeout);
    EXPECT_STREQ(panel.failed_step(), "");
    EXPECT_EQ(bus.log, (std::vector<std::string>{"reset", "wait 1000"}));
}

TEST(DisplaySsd1680, MissingBusyAssertionOrSleepConfirmationFailsClosed)
{
    for (bool full : {true, false}) {
        for (int missing : {0, 2}) {
            RecordingBus bus;
            bus.missing_high = missing;
            Ssd1680 panel(bus);
            Canvas picture;
            const auto result = full ? panel.show_full(picture.frame())
                                     : panel.show_partial(picture.frame(), picture.frame());
            ASSERT_FALSE(result);
            EXPECT_EQ(result.error(), PanelError::PowerUnknown);
            EXPECT_STREQ(panel.failed_step(),
                         missing == 0 ? "BUSY not high after activation" : "BUSY not high after the sleep command");
            // Refresh, supply on, supply off.
            EXPECT_EQ(std::count(bus.log.begin(), bus.log.end(), "20"), missing == 0 ? 1 : 3);
            EXPECT_EQ(std::count(bus.log.begin(), bus.log.end(), "10 01"), missing == 0 ? 0 : 1);
            EXPECT_EQ(bus.log.back(), "busy 250");
        }
    }
}

TEST(DisplaySsd1680, BusyAfterActivationBlocksStartupWithoutSendingSleep)
{
    RecordingBus bus;
    bus.busy_after = 2;  // the wait after the update command
    Ssd1680 panel(bus);
    Canvas picture;
    const PanelResult result = panel.show_full(picture.frame());
    ASSERT_FALSE(result);
    EXPECT_EQ(result.error(), PanelError::PowerUnknown);
    EXPECT_STREQ(panel.failed_step(), "BUSY not released after the refresh");
    // One reset pulse takes the voltages off a panel whose refresh hangs; nothing follows.
    EXPECT_EQ(bus.log.back(), "reset");
    EXPECT_EQ(bus.log[bus.log.size() - 2], "wait 1000");
    EXPECT_EQ(std::count(bus.log.begin(), bus.log.end(), "reset"), 2);
}

TEST(DisplaySsd1680, LateReleaseStillCompletesSleepWithoutReactivation)
{
    RecordingBus bus;
    bus.late_once = 2;
    Ssd1680 panel(bus);
    Canvas picture;
    ASSERT_TRUE(panel.show_full(picture.frame()));
    EXPECT_EQ(bus.log.back(), "busy 250");
    EXPECT_EQ(std::count(bus.log.begin(), bus.log.end(), "10 01"), 1);
    EXPECT_EQ(std::count(bus.log.begin(), bus.log.end(), "22 F7"), 1);
}

TEST(DisplaySsd1680, SupplyNotReadyIsAFaultAndSwitchesTheSupplyOff)
{
    const std::vector<std::pair<std::optional<uint8_t>, const char *>> cases{
        {0x21, "display supply not ready (fuse F1 tripped, or a fault behind it)"},
        {0x00, "supply check: status not readable"},  // nobody drives the line
        {0xFF, "supply check: status not readable"},
        {std::nullopt, "supply check: status not readable"},
    };
    for (const auto &[status, step] : cases) {
        RecordingBus bus;
        bus.status = status;
        Ssd1680 panel(bus);
        Canvas picture;
        const auto result = panel.show_partial(picture.frame(), picture.frame());
        ASSERT_FALSE(result);
        EXPECT_EQ(result.error(), PanelError::PowerUnknown);
        EXPECT_STREQ(panel.failed_step(), step);
        const std::vector<std::string> end(bus.log.end() - 4, bus.log.end());
        EXPECT_EQ(end, (std::vector<std::string>{"22 03", "20", "wait 400", "10 01"}));
    }
}

TEST(DisplaySsd1680, OtherStatusBitsDoNotMatter)
{
    RecordingBus bus;
    bus.status = 0x15;  // low logic supply flag and busy flag: not asked for
    Ssd1680 panel(bus);
    Canvas picture;
    EXPECT_TRUE(panel.show_full(picture.frame()));
}

TEST(DisplaySsd1680, ASupplyCheckThatDoesNotRunIsAFault)
{
    {
        RecordingBus bus;
        bus.missing_high = 1;
        bus.missing_count = 3;
        Ssd1680 panel(bus);
        Canvas picture;
        ASSERT_FALSE(panel.show_full(picture.frame()));
        EXPECT_STREQ(panel.failed_step(), "supply check: detection not run");
        EXPECT_EQ(std::count(bus.log.begin(), bus.log.end(), "14 45"), 3);
        EXPECT_EQ(bus.log.back(), "10 01");  // the supply is off, so the controller can sleep
    }
    // A hang: no further command, one reset pulse to take the voltages off.
    // The waits: two at the start, the refresh, supply on, detection, supply off.
    const char *const steps[] = {"supply check: analog supply not switched on", "supply check: detection not finished",
                                 "supply check: analog supply not switched off"};
    for (int i = 0; i < 3; ++i) {
        RecordingBus bus;
        bus.late_once = 3 + i;
        Ssd1680 panel(bus);
        Canvas picture;
        ASSERT_FALSE(panel.show_full(picture.frame()));
        EXPECT_STREQ(panel.failed_step(), steps[i]);
        EXPECT_EQ(std::count(bus.log.begin(), bus.log.end(), "22 03"), i == 2 ? 1 : 0);
        EXPECT_EQ(std::count(bus.log.begin(), bus.log.end(), "10 01"), 0);
        EXPECT_EQ(bus.log.back(), "reset");
    }
}

TEST(DisplaySsd1680, AMissedDetectionPulseIsLookedForAgain)
{
    // An erase of the flash during an update can hide the 50 ms pulse once or twice.
    for (const int missed : {1, 2}) {
        RecordingBus bus;
        bus.missing_high = 1;
        bus.missing_count = missed;
        Ssd1680 panel(bus);
        Canvas picture;
        EXPECT_TRUE(panel.show_full(picture.frame()));
        EXPECT_EQ(std::count(bus.log.begin(), bus.log.end(), "14 45"), missed + 1);
    }
}

TEST(DisplaySsd1680, UncertainActivationOrSleepBlocksFurtherRefresh)
{
    for (int command : {0x20, 0x10}) {
        RecordingBus bus;
        bus.fail_command = command;
        Ssd1680 panel(bus);
        Canvas picture;
        const auto result = panel.show_partial(picture.frame(), picture.frame());
        ASSERT_FALSE(result);
        EXPECT_EQ(result.error(), PanelError::PowerUnknown);
        EXPECT_STREQ(panel.failed_step(), command == 0x20 ? "activation command not sent" : "sleep command not sent");
    }
}

TEST(DisplaySsd1680, StopsAtTheFirstRefusedTransfer)
{
    RecordingBus bus;
    bus.fail_command = 0x44;
    Ssd1680 panel(bus);
    Canvas picture;
    const PanelResult result = panel.show_partial(picture.frame(), picture.frame());
    ASSERT_FALSE(result);
    EXPECT_EQ(result.error(), PanelError::Bus);
    EXPECT_EQ(bus.log.back(), "44 00 0F");
}

}  // namespace
