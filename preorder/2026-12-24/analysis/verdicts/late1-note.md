**What F254 says is wrong** (its author's reasoning, from sections that you do not have). SSD = Solomon Systech SSD1680 data sheet Rev 0.14, SI = Vishay Si1308EDL doc 63399, MBR = onsemi
MBR0530T1. The controller regulates only VGH, and VGH is also its only feedback; there is no separate feedback pin. If D2 is open, or pin 21 of J5 has no contact, the controller never
sees VGH rise and keeps switching at full on-time for the whole refresh (about 3 s). With D2 open the inductor's energy goes through C26, D3 and D4 into VGL only; with pin 21 open it goes
into the board's VGH and VGL capacitors. The author expects the switch node, Q1 (30 V, no avalanche rating) and D2 to D4 (30 V) to go past 30 V and the panel's VGL pin past -20 V, with
under 1 W, too little current for the fuse F1 (hold 0.1 A) to trip reliably. The author calls this plausible, not proven, because the controller's behaviour is not documented.
The firmware refreshes the picture every 60 s by default.
