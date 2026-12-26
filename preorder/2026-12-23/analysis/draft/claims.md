## Decision audit

193 claims were taken from the project's decisions, pages and firmware (`findings/claims.md`), 122 of them critical. 13 batches answered neutral questions about them from makers' documents and the
files, without seeing the project's own answer. The lead then compared both (`findings/AUDIT.md`, one row per claim with its second method).

| Result | Critical | Other |
|---|---|---|
| Confirmed | 77 | 40 |
| Confirmed with a limit, a difference or as an accepted risk | 38 | 22 |
| One part refuted | 2 | 0 |
| Unproven | 5 | 6 |
| Not asked or not checked (preferences, absent features, an order choice) | 0 | 3 |

**Refuted parts.** C156: the PCB remark left tab zones open at the slot bridges, at C40 and in two gaps too short for a tab (F05, remark corrected). C188: after three ordinary refresh failures the LED
shows nothing (F99, firmware list).

**Critical claims that stay unproven.** None can be settled before parts exist or the order is placed.

| Claim | What is missing | Bound and disposition |
|---|---|---|
| C100: the display fuse F1 holds in every refresh | the panel's boost current is not published | Estimate below the hold current. Fuse test T5 on the prototype (F44) |
| C103: a lost sense contact at J5 cannot damage the board | the controller's limits are not published | About 0.94 A and 23 V, inside every part's rating; the panel may suffer. Condition before unattended use |
| C111: the face the radar's pins leave | no maker document shows it | Module bought separately and fitted by hand; compared with the silkscreen before soldering (bring-up step 10) |
| C180: JLCPCB follows the remarks | no published limit or promise | Checked in the placed order and on the production file, before production (F109) |
| C181: the closed case stays below 50 °C at the panel | needs the closed unit | Estimate about 45 °C in a 35 °C room; supervised day in the closed case (F104) |

Critical claims with no second method, each with its reason in the ledger: C069, C070, C078, C103, C107, C111, C114, C141, C180, C181, C188. C069 and C070 were recomputed by the lead.
