# Findings of the lead's own pass (24 December 2026)

### L1. Leakage of D6 during a restart while the board is hot can lift +3V3 above the module's absolute maximum

- **Anchor.** D6 PMEG3020EP,115: anode on +3V3, cathode on +5V. U4 (ESP32-C6-WROOM-1) on +3V3. U16 (TLV803EA30DBZR) holds the module in reset for 130 to 270 ms after the rail has passed its threshold.
- **Case.** The unit was running and is warm. The supply is cut and comes back, or a reset occurs, so the module is held in reset while +5V is present. The module, the panel and the switched loads take
  almost no current then. D6's reverse current (cathode +5V, anode +3V3) flows into +3V3. The loads that remain are R3 + R4 = 620 ohm and R6 = 10 kohm (held low through R53 = 330 ohm).
- **Calculation.** Load at 3.60 V: 3.60 / 620 + 3.60 / 10,330 = 5.81 + 0.35 = 6.2 mA. Reverse current of D6 at 1.5 V, typical, from Nexperia's figure 5: about 0.09 mA at 25 degC, 5.5 mA at 85 degC,
  47 mA at 125 degC. The leak equals the load at about 87 degC junction temperature for a typical part, at about 67 to 69 degC with three times the typical leak (Nexperia's table: 1 mA typical and 3 mA
  maximum at 30 V and 25 degC). Above that temperature +3V3 rises. 6 mA more than the load lifts about 50 uF by 0.3 V within 3 ms.
- **Assumption to test.** U2 (TPS62932) is taken not to draw current out of its output when +3V3 stands above its set point: in light load it is taken to turn its low-side switch off at zero current. If it sinks
  current instead, the rise does not happen. TI's datasheet (light-load operation, soft start into a precharged output) should settle this.
- **Limit.** Module supply 3.6 V absolute maximum (ESP32-C6-WROOM-1 datasheet table 6-1). The panel controller stands higher voltages.
- **Consequence.** Possible loss of the module and perhaps of the display on that unit, not a hazard. Both units have the same part. A cold start is not affected.
- **What is asked.** Is the mechanism real? What junction temperature does D6 reach in this case at 25 degC and 35 degC room temperature? How large is the overvoltage and what bounds it? Which smallest measure
  avoids it for two supervised prototypes, and would a change of the board or a part bring new risks (D6's purpose is to discharge +3V3 when the input collapses)?
- **Priority B.** Smallest measure proposed: a rule for use, let a closed unit cool down with the plug out before it is switched on again.

### L2. The input switch may need up to 4.47 V at the connector to switch on

- **Anchor.** U15 TPS259474LRPWR pin 1 (EN/UVLO) at the divider R44 + R34 = 392 kohm over R35 = 150 kohm, all 0.1 %.
- **Calculation.** Threshold 1.183 / 1.20 / 1.223 V rising, leakage of +/-0.1 uA: switch-on at 4.22 to 4.47 V, switch-off at 3.84 to 4.08 V.
- **Case.** A 5 V source at its lower limit (4.75 V at the plug by USB), a long or thin cable and the drop in the connector. Before U15 switches on, the board draws almost nothing, so the cable drop is small then.
  A computer port with a weak supply or a cable with a high resistance can bring the voltage under load below the switch-off value, and the unit starts again and again.
- **Consequence.** The unit does not start or restarts on such a supply. Nothing is damaged.
- **Priority B.** Smallest check proposed: measure TP1 against TP4 with the intended charger and cable, idle and under load.
