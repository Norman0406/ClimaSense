**More of the authors' reasoning** (from sections that you do not have):

- F281, first part: `{"display_refresh":true}` on the MQTT topic for the rails calls `request_full`, polled every second, one pending at a time; about one full refresh per 3.5 to 4.5 s,
  20 000 to 25 000 a day, so the rated 1 000 000 refreshes (GDEY0213B74 p. 25) would last about 40 to 50 days. Proposed: at most one forced refresh per 180 s. Second part: after the BUSY
  time-out `display.cpp` stops all display work until the next restart, without deep sleep (0x10) and without a reset pulse. If the controller hung in the middle of a waveform, VGH up to 20 V
  and VSH/VSL ±15 V could stay on. With sequence 0xF7 the controller switches its analog part off by itself at the end, so only a truly hung controller is concerned. Proposed: after a
  time-out pull RES# low for at least 10 ms, then try 0x10 0x01.
- F295: the clocks start when the rail is on, the bus is open and any known device answers; that proves the rail, not U11's own joint at pad 5. The author estimates (3.3 V - 0.6 V) /
  (100 ohm + about 50 ohm) = 18 mA for the first instant per clock pin and then the part's own current of 0.23 to 0.5 mA. ICS-43434 DS-000069 v1.2: Table 6 p. 8 (digital pins at most VDD + 0.3 V),
  p. 12 (clocks without supply "may affect long-term reliability"). The exposure repeats for about 10 s, then in recovery cycles, then about 1 s every 300 s. The author gives priority A by
  the rule "absolute maximum passed", conditional on the assembly fault, and calls the consequence contained. Proposed: no more retries after "missing" or "no signal", or stop if SD does not
  toggle within 10 ms; ask for a judgement of pad 5 in the X-ray.
- F296: on a restart of the processor the panel keeps its supply and R8 holds RES# high, so the controller finishes the picture alone; `start()` then resets it (10 ms low) without looking at
  BUSY. Panel sheet p. 9 note 5-4: do not interrupt the chip while BUSY is high. The author expects ghosting, healed by the next full refresh. Proposed: if BUSY is high, wait up to the
  full-refresh time-out before the reset.
- F297: each conditioning run ends after 8.5 to 9.5 s. It starts again after every switching-on of the rail (off time 1 s), after every restart and at the 300 s retry of a missing sensor.
  SGP41 v1.0 p. 9 section 3.1 asks for conditioning after each restart and names 10 s as the most that must not be passed; it names no pause between runs. Proposed: a minimum interval of,
  for example, 60 s and a cap per day, or no conditioning after a very short off time.
