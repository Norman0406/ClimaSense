# Rev 2.0 microphone and sensor interface proposal

Historical proposal. GPIO6 now carries display BUSY. See the [current microphone comparison](../hardware/rev-2.0-system.md#microphone-alternatives).

Engineering proposal for MIC and SDA from the [hardware follow-up](rev-2.0-hardware-followup.md).
The numbers below describe a proposed change to the board based on 270068a. They do
not qualify the existing layout. Run [the corner checks](rev-2.0-sensor-interface.py)
with Python 3.

## Use one receiver and exchange two processor pins

On the lower edge of the processor (U4), move sensor data to GPIO5 (module pin 5).
Keep clock on GPIO7 and the two existing 4.7 kΩ pull-ups on the switched supply.
Move the sound data input to GPIO6 (pin 6), driven by a comparator on the main
rail. The microphone (U11) on the lower right island keeps both clocks, its
100 kΩ pull-down, port and existing test point. Only the processor end changes.

The [ESP32-C6 reset table and footnote 5](https://documentation.espressif.com/esp32-c6_datasheet_en.pdf#page=16)
give MTDI an input without a pull and MTCK a possible pull-up. The latter now
terminates at the receiver output on the same supply. GPIO5 samples an unused
SDIO timing option. It does not select download mode. Do not enable external
pad JTAG or change fuses. Leave the Rev 1 pin map unchanged. Match both firmware
slots to the new board, including shutdown, pin holds and recovery. Old firmware
could use the receiver output as an open-drain bus.

At 100 kHz the external pull alone draws at most 0.725 mA at zero volts in
the tolerance screen. The 1 µs rise limit corresponds to 247 pF total under
the [NXP RC approximation](https://www.nxp.com/docs/en/user-guide/UM10204.pdf).
An off-state separation of 300 mV would require 62.8 µA through the largest
pull-up. Removing the reset pull eliminates its contribution. Verify aggregate
leakage, ROM behaviour, bus release before shutdown and unequal supply decay.
This change introduces no isolator for active faults on clocks or bus lines.

## Receiver and placement

Use [TI TLV3501AIDBVR](https://www.ti.com/lit/ds/symlink/tlv3501.pdf)
on main 3.3 V, pins 2 and 6 grounded. Pin 3 reads raw microphone data through
470 Ω. Pin 1 uses half the main supply through two 4.7 kΩ resistors and 10 nF
to ground. The reference time constant is 23.5 µs. The capacitor reduces
coupling via the comparator differential input capacitance. Allow settling
before audio. Pin 5 drives GPIO6 through 470 Ω to limit unintended contention
and edge current. Pin 4 has local 100 nF bypass and shares the module bulk
capacitor. Verify supply impedance and return path after routing.

| Proposed part | Centre in board mm | Purpose |
|---|---|---|
| U17 | 25.00, 31.45 | Pin 1 lower left, pin 4 upper right |
| R47, R48 | 22.00, 32.35 and 33.28 | Reference divider, C25900 |
| C47 | 20.00, 32.85 | Reference filter, C318576 |
| R49 | 27.25, 32.75 | Raw data input, C478872 |
| R50 | 21.40, 29.00 | Digital output, C478872 |
| C46 | 27.25, 30.15 | Local bypass, C1525 |

The [supplier listing](https://jlcpcb.com/partdetail/TexasInstruments-TLV3501AIDBVR/C193413)
showed about USD 1.84 per receiver, excluding assembly and the six passives.
The [supplier drawing](https://lceda.cn/api/products/C193413/components?version=6.4.19.5)
has six pads with 2.70 mm row spacing and pin 1 bottom right. Use TI DBV0006A
2.60 mm centres, 1.10 × 0.60 mm pads at 0.95 mm pitch. Check the rotated pin map
and 0.05 mm per-row difference without moving lands to the supplier pattern.
The 1.45 mm package fits the nominal low-part height. Check the actual case.

## Electrical limits

The [microphone data sheet](https://product.tdk.com/system/files/dam/doc/product/sw_piezo/mic/mems-mic/data_sheet/ds-000069-ics-43434-v1.2.pdf#page=6)
gives 0.65 and 0.35 times supply, versus 0.75 and 0.25 at the processor.
The proposed receiver gives 284 mV high and 307 mV low input margin over
3.15–3.463 V main and 3.2505–3.3495 V island, assuming the same microphone
ratios across the range. This includes independent ±1.6% divider errors,
20 mV threshold and 50 mV ground/noise allowances. Table 5 stops at 3.3 V
despite the wider operating range. Excursions above it remain extrapolations.
TI specifies 50 mV output headroom at 1 mA under its table conditions.
Even 3.63 V across the input resistor alone gives under 7.85 mA against
TI's 10 mA clamp limit. This does not establish harmless reverse feeding.

At 48 kHz the shortest 40% clock interval is 130.2 ns. After 75 ns microphone
delay, 7 ns receiver delay at 20 mV overdrive and two 470 Ω RC transitions,
10 pF on each local node leaves 26.6 ns, 20 pF leaves 4.9 ns. Account separately
for clock and data flight, receiver edge, GPIO matrix and setup. Verify the
85 pF microphone load ceiling and the idle half-frame transition. Repeat at
16 kHz. The RC values are sensitivities, not extracted capacitances.

TI gives 3.2 mA typical and 5 mA maximum quiescent at 5 V with output high.
Add up to 0.39 mA for the divider, then include switching and bypass charging.
Recheck USB host, withdrawal and panel overlap budgets. The receiver stays
on during programming. It cannot establish suspend compliance.

The [INMP441](https://jlcpcb.com/partdetail/TDKInvenSense-INMP441/C5438445)
had no indicated stock and would change the port. The [T5848](https://datasheet.lcsc.com/datasheet/pdf/d238399e4bf2efa674db85db7a27f06b.pdf?productCode=C20344623#page=7)
and [SPH0645](https://www.knowles.com/docs/default-source/model-downloads/sph0645lm4h-b-datasheet-rev-c.pdf#page=3)
give 0.7 times supply high, still short of 0.75. Retaining the discontinued
microphone leaves stock, acoustic port and assembly process checks open.
