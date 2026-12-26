# Lead's own notes, 24 December 2026

## D6 in a hot start (second calculation, made without the project's script)

- Path: D6 lies between +3V3 (anode, pad 2) and +5V (cathode, pad 1). With the module in reset the converter cannot take current out of +3V3, so D6's
  reverse current must flow into the loads that remain: R3 + R4 = 620 ohm (feedback divider) and R6 = 10 kohm (pull-up of EN, held low through R53).
- Load at 3.60 V (module's absolute maximum, ESP32-C6-WROOM-1 datasheet table 6-1): 3.60 / 620 + 3.6 / 10,330 = 5.81 + 0.35 = 6.2 mA.
- PMEG3020EP figure 5 (typical) at 1.5 V reverse: about 0.09 mA at 25 degC, 5.5 mA at 85 degC, 47 mA at 125 degC.
- Junction temperature at which the leak equals the load: about 87 degC typical. With three times the typical leak (the maker's 25 degC spread at 30 V is 1 mA typical,
  3 mA maximum) about 69 degC, five times 62 degC, ten times 53 degC. The project's 86 / 67 / 59 / 49 degC are the same within reading error and on the safe side.
- The maker's tested spread supports three times, so 67 degC is the figure to judge by. Higher factors have no source.
- The rail's capacitors do not help: 6 mA more than the load would lift about 50 uF by 0.3 V within 3 ms, the hold lasts up to 270 ms.
- Not a shared cause at a cold start: both units are safe when they start at room temperature. Loss needs a restart while D6 is hot.

## Mask, holes, edges

See `../STATE.md`, phase 6 notes. U3 pin 2 and U1 pin 3 are defined by mask inside the ground pour, on purpose (`MASK_DEFINED`).

## Lands of D6

Lands 2.20 mm from the middle (measured 13.4 - 9.0 = 4.40 mm between centres). JLCPCB's drawing 1.96 mm. `check_fab.py` accepts exactly 0.240 mm each side, a shift or turn still fails.

## C49296963 (C42, C45, C46, C47): is it the crack-resistant type?

- TDK's product site refuses automatic requests (403), so its page was not opened, and no document held names "KT0A0S".
- Web search extracts of 24 December: TDK's characteristic sheet of the soft-termination part C2012X7R1H475K125AE gives the item description `C2012X7R1H475KT***S`;
  the distributor TTI lists C2012X7R1H475KT0A0S and ...KT000S as aliases of that part, termination "Flexible (Soft)". TDK sheets held at Farnell show the same pattern
  (C2012X7R2E223K125AE is C2012X7R2E223KT***S, soft).
- Supported by two sources that agree, not read in the original. If wrong, value, voltage and land are still right.
- The soft part's body is up to 2.45 mm long (ordinary 2.20).

## D1 against the current datasheet (DSE-0002657 Rev. 8)

Pin numbers changed between Rev. 4 (cited by `docs/research/rev-2.0-sources.csv`) and Rev. 8, positions did not. Page 8, top view: cathodes in the left
column, blue on top, red in the middle, green below. Our lands 1, 2, 3 (nets BK, RK, GK) lie exactly there, 4 to 6 (+3V3) are the anodes. Lands equal the recommended ones.

## JLCPCB drawings confirmed live today

C915089, C5366877, C3249999, C127481, C165948: equal to the stored ones (title, origin, pads, holes). The other 51 are the stored records.

## Reset line (C48 10 nF on EN, R53 330 ohm before U16 and SW1), own calculation

- U16 (TLV803EA30, SLVSES2J p. 6 and 8) holds its output low until 130 to 270 ms after the rail passes 3.02 to 3.19 V. The 50 us that Espressif wants between a stable supply and EN
  (module datasheet) are therefore met by U16, not by C48.
- EN rises to 0.75 x VDD in 101 to 171 us (nominal 134). EN held low: 0.13 V typical, 0.40 V with U16's full 0.3 V; the limit is 0.25 x 3.3 = 0.83 V.
- EN falls to 0.25 x VDD in 6 us (nominal) to 9 us (largest capacitor, weak U16), small against U16's own 30 to 50 us.
- Peak through U16 or the button 10.4 mA, above 5 mA for about 3 us. TI's absolute maximum is 20 mA; 5 mA is the recommended continuous figure. Energy 57 nJ per press. No fault.
- The project's `rev-2.0-reset.py` gives the same figures.

## Remarks on the locked circuit report (to be used in phase 7)

- A1 names R4 = 100 ohm. The candidate has 150 ohm with its own BOM line (C2693064), so 3.307 V. Compare with `clean/` and the key after unlocking.
- It reads U16's threshold as 3.00 V. TI's Table 12-1 (SLVSES2J p. 26) gives 30 = 3.08 V, so 3.018 to 3.142 V falling. Its margins to U16 are therefore 80 mV too large.
- B1 (source downgrade while flash is being erased, more than 60 ms) and C1 to C3 go into the list of findings.

## F256, chip select of the panel (24 December)

ESP-IDF v6.1.1 (installed on this computer, the version the firmware names), `components/esp_driver_spi/src/gpspi/spi_master.c` lines 555 to 560: a `cs_ena_posttrans` of 0 is raised to 1,
"set it to 1 since we do need at least one clock of hold time in most cases". `spi_ll.h` (ESP32-C6) writes it as clock cycles after the last clock. One cycle at 4 MHz is 250 ns, the panel asks for
65 ns. The reviewer had no driver source; its proposed line would change nothing.
