**More of the authors' reasoning** (from sections that you do not have):

- F285: Bosch BMP581 DS004-13 section 8.4.2 and its handling instructions. One author takes half the paste volume as metal and the mean of the board's and the part's wettable areas. A calculation of 19 December
  gave 37 um with the stubs, others 31 to 53 um. The order remark already names "at least 25 um solder height and 50 um sensor-to-PCB clearance". Consequence named: a pressure offset or drift, no dead sensor.
- F302, model: five coupled lines (SCL, SDA, WS, SD, SCK) with 0.2 mm tracks and 0.2 mm gaps on the back, 65 mm coupled and 15 mm uncoupled at each end, about 95 mm in all, lossless, L and C from a two-dimensional field
  solver, a ground pour on the front only. Aggressor: SDA from 3.3 V to 0 through 25 ohm at the module's end, a linear ramp of 1.5 ns. Loads: 25 pF of all sensors lumped at the far end of SDA, 2.2 kohm pull-up there, 3 pF at
  the module, 5 pF (2 to 8 pF) at the microphone's WS, which is driven low through 60 + 100 ohm at the module's end. No protection diodes in the model. Results: WS at the microphone -0.44 to -0.51 V for about 1 ns
  (-0.30 V with a fall of 5 ns, -0.12 V with 10 ns), SDA at the sensors about -1.2 V. The drive resistance of 25 ohm and the fall time of 1.5 ns are assumptions, Espressif publishes neither for the default strength.
  Four of the sensors on this bus ran on revision 1.0 of this device from the same module type at default strength; its lines were shorter.
- F303, model: one lumped thermal resistance from board to room 15 to 20 K/W and from inside air to room 10 to 13 K/W (natural convection 5 to 8 W/m2K, PETG 0.2 W/mK). Heat without a radar 0.17 to 0.40 W, LD2412 0.45 W
  typical (90 mA at 5 V, a secondary source), up to 1.0 W if its "more than 200 mA" supply rating were drawn all the time. Rise with the LD2412 6 to 18 K. The project's bring-up plan has a supervised day in the closed case at
  the place of use, with the chip at most 15 K above a room of up to 35 degC.
