// A-weighting filter for the microphone (ICS-43434, revision 2.0) in fixed point. Pure, tested on the
// PC by feeding sines (firmware/test/host/test_sound.cpp). Written, not run on a board.
//
// The analog A-weighting of IEC 61672-1 has four pole frequencies, 20.598997 Hz (double), 107.65265 Hz,
// 737.86223 Hz and 12194.217 Hz (double), and four zeros at 0 Hz; it reproduces the standard's table of
// nominal weightings at the exact base-10 frequencies to 0.05 dB. Here it is made of three sections:
//   1. s^2 / (s + w1)^2               (the double pole at 20.6 Hz)
//   2. s^2 / ((s + w2)(s + w3))       (the poles at 107.7 and 737.9 Hz)
//   3. 1 / (1 + s / w4)^2             (the double pole at 12.2 kHz)
// Sections 1 and 2 are mapped with the plain bilinear transform (z = (1 + s/2fs) / (1 - s/2fs)):
// their poles lie far below the Nyquist frequency, where the transform's frequency warping is small, and
// their zeros at z = 1 stay exact, so the filter removes any DC offset of the microphone on its own (the
// ICS-43434's own high-pass at about 24 Hz removes most of it already; no separate DC filter). The
// bilinear transform would squeeze section 3 to 0 at the Nyquist frequency and cost up to 3 dB at
// 10 kHz at 48 kHz; it is replaced by a symmetric 3-tap FIR [a, b, a] (linear phase, b + 2a = 1 for
// 0 dB at DC) whose magnitude equals the analog section's at a fit frequency: 10 kHz at 48 kHz,
// 5 kHz at 16 kHz. The gain that makes the whole filter 0 dB at 1 kHz is folded into the FIR.
//
// Deviation from the analog A-weighting (computed from these coefficients, and checked by the tests):
//   16 kHz: within 0.05 dB from 20 Hz to 5 kHz, +0.3 dB at 6.3 kHz. Nothing above about 6.7 kHz is
//           measured (the microphone's band ends at 0.417 fs), so this rate meets no class of IEC
//           61672-1, which sets its limits up to 20 kHz whatever the sample rate.
//   48 kHz: within 0.4 dB from 20 Hz to 10 kHz; -1.3 dB at 12.5 kHz, -5.6 dB at 16 kHz, all inside
//           the class 1 limits of IEC 61672-1 (+2.0/-5.0 dB at 12.5 kHz, +2.5/-16 dB at 16 kHz).
// Both are the digital filter alone. The ICS-43434 has a high-pass of its own, -3 dB at about 24 Hz
// (DS-000069), which takes the 20 and 25 Hz bands below class 1's limits; for A-weighted room
// levels, where those bands are weighted down by 50 and 45 dB, that does not show.
//
// Fixed point: the 24-bit samples are taken 6 bits up (Q6, a full-scale sine is +-2^29). Coefficients
// are Q30 (they lie between -2 and 2). Sections 1 and 2 are direct form I: v = x0 - 2 x1 + x2 exactly
// in integers, then acc = g v - a1 y1 - a2 y2 in 64 bits, rounded back to Q6 and limited to +-2^30,
// twice a full-scale sine: the filter's largest gain is +1.3 dB (at 2.5 kHz), so a signal the
// microphone can deliver is not clipped. The six fractional bits keep the rounding noise, which the
// poles near z = 1 amplify, far below the microphone's own noise (-90 dBFS; the tests check a 1 kHz sine
// at -80 dBFS to 0.01 dB and at -100 dBFS to 0.05 dB, and 100 Hz, weighted 19 dB down, to 0.1 and 1 dB).
#pragma once

#include <cstdint>

namespace sensors::mic {

// Sample rates the microphone path supports (settings: 16 kHz by default, or 48 kHz).
inline constexpr uint32_t kRate16k = 16'000;
inline constexpr uint32_t kRate48k = 48'000;

// The 24-bit sample is shifted up by this before filtering.
inline constexpr int kInputShift = 6;

struct AWeightingCoefficients {
    // Sections 1 and 2: y = g (x0 - 2 x1 + x2) - a1 y1 - a2 y2, Q30.
    struct HighPass {
        int32_t g;
        int32_t a1;
        int32_t a2;
    } hp[2];
    // Section 3: y = a (x0 + x2) + b x1, Q30, with the 0 dB at 1 kHz gain in it.
    int32_t fir_a;
    int32_t fir_b;
};

// The coefficients for a sample rate (16000 or 48000; any other rate uses the 48 kHz fit at 10 kHz,
// or 5 kHz below 32 kHz). Computed in double, once when the microphone starts.
AWeightingCoefficients design_a_weighting(uint32_t sample_rate_hz);

// The analog A-weighting in dB relative to 1 kHz (for the tests, and as the reference).
double analog_a_weighting_db(double frequency_hz);

class AWeighting {
public:
    explicit AWeighting(const AWeightingCoefficients &c) : c_(c) {}

    // One 24-bit sample in; the A-weighted sample out, in Q6 (shift right by kInputShift for 24-bit
    // units).
    int32_t process(int32_t sample24)
    {
        int32_t x = sample24 * (1 << kInputShift);
        for (int i = 0; i < 2; ++i) {
            x = high_pass(hp_[i], c_.hp[i], x);
        }
        const int64_t acc = int64_t{c_.fir_a} * (int64_t{x} + fir_x2_) + int64_t{c_.fir_b} * fir_x1_;
        fir_x2_ = fir_x1_;
        fir_x1_ = x;
        return saturate(acc);
    }

    void reset()
    {
        hp_[0] = {};
        hp_[1] = {};
        fir_x1_ = 0;
        fir_x2_ = 0;
    }

private:
    struct State {
        int32_t x1 = 0;
        int32_t x2 = 0;
        int32_t y1 = 0;
        int32_t y2 = 0;
    };

    // Rounds a Q30 product back and limits it to +-kLimit (2^30, twice a full-scale sine): the
    // limit keeps every product sum of the next section inside 64 bits (|g v| < 2^62,
    // |a1 y1| < 2^61, |a2 y2| < 2^60).
    static constexpr int64_t kLimit = int64_t{1} << 30;
    static int32_t saturate(int64_t q30)
    {
        const int64_t y = (q30 + (int64_t{1} << 29)) >> 30;
        return static_cast<int32_t>(y > kLimit ? kLimit : y < -kLimit ? -kLimit : y);
    }

    static int32_t high_pass(State &s, const AWeightingCoefficients::HighPass &c, int32_t x0)
    {
        const int64_t v = int64_t{x0} - 2 * int64_t{s.x1} + int64_t{s.x2};
        const int64_t acc = int64_t{c.g} * v - int64_t{c.a1} * s.y1 - int64_t{c.a2} * s.y2;
        const int32_t y = saturate(acc);
        s.x2 = s.x1;
        s.x1 = x0;
        s.y2 = s.y1;
        s.y1 = y;
        return y;
    }

    AWeightingCoefficients c_;
    State hp_[2];
    int32_t fir_x1_ = 0;
    int32_t fir_x2_ = 0;
};

}  // namespace sensors::mic
