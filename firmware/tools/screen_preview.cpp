// Draws the display's screens on the PC, as the panel would show them: one 1-bit BMP file per
// sample screen. For looking at a layout change without a board.
//
//   g++ -std=c++23 -I components/board/include -I components/display/include -I components/sensors/include
//       tools/screen_preview.cpp components/display/src/{canvas,font,fonts,screen}.cpp
//       -o /tmp/screen_preview
//   /tmp/screen_preview <folder> [scale]
//
// (in firmware/, with the PC's compiler: g++ in WSL here). The host tests' CMake project builds it
// too, as the target screen_preview. `scale` enlarges each pixel (default 1: 250 x 122).
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>

#include "display/canvas.h"
#include "display/screen.h"

namespace {

void put32(std::vector<uint8_t> &out, uint32_t value)
{
    for (int i = 0; i < 4; ++i) {
        out.push_back(static_cast<uint8_t>(value >> (8 * i)));
    }
}

void put16(std::vector<uint8_t> &out, uint16_t value)
{
    out.push_back(static_cast<uint8_t>(value));
    out.push_back(static_cast<uint8_t>(value >> 8));
}

// A 1-bit BMP: palette entry 0 black, 1 white; rows bottom-up, each padded to 4 bytes.
bool write_bmp(const std::string &path, const display::Canvas &canvas, int scale)
{
    const int width = display::kWidth * scale;
    const int height = display::kHeight * scale;
    const int row_bytes = ((width + 31) / 32) * 4;
    std::vector<uint8_t> out;
    out.push_back('B');
    out.push_back('M');
    put32(out, static_cast<uint32_t>(62 + row_bytes * height));
    put32(out, 0);
    put32(out, 62);
    put32(out, 40);
    put32(out, static_cast<uint32_t>(width));
    put32(out, static_cast<uint32_t>(height));
    put16(out, 1);
    put16(out, 1);
    put32(out, 0);
    put32(out, static_cast<uint32_t>(row_bytes * height));
    put32(out, 5118);  // 130 dpi, the panel's, in pixels per metre
    put32(out, 5118);
    put32(out, 2);
    put32(out, 0);
    put32(out, 0x00000000);
    put32(out, 0x00FFFFFF);
    for (int row = height - 1; row >= 0; --row) {
        std::vector<uint8_t> bits(static_cast<std::size_t>(row_bytes), 0);
        for (int column = 0; column < width; ++column) {
            if (!canvas.black(column / scale, row / scale)) {
                bits[static_cast<std::size_t>(column / 8)] |= static_cast<uint8_t>(0x80 >> (column % 8));
            }
        }
        out.insert(out.end(), bits.begin(), bits.end());
    }
    std::FILE *file = std::fopen(path.c_str(), "wb");
    if (file == nullptr) {
        return false;
    }
    const bool ok = std::fwrite(out.data(), 1, out.size(), file) == out.size();
    return std::fclose(file) == 0 && ok;
}

}  // namespace

int main(int argc, char **argv)
{
    if (argc < 2) {
        std::fprintf(stderr, "usage: %s <folder> [scale]\n", argv[0]);
        return 2;
    }
    const std::string folder = argv[1];
    const int scale = argc > 2 ? std::atoi(argv[2]) : 1;
    if (scale < 1 || scale > 16) {
        std::fprintf(stderr, "scale: 1 to 16\n");
        return 2;
    }

    using namespace display;
    Values usual;
    usual.temperature_dc = 214;
    usual.humidity_pct = 45;
    usual.co2_ppm = 612;
    usual.voc_index = 104;
    usual.nox_index = 1;
    usual.pressure_hpa = 968;
    Values widest;
    widest.temperature_dc = 288;
    widest.humidity_pct = 100;
    widest.co2_ppm = 2000;
    widest.voc_index = 500;
    widest.nox_index = 500;
    widest.pressure_hpa = 1084;
    Values partly = usual;
    partly.co2_ppm.reset();
    partly.voc_index.reset();
    partly.nox_index.reset();

    const struct {
        const char *name;
        Screen screen;
    } samples[] = {
        {"start", start_screen("Wohnzimmer", "0.13.0+1a2b3c4")},
        {"values", values_screen("Wohnzimmer", usual, Notice::None)},
        {"values-widest", values_screen("A name as long as a name may be!", widest, Notice::SensorFault)},
        {"values-starting", values_screen("Küche", partly, Notice::NoWifi)},
        {"values-none", values_screen("climasense-a1b2c3", Values{}, Notice::NoBroker)},
        {"values-weak-charger", values_screen("Wohnzimmer", usual, Notice::WeakCharger, "Weak charger: no radar/tags/CO2")},
        {"values-no-cut-off", values_screen("Wohnzimmer", usual, Notice::NoCutOff)},
        {"setup", setup_screen("ClimaSense-a1b2c3")},
        {"update", update_screen()},
    };
    Canvas canvas;
    for (const auto &sample : samples) {
        render(sample.screen, canvas);
        const std::string path = folder + "/" + sample.name + ".bmp";
        if (!write_bmp(path, canvas, scale)) {
            std::fprintf(stderr, "cannot write %s\n", path.c_str());
            return 1;
        }
        std::printf("%s\n", path.c_str());
    }
    return 0;
}
