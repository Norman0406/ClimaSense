#include "sensors/a_weighting.h"

#include <cmath>
#include <complex>
#include <numbers>

namespace sensors::mic {

namespace {

// IEC 61672-1, annex E: the A-weighting's pole frequencies.
constexpr double kF1 = 20.598997;
constexpr double kF2 = 107.65265;
constexpr double kF3 = 737.86223;
constexpr double kF4 = 12194.217;

constexpr double kTwoPi = 2.0 * std::numbers::pi;

double analog_magnitude(double f)
{
    const std::complex<double> s(0.0, kTwoPi * f);
    const double w1 = kTwoPi * kF1;
    const double w2 = kTwoPi * kF2;
    const double w3 = kTwoPi * kF3;
    const double w4 = kTwoPi * kF4;
    const std::complex<double> h = s * s * s * s / ((s + w1) * (s + w1) * (s + w2) * (s + w3) * (s + w4) * (s + w4));
    return std::abs(h);
}

int32_t q30(double v) { return static_cast<int32_t>(std::lround(v * 1073741824.0)); }

struct HighPassDesign {
    double g;
    double a1;
    double a2;
};

// s^2 / ((s + pa)(s + pb)) by the bilinear transform, c = 2 fs.
HighPassDesign high_pass(double pa, double pb, double c)
{
    const double d0 = (c + pa) * (c + pb);
    return {c * c / d0, ((c + pa) * (pb - c) + (pa - c) * (c + pb)) / d0, (pa - c) * (pb - c) / d0};
}

std::complex<double> high_pass_response(const HighPassDesign &d, std::complex<double> z1)
{
    // z1 = e^-jw
    const std::complex<double> one(1.0, 0.0);
    return d.g * (one - 2.0 * z1 + z1 * z1) / (one + d.a1 * z1 + d.a2 * z1 * z1);
}

}  // namespace

double analog_a_weighting_db(double frequency_hz)
{
    return 20.0 * std::log10(analog_magnitude(frequency_hz) / analog_magnitude(1000.0));
}

AWeightingCoefficients design_a_weighting(uint32_t sample_rate_hz)
{
    const double fs = static_cast<double>(sample_rate_hz);
    const double c = 2.0 * fs;
    const HighPassDesign s1 = high_pass(kTwoPi * kF1, kTwoPi * kF1, c);
    const HighPassDesign s2 = high_pass(kTwoPi * kF2, kTwoPi * kF3, c);

    // The FIR [a, b, a] has the magnitude b + 2a cos(w): 1 at DC, the analog 1 / (1 + (f/f4)^2) at
    // the fit frequency.
    const double fit_hz = sample_rate_hz >= 32'000 ? 10'000.0 : 5'000.0;
    const double w_fit = kTwoPi * fit_hz / fs;
    const double target = 1.0 / (1.0 + (fit_hz / kF4) * (fit_hz / kF4));
    double a = (1.0 - target) / (2.0 * (1.0 - std::cos(w_fit)));
    double b = 1.0 - 2.0 * a;

    // Gain for 0 dB at 1 kHz.
    const double w1k = kTwoPi * 1000.0 / fs;
    const std::complex<double> z1 = std::polar(1.0, -w1k);
    const double fir_1k = b + 2.0 * a * std::cos(w1k);
    const double gain_1k = std::abs(high_pass_response(s1, z1) * high_pass_response(s2, z1)) * fir_1k;
    a /= gain_1k;
    b /= gain_1k;

    AWeightingCoefficients out{};
    out.hp[0] = {q30(s1.g), q30(s1.a1), q30(s1.a2)};
    out.hp[1] = {q30(s2.g), q30(s2.a1), q30(s2.a2)};
    out.fir_a = q30(a);
    out.fir_b = q30(b);
    return out;
}

}  // namespace sensors::mic
