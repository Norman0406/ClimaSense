# Lead's notes on sources (private until the blind reports are locked)

- **D1 (Everlight 19-337), read.** Rev.8 (2020-05-13, p8) renumbers the terminals of Rev.4 (2013-05-21, p9). The physical part is the same: cathodes on the
  marked side, blue, red, green from top to bottom in the top view. Rev.4 numbers 1-2-3 / 4-5-6 = Rev.8 numbers 2-4-6 / 1-3-5. The land drawing is
  unchanged. The corner terminals became 0.25 mm high (0.35 before). Our lands and nets follow Rev.4's numbers and stay physically right.
  Pictures: `datasheets/d1-pages/` (local, not in git).
- **D2 to D5:** onsemi Rev.9, other bytes than the hash on file: values to compare in phase 6.
- **U8:** Bosch gives 3 and 6 reflow passes, 25 and 50 um standoff in different documents: read both in phase 6.
- **U12:** VEML application note names VDD pin 4, the datasheet pin 6: check against our nets in phase 6.
- **Stock with negative presale quantity:** U1 (27, -3685), SW1/SW2 (210, -675). What the field means is not documented; recheck at order.
- **Panel:** two "Rev 1.0" specifications differ in storage temperature and 24 h refresh advice.

## Closed in phase 6

- **D2 to D5:** the current sheet is Rev. 9 (Oct 2024), read here: see the values below; both the circuit and the BOM reviewer judged the parts on this revision.
- **U8:** the two Bosch figures measure different things: at least 25 µm of solder height (datasheet p. 71) and at least 50 µm between body and board (handling sheet p. 15). The order's
  remark asks for both; the calculated joint is 42 to 50 µm of solder plus copper. One reflow pass is planned, so 3 or 6 allowed passes make no difference.
- **U12:** the datasheet's pin table and drawing and the application note's own figure 2 agree on VDD = pin 6, GND = pins 1 and 4. The sentence "VDD (pin 4)" in the note is its error. Our nets follow the
  datasheet; three reviewers read the pinout independently.
- **Panel:** the two specifications differ in storage temperature and in the advice to refresh every 24 h: no effect on the board or the order. The stricter reading belongs to use.
- **Negative presale quantity:** unexplained; the order-day stock check covers it.
