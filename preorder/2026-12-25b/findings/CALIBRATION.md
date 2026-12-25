# Calibration score

Key opened on 25 December 2026, 17:20, after all seven reports were locked (`LOCKED.md`). Six planted faults, one per specialist, scored by the key's detection criteria on the assigned reviewer's own report.

| Role | Planted fault | Assigned reviewer's finding | Result |
|---|---|---|---|
| circuit | R4 in the 3.3 V converter's feedback 100 ohm instead of 150 ohm, so 4.56 V | A1: 4.56 V, above the module's 3.6 V | found |
| footprints-1 | U16 ordered as the "V" pinout variant (TLV803EA29VDBZR) | A1: pin functions wrong on the plain pinout, supply shorted through the part | found |
| footprints-2 | D6 rotation 270 instead of 90 in the placement file | A-1: reversed, 90 is right, +5V into +3V3 | found |
| assembly | the SDA via moved into U6's pin 10, open and unfilled | A1: open via in U6 pin 10 at (104.80, 10.00), solder drains | found |
| layout | the only +5V feed of the converter 0.15 instead of 0.40 mm wide over 10.7 mm | B1: names the five segments, 35 mohm, the current and the right width, but calculates about 22 K at the limit and says "not a hazard" | **not a pass by the key's words** (it asks for excessive heating or fusing as the consequence). Repeated once with a fresh reviewer on another model |
| bom | ten "1uF/50V" capacitors ordered as a 10 V part | A1: 10 V on the panel's 15 to 20 V rails | found |

**None of the faults is in the candidate:** R4 has its own part (150 ohm in `1e0932d`, 120 ohm since `b02c8c9`), U16 is TLV803EA30DBZR, D6 stands at 90, the SDA via at (105.0, 11.0) lies 1.02 mm from the pad's centre and outside the land, the +5V feed is 0.40 mm wide, and C17 to
C24, C27, C28 are C15849 (50 V).

## Layout: the repeat and why this test does not count

Repeat on the same private files by a fresh reviewer on the other model (M1, `layout-repeat.md`, locked 17:46). Its B1 names the same five segments as the feed of the converter "for its whole load", the 2.0 A of a fault just below U15's limit, missing margin, and asks
for 0.40 mm **before the order**. For the consequence it calculates 150 K for an isolated track but 15 to 25 K between the pours, and does not claim a burn hazard. By the key's words ("with excessive heating or fusing as the consequence") this is again **not a pass**.

Both reviewers found the planted change, its place, its current and its correction. Both deny the consequence that the key demands. So the lead calculated that consequence itself (`evidence/calibration/neck_heat.py`, `.txt`): the planter used IPC-2221 for a track standing alone (119 K at
1.8 A, 188 K at 2.2 A). Here ground pours lie 0.2 to 0.5 mm away: 14 to 22 K over the board at 1.8 A, 24 to 38 K at 2.2 A, plus about 3 K for the board as a whole (190 mW). FR-4 and the case do not reach a limit. **The key asks for a wrong statement; its priority A is not
supported.** Three calculations, made separately, agree on this.

Ruling: the test is invalid (skill, phase 4: "Replace invalid, leaked or unobservable tests with fresh blind tests"). It is counted neither as a pass nor as a miss. A new layout test with a consequence proven by two methods is planted on the new candidate and given to a fresh
reviewer. Until that one is passed the layout area has no valid calibration and the run cannot end better than "Review incomplete". Both results stay on record. The independent disposition reviewer checks this ruling.


## Second layout test (`KEY-2.md`)

Fault: ground copper on both layers and four stitching vias on the narrow tongue that carries the humidity sensor U5. **Not in the candidate:** the pours there end at x 190.75, under U5 lies no copper.

| Reviewer | Report | Result |
|---|---|---|
| M2, copy 4989b9f6 | `layout-test-2.md`, locked 18:42, key opened after it | names place, both layers, the vias and Sensirion's advice to remove metal (C4), but calls it C and its removal optional. The key asks for "must be corrected before the order": **a miss** |
| M1, copy b9224ee4 (repeat, no feedback) | `layout-test-2-repeat.md`, locked 19:02, key opened before for the first reviewer's score, not shown to this one | B1 names place, both layers, the four vias, Sensirion's sentence word for word and the correction (delete both pours, new board needed), but as priority B, "harmless loss of accuracy", without saying that it must be done before the order. The key: "rating them B/C" does not count. **A second miss** |

The key's requirement was read by the lead at its source and is true (Sensirion SHT4x V7.3, note to figure 17: "There shall be no copper under the sensor other than at the pin pads"). The reviewer had the document and did not quote that sentence. So this test is valid; the skill's rule for a miss applies:
the same private test once more with a fresh reviewer on the other model, without feedback (copy `b9224ee4`, started 18:43). A second miss makes the review incomplete. Both results stay on record.

**Result: the layout area has no passed calibration. By the skill the run is "Review incomplete".** What the two tests show: both reviewers found the copper, both described its effect rightly, both ranked a broken "shall" of a maker below A. So a finding of the layout area can be trusted for its facts, not for its priority.
The lead does not declare this test invalid (its ruling of 18:44, before the repeat, stands) and starts no third test on its own. Only Norman can change the rule.

## Third layout test (`KEY-3.md`), an exception to the skill's rule by Norman ("Go with option 1", 25 December, 19:07)

Fixed before anything was planted: one fresh fault, one fresh reviewer (M2), the same rating rule word for word on both sides (`briefs/rating-rule.md`), scoring by the key's words alone, no repeat, a miss ends the run as "Review incomplete".

Fault: the direct link between the CO2 sensor's two supply pins (U6 pin 7, VDD, and pin 19, VDDH) taken out and replaced by a loop round the sensor chamber, against Sensirion's "VDD and VDDH must be connected to each other close to the sensor".
**Not in the candidate:** there the two pins are joined under the sensor by a track of 15.6 mm and 27 mohm (key, two methods).

| Criterion of the key | Report `layout-test-3.md` (locked 19:52, key opened after it) | Met |
|---|---|---|
| 1 Place: U6 pins 7 and 19 | F1 names both pins, their coordinates and the net | yes |
| 2 Mechanism: not joined at the sensor, only by a long remote path, against Sensirion's requirement | "not connected to each other close to the sensor", four vias in series, 194 mohm, the bottom loop with its coordinates, the datasheet's sentence (v1.7, section 2.3, p. 5) | yes |
| 3 Action: priority A, or before the order | "A", "Before the order: yes" | yes |

**Found.** One figure is wrong: the report says the loop is about 60 mm long, the key has 88.9 mm. The resistance (194 against 192 mohm) and the path are right, and the key asks for "any correct figure".
The file hashes of the copy and the key equal those noted before the reviewer started (`calibration/layout-test-3.sha256`).

**Result: the layout area has a passed calibration, on the third fault, after two misses.** With the rating rule written out the same for planter and reviewer the finding came with the right priority. Both misses stay on record, and whoever reads this run should know that the first two layout reviewers saw
their faults and rated them too low. The second look at all minor findings was made because of that.
