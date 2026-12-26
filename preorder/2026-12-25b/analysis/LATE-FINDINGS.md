# New points of the final reports (register as F519 ff. when all are locked)

| Source | Priority | Point | Proposed handling |
|---|---|---|---|
| redteam-3 B1 | B, order | "U4 end" stands nowhere in the Gerbers | Text round 1 |
| redteam-3 B2 | B, order | "holes max 0.4mm in" can be read as a hole size or inches | Text round 2 |
| redteam-3 B3, final-bom C2 | B, order | "no vacuum on it" at U11 | Text round 3 |
| redteam-3 C, final-assembly A1 | C, order | U6 and U4 missing in point 4 (F464); "do not shift J1" lost | Text round 4, 5 |
| lead | order | Nothing asks JLCPCB for the records the cold inspection needs | Text round 6 |
| final-bom B1, loss-assembly B1, final-bom B2 | B | Oven: no margin to 245 C (F411), and the module (U4) wants 60 to 90 s above 217 C (a recommendation) while U6 allows less than 60 s above 220 C: a common window of about 60 to 64 s. The message names only Sensirion's limits | Text round 7: ask for the set peak and the time above 217 C, name U4's wish, Sensirion's limits first |
| final-bom C1, C4 | C | Old MSL label of U6; U5 without a centre pad | Text round 8, 9 |
| loss-assembly 7-6 | C, bring-up | J5 has contacts on both sides: a ribbon put in with its contacts up connects with the pin order reversed and can destroy the panel. Step 9 of the bring-up does not name the side | One sentence in step 9 (rev-2.0.md line 169 has the fact) |
| final-assembly B4 | B, case | Window about 0.45 / 0.50 mm off (glass-to-film step left out) | Case list, before the first print; check by M2 |
| redteam-3 C | C | Case fins 0.32 instead of 0.35 mm at the corners | Record |
| final-layout | C/B | Ten pour fragments tied by one via each | Next revision |
| final-assembly C1 | C | F1's lands differ from Bourns' (gap 1.00 instead of 0.70 mm), harmless | Record |
| loss-assembly B2 | B | Tracks 0.70 / 0.90 mm inside the edge at the tabs: known (F415, page: cut, never snap) | Closed, existing (page "Supported rail removal"). A cut track shows in the microphone and radar steps of the bring-up; no extra continuity check needed |
| loss-assembly B3 | B | J1's pads 0.198 mm from JLCPCB's drawing: known (F412) | Existing |
| final-bom B3 | B, order day | Form must take a 34 mm wide board with rails added by JLCPCB | Existing: rails to 70 mm, as on revision 1.0; seen in the form on order day |
| final-bom B4, loss-assembly 8 | - | Divider of U2 below TI's 10 kohm: known, deliberate | Closed |
| final-bom B5 | - | Fuse F1 added to the maker's circuit: deliberate | Closed |
| final-circuit F1 | A there, B here | U15's limit above a 1.5 A source: the same as F517, decided by Norman on 25 December. The reviewer proposes R42 3.0 kohm with R22 4.7 kohm. Not in the reviewer's folder: the decision, and that this pair puts 1.29 V on the limit pin when IO2 is driven high, above the fast-trip level (about 1.21 V now, 2 x the limit level), so that the switch-off would cycle instead of latching (F446); least limit 0.95 A against a highest load of 0.9 A | No change. The report names the different ratings: A by the letter (second look, final circuit), B (verified-second-b, disposition review), TI's section 8 being "not part of the TI component specification" |
| final-circuit F2 | A there, firmware | = F401. Branch: sheds after three poor readings, looks again after a restricted start (2d1aa25) | Existing |
| final-circuit F3, F4, F5, F6, F7 | B, B, C, C, C | = F406, F402/F446, F407, divider (deliberate), suspend current (branch: "why the current from a sleeping computer's port stays as it is") | Existing |
| final-circuit 6 | - | Resistance across R42 as a check of the fitted value, 1.65 kohm | Existing: unpowered page; compare when the pages are read |
| final-footprints A1 | A, order | JLCPCB's 2.5 mm to the edge = F464. New: the written yes should come before paying; its own fallback is to leave the production file unconfirmed until then, which is the plan (the order can be cancelled until production starts). Rev 1.0 was built with 13 such parts | Text round 4 |
| final-footprints B1 | B | = F411 and the points above; new: the buttons (SW1, SW2) allow at most 40 s above 230 C (Alps KRT-701 p. 4). Fourth reviewer who asks for lower limits too | Text round 7: one line with the common window |
| final-footprints B2, B4, B5, B7, B8 | B | = F413/F430, F414 (P3 reading TP1 to TP32 is in the unpowered page), F415, F433, accepted ribbon risk | Existing; U13, U14 with U15 in point 8 |
| final-footprints B3 | B | Direction of D5 and D6 is told to nobody but by the placement file; a reversed D6 puts 5 V on the 3.3 V rail | Existing: unpowered page looks at both bands. New: one line in the message |
| final-footprints B6 | B, case | U8 = F512. New: four open slits above U6 and one above U5, Sensirion recommends no direct sunlight | Case list, before the first print |
| final-footprints C1 | C | JLCPCB: no vapour phase, no extra flux; U11 at most 7.8 N (AN-1068, 800 g) satisfies both sheets. Owner: no alcohol or cleaner near the sensors (U6: "in most cases, irreversibly"), U6 below 200 C when soldering at J6 or J1, ESD strap, glue cured first | Text round 7; owner's lines into the bring-up page if Norman agrees |
| final-footprints C2, C3 | C | Capacitor lands a little longer than Samsung's table; 98 parts carry KiCad's library names with other lands ("update from library" would undo them) | C2 record, C3 next revision |
| final-footprints 8 | - | Notes: U11 marked end of life on the maker's page (search extract only); PETG not on Sensirion's list (F514); foot of the frame 0.25 mm from R30's pads (plastic) | Record; U11 to look up before a later batch |
| loss-operation 1 | A, order | = F464 | Text round 4, stop paragraph of `ordering.md` |
| loss-operation 2 | A by the letter | = F517; reviewer: record the decision, no file change | Decided by Norman, recorded |
| loss-operation 3 | A by the letter | = F449; reviewer: record, no useful change exists | Existing |
| loss-operation 4 | B | = F411; one sentence with the common window | Text round 7 |
| loss-operation 5 | B | = F446; new proposal R22 6.8 kohm (C25917) | Not changed, see DISPOSITIONS.md; new bench check: IO2's pad to the 3.3 V pad through 100 ohm, without load and at about 1.7 A |
| loss-operation 6 | C | Board plus rails below 70 mm | Text round 3 |
| loss-operation 7 | C | X-ray of U15, MSL on JLCPCB's pages, stencil among the points to confirm, U11's pick-up | Text round 1, 5, 7, 8 |

All points are registered as F519 to F535 in `findings/FINDINGS.md`.

## The fresh reader of the order texts (`findings/text-reader.md`, 23:49)

0 A, 6 B, 8 C. "No sentence of the remarks or the message is wrong about the board. Every number measured on the board agrees within 0.05 mm."

| Point | Cause | Result |
|---|---|---|
| B1, C4 | F538 | Corrected |
| B2 | F539 | Corrected |
| B3 | F540 | Corrected |
| B4 | F542 | Closed, equal volume |
| B5 | F541 | Corrected in the message; no stop |
| B6 | F415 | Covered: "Supported rail removal" in `ordering.md`; the extract the reader had leaves it out. No separate continuity check: the sound test of step 8 shows a cut clock line |
| C1 | - | Covered: `ordering.md`, "Mark on PCB ... unique string removed" |
| C2 | F464 | Not added: these parts stand at the long edges, which get rails; JLCPCB's 2.5 mm are for edges without one, and the remark says "Parts near edges/slots intended" |
| C3 | F543 | Corrected |
| C5, C8 (attribution, stop rule) | F544 | Corrected |
| C6 | F521 | Source exists: 800 g in InvenSense's AN-1068 |
| C7 | F545 | Rejected |
| C8 (D6's mark) | F546 | Next revision |
