# U15 (TPS259474L): does it switch off and stay off when ILM is driven from outside?

Asked by Norman on 25 December 2026. Files: `TPS259474LRPWR/tps25947.pdf` (SLVSFC9C), `U15-family/` (TI, fetched 25 December; SHA-256: slvuc01 9b23d531..., tps25946 8a0de831...,
tps25948 7259b8c6...). Sister sheets read and not kept: TPS2597 (SLVSGG5D), TPS25981, TPS25982, TPS25983, TPS25984, TPS25985, TPS2595, TPS2596, TPS25961.

| Finding | Source | Meaning |
|---|---|---|
| ILM is the input of the 1x comparator (OC). OC switches the 1.8 uA sink at ITIMER; at 1.06 V ITIMER_EXPIRED sets the fault latch; the latch takes the enable away. Reset only by EN below 0.74 V, IN below 2.42 V or RETRY; RETRY "not applicable to latch-off variants (TPS259474L)" | SLVSFC9C fig. 7-3, p. 25 | Whatever raises ILM starts the latched path |
| Five test points: 6.65 kohm 0.500 A, 3.32 kohm 1.007 A, 1.65 kohm 2.028 A, 750 ohm 4.452 A, 549 ohm 6.068 A. Times 182 uA/A and the resistor: 0.605, 0.608, 0.609, 0.608, 0.606 V | SLVSFC9C p. 9, calculated | The trip is one fixed voltage at the pin, not a current |
| ILM pin open: breaker threshold 0.1 A at most | SLVSFC9C p. 9 | A pin voltage alone trips it, far below the set current |
| Note 1 of the circuit breaker variants: open ILM "results in the part breaking the circuit". The same note for the current limit variants: "entering current limit" | SLVSFC9C p. 30; TPS2597 p. 25; TPS25981 p. 22 | In our variant the open pin ends in the breaker, and the breaker latches |
| Table 7-3, "ILM pin open (steady state)": shutdown, latched N, FLT L after tITIMER. The TPS25946, which exists only with active current limit, has the same row. The FLT pin exists only on the TPS259470x (footnote 1). The current limit variants' "persistent overcurrent" row reads N, L, tITIMER too | SLVSFC9C p. 38; SLVSGA8B pp. 3, 25 | The row that raised the doubt describes the current limit variants. TI does not say so in a footnote: a reading, not a statement |
| TPS25948: open ILM means "entering current limit or performing a fast-trip" | TPS25948 p. 27, table p. 33 | An open pin can pass the 2x threshold too. The fast trip does not latch: ILM must stay between 1x and 2x, as it does with 4.7 kohm |
| TI's own breaker test: overload above the limit, device passes it for the ITIMER period "and then switches OFF" | SLVUC01 p. 14, fig. 5-3 | Measured by TI, but with real current |
| Newer family (TPS25984, TPS25985): the reference pin IREF may be driven from outside | their sheets, "IREF" | Not our chip; TI has no such sentence for ILM |

**Known from search extracts only** (TI's forum refuses automated readers with 403; nothing rests on it): E2E 1025125, a user's test of the TPS25947L: latch by ITIMER confirmed, latch after a fast trip not
confirmed, latch after overheating confirmed. E2E 1360529: a DAC through a resistor into ILM of this family; above the internal reference the part limits "or performs a circuit breaker action". E2E 508903: changing the
limit resistor of a TPS25942A in operation is no problem.
An open design with this chip (hatlabs HALSPA, GitHub pull request 23) computes the same 0.61 V and warns that an ohmmeter at ILM can trip the breaker; it gives no measurement.
TI's PSpice model is encrypted and runs only in PSpice (17.2 or later); not installed, not run.

**Result.** Switch-off and latch follow from TI's diagram, limits and text for this variant; the one contrary row fits the other variants. Not found: any statement or measurement of an ILM pin driven by a processor.
The bench test on the first board stays as a confirmation.
