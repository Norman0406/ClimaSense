#!/usr/bin/env python3
"""Generate the ClimaSense revision 2.0 schematic.

Writes, relative to hardware/:
    lib/climasense.kicad_sym   project symbols (ESP32-C6-WROOM-1, SGP41, BMP581, ...)
    climasense.kicad_sch       the schematic
    climasense.kicad_pro       minimal project file (only if missing)
    sym-lib-table              project library table
    build/expected_netlist.json  nets as drawn, for check_schematic.py

This script bootstraps the design. Once PCB layout has started, the
.kicad_sch file is the source of truth and this script must not be re-run
without care - it overwrites the schematic.

Usage:  python hardware/rev-2.0/tools/gen_schematic.py
        KICAD_SYMBOL_DIR can point at a non-default KiCad symbol directory.
"""

from __future__ import annotations

import copy
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kisch import Library, Schematic, box_symbol, find, first, write_symbol_lib  # noqa: E402

HW = Path(__file__).resolve().parent.parent
PROJECT = "climasense"
KICAD_SYMBOL_DIR = os.environ.get("KICAD_SYMBOL_DIR", r"C:\Program Files\KiCad\10.0\share\kicad\symbols")
KICAD_CLI = os.environ.get("KICAD_CLI") or shutil.which("kicad-cli") or r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"

# Passive footprints and JLCPCB part numbers (verified against the JLCPCB
# parts library on 2026-11-19).
R0402 = "Resistor_SMD:R_0402_1005Metric"
R0603 = "Resistor_SMD:R_0603_1608Metric"
C0402 = "Capacitor_SMD:C_0402_1005Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
RES = {  # value -> (LCSC, MPN)
    "4.7R": ("C25121", "0402WGF470KTCE"),
    # the LED's green and blue, R10 / R11, and since the pre-order check of 2026-12-12 the microphone's
    # clock and word select, R29 / R30 (33 ohm, C25105, before): a basic part at JLCPCB
    # Input protection. Tight tolerance for UV and PG, see the input budget.
    "196k": ("C852585", "RT0402BRD07196KL"),
    "1R": ("C313850", "CRCW08051R00FKEAHP"),
    "150k": ("C852538", "RT0402BRD07150KL"),
    "43k": ("C8329", "0402WGF4302TCE"),
    "26.1k": ("C728557", "RT0402BRD0726K1L"),
    "33k": ("C25779", "0402WGF3302TCE"),
    "1.65k": ("C25869", "0402WGF1651TCE"),
    "383R": ("C852748", "RT0402BRD07383RL"),
    "120R": ("C852502", "RT0402BRD07120RL"),
    "100R": ("C25076", "0402WGF1000TCE"),
    "330R": ("C25104", "0402WGF3300TCE"),
    "750R": ("C25132", "0402WGF7500TCE"),
    "2.2k": ("C25879", "0402WGF2201TCE"),
    "4.7k": ("C25900", "0402WGF4701TCE"),
    "5.1k": ("C25905", "0402WGF5101TCE"),
    "10k": ("C25744", "0402WGF1002TCE"),
    "15k": ("C25756", "0402WGF1502TCE"),
    "68k": ("C36871", "0402WGF6802TCE"),
    "100k": ("C25741", "0402WGF1003TCE"),
    # revision 2.0, display boost circuit (checked at LCSC on 2026-11-22, at JLCPCB on 2026-11-23)
    "2.2R": ("C2078808", "CRCW08052R20FKEAHP"),
    "1M": ("C26083", "0402WGF1004TCE"),
    # the protection switch's enable pull-up, the value TI draws (checked at JLCPCB on 2026-12-06:
    # a preferred extended part, 1.8 million in stock)
    "300k": ("C25774", "0402WGF3003TCE"),
    # the protection switch's current limit, R23, for the budget of 1.2 A (2026-12-09, the radar;
    # checked at LCSC on 2026-12-09: an extended part, 260,800 in stock; +-1 %, +-100 ppm/K).
    # Until 2026-12-09 71.5k, C43534.
    "60.4k": ("C25911", "0402WGF6042TCE"),
    # the radar's 5 V switch's current limit, R28: 330k since the pre-order check of 2026-12-12 (238 to
    # 353 mA by TI's equation 1 with +-1 %, the middle between Hi-Link's "more than 200 mA" at the lowest
    # limit and the 0.4 A the budget of 1.2 A leaves the radar's branch at the highest; 374k, C25781,
    # gave 206 to 316 mA, 3 % over Hi-Link's figure). Checked at JLCPCB on 2026-12-12: an extended
    # part, 580,368 in stock; +-1 %, +-100 ppm/K; JLCPCB's drawing has the same lands as C25781's.
    "330k": ("C25778", "0402WGF3303TCE"),
    # the damping resistor of C36 on +5V, R31 (2026-12-13, Norman): Yageo PT0603, 0.5 ohm 1 %, 1/5 W
    # ("7W", twice the standard power; data sheet "Current sensor - low TCR, PT series", V.3 of
    # 2023-12-04), the board's one 0603 resistor. Checked at JLCPCB on 2026-12-13: an extended part,
    # 11,800 in stock.
    "0.5R": ("C858654", "PT0603FR-7W0R5L"),
    # Upper power-good divider resistor (R40). R3 now uses a precision 383 ohm part.
    "47k": ("C25792", "0402WGF4702TCE"),
}
RES_FOOTPRINT = {"0.5R": R0603, "1R": "Resistor_SMD:R_0805_2012Metric",
                 "2.2R": "Resistor_SMD:R_0805_2012Metric"}
C0603 = "Capacitor_SMD:C_0603_1608Metric"
CAP = {  # value -> (footprint, LCSC, MPN)
    "100nF": (C0402, "C1525", "CL05B104KO5NNNC"),
    # Since 2026-12-13 (the USB input like Espressif's DevKit, docs/research/usb-input-simple.md): +5V is
    # the connector's VBUS and rings at plug-in to 14 V by the model, above C1525's 16 V less margin:
    # the 100 nF on +5V (C34, C37) must stand more than 16 V. Since 2026-12-24 Samsung's 50 V X7R part
    # (until then the 25 V CL05B104KA5NNNC, C155422, an extended part), and the 10 nF parts, the buck
    # converter's soft start C39 (TI asks 6.8 nF at least; 10 nF gives about 1 ms) and U15's slew
    # capacitor C43, its 50 V X7R sister (until then the 25 V CL05B103KA5NNNC, C318576, extended). Both
    # are basic parts at JLCPCB, so two loading fees less per order (checked on 2026-12-24: 20.3 and
    # 4.1 million in stock). Samsung's product pages of 2026-12-24 give both 1.00 x 0.50 x 0.50 mm, each
    # +-0.05: the size, height and lands of the parts they replace.
    "100nF/50V": (C0402, "C307331", "CL05B104KB54PNC"),
    "10nF/50V": (C0402, "C15195", "CL05B103KB5NNNC"),
    "1nF/50V": (C0402, "C1523", "0402B102K500NT"),
    "1uF": (C0402, "C52923", "CL05A105KA5NQNC"),
    "2.2uF": (C0402, "C12530", "CL05A225MQ5NSNC"),
    # (Samsung lists this 22 uF part as not recommended for new designs and names CL21A226MAYNNNE,
    # C602037, as its replacement: same value, 25 V, X5R, 0805. Not changed (2026-11-25, Norman):
    # this one is a basic part at JLCPCB with 4.5 million in stock, the replacement an extended
    # part, which costs a loading fee per order. Swap when JLCPCB's stock of this one runs down.)
    "22uF": (C0805, "C45783", "CL21A226MAQNNNE"),
    # Display supply (revision 2.0). The panel's driving voltages reach about +/-20 V, and
    # Good Display asks for 0603/0805, X5R/X7R, >= 25 V: a 0402 part keeps too little of its
    # capacitance at that voltage. LCSC numbers checked at LCSC on 2026-11-22; the 1 uF part is
    # rated 50 V (the 25 V version was not found there).
    # The same part is the input capacitor of the two linear regulators (C3, C15; 2026-11-24):
    # the 0402 1 uF keeps 0.55 uF at 5 V, 0.50 uF at the low end of its tolerance, and the
    # TLV755P wants more than 0.47 uF at its pin. This one keeps 0.66 uF at 5 V.
    "1uF/50V": (C0603, "C15849", "CL10A105KB8NNNC"),
    "4.7uF/25V": (C0805, "C1779", "CL21A475KAQNNNE"),
    # Since 2026-12-08 (second pre-order check, Norman: "all recommended"), same footprints:
    # - the two linear regulators' input capacitors C3 and C15 are 10 uF, 25 V, X5R, 0603: in the
    #   model of a cable's bounce at plug-in (the switch's input capacitor, the cable's inductance)
    #   +5V then peaks at 5.6 to 5.9 V, under the TLV755P's 6.0 V maximum (with 1 uF up to 6.8 V);
    #   the TPS25200's own soft start keeps the larger 5 V capacitance within USB's inrush rule;
    # - the charge pump's capacitor C26 is the 50 V version of the 4.7 uF: the same capacitance left at
    #   20.5 V, at 41 % of its rating instead of 82 %.
    # VCOM's capacitor C24 was 2.2 uF from 2026-12-08 to 2026-12-22 and is 1 uF again, as Good
    # Display's reference circuit draws it (docs/decisions.md, 2026-12-22).
    "10uF/25V": (C0603, "C96446", "CL10A106MA8NRNC"),
    "4.7uF/50V": (C0805, "C98192", "CL21A475KBQNNNE"),
    # The two series pairs ahead of the breaker, C42/C46 and C45/C47 (2026-12-24, F59): meant to be TDK's
    # crack-resistant type, 4.7 uF 50 V X7R 0805, a conductive resin layer in each termination that takes
    # up board flexure. Both parts of a pair lie along the board, so one bend loads both, and with both
    # cracked only the USB source limits the short. Proven: TDK's catalogue number C2012X7R1H475K125AE is
    # soft termination (TDK, "Commercial grade, soft termination, C series", February 2023; none in stock at
    # JLCPCB). NOT proven: that the order number below is the same part. Search extracts of TDK's product
    # page ("Item Description C2012X7R1H475KT***S") and of two distributors say so, the pages themselves
    # were refused, and the PDF at JLCPCB's record is TDK's general series. If it is a normal part, it is
    # as good as the one before and only this benefit is missing. An extended part, 3,998 in stock at
    # JLCPCB on 2026-12-24. The soft type's body is up to 2.45 x 1.50 x 1.50 mm.
    ("4.7uF/50V", "soft"): (C0805, "C49296963", "C2012X7R1H475KT0A0S"),
}


# --------------------------------------------------------------------------
# Project symbol library
# --------------------------------------------------------------------------
def project_symbols(lib: Library) -> list[list]:
    io, pwr, pas = "bidirectional", "power_in", "passive"

    esp = box_symbol(
        "ESP32-C6-WROOM-1", "U", width=30.48, vpad=2,
        left=[("3", "EN", "input"), None,
              ("15", "IO9/BOOT", io), ("10", "IO8", io), ("23", "IO15", io), None,
              ("13", "IO12/USB_D-", io), ("14", "IO13/USB_D+", io), None,
              ("25", "TXD0/IO16", io), ("24", "RXD0/IO17", io), None,
              ("4", "IO4/MTMS", io), ("5", "IO5/MTDI", io),
              ("6", "IO6/LP_SDA", io), ("7", "IO7/LP_SCL", io)],
        right=[("8", "IO0", io), ("9", "IO1", io), ("27", "IO2", io), ("26", "IO3", io), None,
               ("11", "IO10", io), ("12", "IO11", io), None,
               ("16", "IO18", io), ("17", "IO19", io), ("18", "IO20", io),
               ("19", "IO21", io), ("20", "IO22", io), ("21", "IO23", io), None,
               ("22", "NC", "no_connect")],
        top=[("2", "3V3", pwr)],
        bottom=[("1", "GND", pwr), ("28", "GND", pwr), ("29", "EPAD", pwr)],
        footprint="climasense:ESP32-C6-WROOM-1",
        datasheet="https://documentation.espressif.com/esp32-c6-wroom-1_wroom-1u_datasheet_en.pdf",
        description="ESP32-C6 module, Wi-Fi 6 (2.4 GHz), Bluetooth 5 LE, 802.15.4, PCB antenna",
        keywords="ESP32 C6 RISC-V WiFi BLE Thread Zigbee module",
    )

    sgp41 = box_symbol(
        "SGP41", "U", width=20.32, vpad=1,
        left=[("3", "SDA", io), None, ("6", "SCL", "input")],
        top=[("1", "VDD", pwr), None, ("5", "VDDH", pwr)],
        bottom=[("2", "VSS", pwr), ("4", "NA", pas), ("7", "EP", pas)],
        footprint="climasense:Sensirion_DFN-6-1EP_2.44x2.44mm_P0.8mm_EP1.25x1.7mm",
        datasheet="https://sensirion.com/media/documents/5FE8673C/61E96F50/Sensirion_Gas_Sensors_Datasheet_SGP41.pdf",
        description="VOC and NOx sensor, I2C (0x59), 1.7-3.6 V, DFN-6 2.44x2.44 mm",
        keywords="Sensirion gas VOC NOx air quality",
    )

    bmp581 = box_symbol(
        "BMP581", "U", width=25.4, vpad=1,
        left=[("4", "SDI/SDA", io), ("2", "SCK/SCL", "input"), None, None, None],
        # INT is "passive", not "output": tied to ground since 2026-12-07, and ERC refuses an output on a power net
        right=[("7", "INT", "passive"), None, None, ("6", "CSB", "input"), ("5", "SDO/ADDR", "input")],
        top=[("10", "VDD", pwr), None, ("1", "VDDIO", pwr)],
        bottom=[("3", "VSS", pwr), ("8", "VSS", pwr), ("9", "VSS", pwr)],
        footprint="climasense:Bosch_LGA-10_2x2mm_P0.5mm_BMP581",
        datasheet="https://www.bosch-sensortec.com/products/environmental-sensors/pressure-sensors/bmp581/",
        description="Barometric pressure sensor, I2C (0x46/0x47), 1.71-3.6 V, LGA-10 2x2 mm",
        keywords="Bosch pressure barometer",
    )

    # TI TPS25200 (KiCad has no symbol for it). Pin numbers and names from the datasheet
    # (SLVSCJ0F, July 2025), figure 4-1 and table 4-1. OUT is drawn passive: +5V carries a power
    # flag of its own.
    efuse = box_symbol(
        "TPS25200", "U", width=20.32, vpad=1,
        left=[("6", "IN", pwr), None, ("4", "EN", "input"), None],
        right=[("1", "OUT", pas), None, ("2", "ILIM", pas), ("3", "~{FAULT}", "open_collector")],
        bottom=[("5", "GND", pwr), ("7", "PAD", pwr)],
        footprint="climasense:TI_WSON-6-1EP_2x2mm_P0.65mm_EP1x1.6mm_DRV",
        datasheet="https://www.ti.com/lit/ds/symlink/tps25200.pdf",
        description="5 V eFuse: current limit set by a resistor, output clamp at 5.4 V, input to 20 V, WSON-6 2x2 mm",
        keywords="TI eFuse USB overvoltage overcurrent protection switch",
    )

    # TDK InvenSense ICS-43434 (KiCad has none). Pin numbers and names from the datasheet DS-000069
    # (rev 1.2), figure 3 and table 9: the ring round the sound port is pin 3, GND. (Revision 2.0,
    # 2026-12-06: docs/research/microphone-and-light-sensor.md.)
    mic = box_symbol(
        "ICS-43434", "U", width=20.32, vpad=1,
        left=[("4", "SCK", "input"), ("1", "WS", "input"), ("2", "L/R", "input")],
        right=[("6", "SD", "tri_state"), None, None],
        top=[("5", "VDD", pwr)],
        bottom=[("3", "GND", pwr)],
        footprint="climasense:TDK_InvenSense_LGA-6_3.5x2.65mm_ICS-43434",
        datasheet="https://invensense.tdk.com/download-pdf/ics-43434-datasheet/",
        description="Digital MEMS microphone, I2S, 24 bit, bottom port, 1.65-3.63 V, LGA 3.50x2.65 mm",
        keywords="TDK InvenSense microphone MEMS I2S bottom port",
    )

    # Vishay VEML6031X00 (KiCad has none). Pins from the datasheet 80007 (rev 1.4), page 12: pins 1
    # and 4 are ground (pin 4 is ADDR on the VEML6030), INT is open drain.
    als = box_symbol(
        "VEML6031X00", "U", width=20.32, vpad=1,
        left=[("2", "SDA", io), ("5", "SCL", "input"), None],
        right=[("3", "INT", "open_collector"), None, None],
        top=[("6", "VDD", pwr)],
        bottom=[("1", "GND", pwr), ("4", "GND", pwr)],
        footprint="climasense:Vishay_VEML6031X00_2.67x2.45mm",
        datasheet="https://www.vishay.com/docs/80007/veml6031x00.pdf",
        description="Ambient light sensor with IR channel, I2C (0x29), 2.5-3.6 V, 2.67x2.45 mm",
        keywords="Vishay ambient light sensor ALS IR lux",
    )

    # RGB LED with the Everlight 19-337 pin numbering (anode/cathode pairs 4/1, 5/2, 6/3)
    led = copy.deepcopy(lib.raw("Device", "LED_RGB"))
    led[1] = "LED_RGB_19-337"
    # the KiCad graphic labels its rows R, G, B from top to bottom
    rename = {(-5.08, 5.08): ("2", "RK"), (5.08, 5.08): ("5", "RA"),
              (-5.08, 0.0): ("3", "GK"), (5.08, 0.0): ("6", "GA"),
              (-5.08, -5.08): ("1", "BK"), (5.08, -5.08): ("4", "BA")}
    for unit in find(led, "symbol"):
        unit[1] = unit[1].replace("LED_RGB", "LED_RGB_19-337", 1)
        for pin in find(unit, "pin"):
            at = first(pin, "at")
            number, name = rename[(float(str(at[1])), float(str(at[2])))]
            first(pin, "number")[1] = number
            first(pin, "name")[1] = name
    for p in find(led, "property"):
        if p[1] == "Value":
            p[2] = "LED_RGB_19-337"
        if p[1] == "Footprint":
            p[2] = "climasense:LED_RGB_Everlight_19-337_1.6x1.6mm"
        if p[1] == "Description":
            p[2] = "RGB LED, six pins, separate anodes and cathodes, Everlight 19-337 pinout"

    # Hi-Link HLK-LD2412 or HLK-LD2410S (2026-12-09, Norman: one of the two fitted per board, by hand;
    # docs/research/radar-presence.md). One symbol and one footprint for both, since the two modules
    # lie on the same centre and their outlines overlap. Pins 1 to 7 the LD2412's (Hi-Link's manual
    # V1.01, figure 6 and table 1; Hi-Link numbers none: TX, RX, GND, 3V3 at one end, OUT, G, 5V at the
    # other), 8 to 12 the LD2410S's J2 (its manual V1.2, table 3-2: 3V3, GND, OT1 = TX, RX, OT2).
    radar = box_symbol(
        "HLK-LD2412_LD2410S", "J", width=25.4, vpad=0,
        left=[("1", "TX", "tri_state"), ("2", "RX", "input"), ("3", "GND", pwr), ("6", "G", pwr),
              ("4", "3V3", pas), ("7", "5V", pwr), ("5", "OUT", "output")],
        right=[("10", "S_OT1/TX", "tri_state"), ("11", "S_RX", "input"), ("9", "S_GND", pwr),
               ("8", "S_3V3", pwr), ("12", "S_OT2", "output"), None, None],
        footprint="climasense:HiLink_LD2412_LD2410S",
        datasheet="https://www.hlktech.net/index.php?id=1340",
        description="Radar presence module, one of two fitted by hand: HLK-LD2412 (pins 1-7) or HLK-LD2410S (pins 8-12)",
        keywords="Hi-Link radar presence 24 GHz",
    )

    # Power symbol for the switched sensor rail (until 2026-12-09 also +3V3_QWIIC, the Qwiic port's)
    rails = []
    for name, what in (("+3V3_SENS", "sensor rail"),):
        rail = copy.deepcopy(lib.raw("power", "+3V3"))
        rail[1] = name
        for unit in find(rail, "symbol"):
            unit[1] = unit[1].replace("+3V3", name, 1)
        for p in find(rail, "property"):
            if p[1] == "Value":
                p[2] = name
            if p[1] == "Description":
                p[2] = f'Power symbol creates a global label with name \\"{name}\\" ({what})'
        rails.append(rail)

    # TI SLVSFC9C Table 5-1, 474L circuit breaker variant with power good.
    breaker = box_symbol(
        "TPS259474L", "U", width=27.94, vpad=1,
        left=[("5","IN",pwr), None, ("1","EN/UVLO","input"), ("2","OVLO","input"),
              None, ("7","dVdt",pas)],
        right=[("6","OUT",pas), None, ("3","PG","open_collector"), ("4","PGTH","input"),
               ("9","ILM",pas), ("10","ITIMER",pas)],
        bottom=[("8","GND",pwr)],
        footprint="climasense:TI_RPW0010A",
        datasheet="https://www.ti.com/lit/ds/symlink/tps25947.pdf",
        description="USB input breaker with reverse current blocking, latch-off and power good",
        keywords="TI eFuse VQFN-HR")
    supervisor = box_symbol(
        "TLV803EA30", "U", width=15.24, vpad=1,
        top=[("3", "VDD", pwr)], right=[("2", "~{RESET}", "open_collector")],
        bottom=[("1", "GND", pwr)], footprint="climasense:TI_DBZ0003A_Reset",
        datasheet="https://www.ti.com/lit/ds/symlink/tlv803e.pdf",
        description="3.08 V open-drain reset supervisor, 200 ms nominal delay")
    return [esp, sgp41, bmp581, efuse, breaker, supervisor, mic, als, radar, led, *rails]


# --------------------------------------------------------------------------
# Schematic
# --------------------------------------------------------------------------
def build(lib: Library) -> Schematic:
    sch = Schematic(lib, PROJECT, "ClimaSense", "2.0", "2026-11-22", paper="A2")
    sch.power_libs["+3V3_SENS"] = "climasense:+3V3_SENS"
    sch.power_libs["+5V"] = "power:+5V"
    counters = {"R": 0, "C": 0}

    def res(value, x, y, horizontal=False):
        counters["R"] += 1
        lcsc, mpn = RES[value]
        footprint = RES_FOOTPRINT.get(value, R0402)
        if counters["R"] == 18:
            assert value == "1M"
            lcsc, mpn, footprint = "C105578", "RC0603FR-071ML", R0603
        if counters["R"] == 39:
            assert value == "10k"
            lcsc, mpn = "C190095", "RT0402BRD0710KL"
        kw = dict(ref_at=(-3.81, -2.54, "left"), value_at=(2.54, -2.54, "left")) if horizontal else \
            dict(ref_at=(2.54, -2.54, "left"), value_at=(2.54, 0, "left"))
        return sch.add("Device:R", f"R{counters['R']}", value, x, y, 90 if horizontal else 0,
                       footprint=footprint, fields={"LCSC": lcsc, "MPN": mpn}, **kw)

    def cap(value, x, y, *, package=None):
        counters["C"] += 1
        fp, lcsc, mpn = CAP[value if package is None else (value, package)]
        return sch.add("Device:C", f"C{counters['C']}", value, x, y, footprint=fp,
                       fields={"LCSC": lcsc, "MPN": mpn},
                       ref_at=(3.81, -1.27, "left"), value_at=(3.81, 1.27, "left"))

    def cap_between(value, x, y, top_net, bottom_net="GND"):
        """Vertical capacitor centred at x,y with power symbols on both pins."""
        c = cap(value, x, y)
        sch.power_at(*c.pos(1), top_net, (0, -1))
        sch.power_at(*c.pos(2), bottom_net, (0, 1))
        return c

    def pullup(value, x, y, rail, net):
        r = res(value, x, y)
        sch.power_at(*r.pos(1), rail, (0, -1))
        px, py = r.pos(2)
        sch.wire((px, py), (px, py + 2.54), (px + 2.54, py + 2.54))
        sch.label_at(px + 2.54, py + 2.54, net, 0)
        return r

    def title(x, y, text):
        sch.text(x, y, text, size=2.54, bold=True)

    # ======================================================================
    # USB-C input
    # ======================================================================
    title(20.32, 22.86, "USB-C INPUT")
    j1 = sch.add("Connector:USB_C_Receptacle_USB2.0_16P", "J1", "USB-C", 38.1, 53.34,
                 footprint="climasense:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
                 fields={"LCSC": "C165948", "MPN": "TYPE-C-31-M-12"})
    # Raw USB input. Both series pairs are ahead of the breaker.
    vb = j1.pos("A4")
    n_raw = (vb[0] + 5.08, vb[1])
    sch.wire(vb, n_raw)
    sch.label_at(*n_raw, "VBUS", 90)
    sch.flag_at(*n_raw)
    sch.label(j1, "A5", "CC1")
    sch.label(j1, "B5", "CC2")
    # D+ / D- appear on both rows of the connector; join each pair
    for a, b, net in (("A7", "B7", "USB_DN"), ("A6", "B6", "USB_DP")):
        pa, pb = j1.pos(a), j1.pos(b)
        sch.wire(pa, (pa[0] + 2.54, pa[1]))
        sch.wire(pb, (pb[0] + 2.54, pb[1]), (pa[0] + 2.54, pa[1]))
        sch.wire((pa[0] + 2.54, pa[1]), (pa[0] + 5.08, pa[1]))
        sch.junction(pa[0] + 2.54, pa[1])
        sch.label_at(pa[0] + 5.08, pa[1], net, 0)
    sch.nc(j1, "A8")
    sch.nc(j1, "B8")
    sch.power(j1, "A1", "GND")
    sch.power(j1, "SH", "GND")

    r_cc1 = res("5.1k", 76.2, 68.58)
    sch.label_at(*r_cc1.pos(1), "CC1", 0)
    sch.power_at(*r_cc1.pos(2), "GND", (0, 1))
    r_cc2 = res("5.1k", 91.44, 68.58)
    sch.label_at(*r_cc2.pos(1), "CC2", 0)
    sch.power_at(*r_cc2.pos(2), "GND", (0, 1))

    # TI TPD2E2U06 in SC70-3 (2026-12-13, with the USB input like Espressif's DevKit): two diodes from the
    # data lines to ground, no supply pin, breakdown 6.5 to 8.5 V, 1.5 pF (SLLSEG9C, 6.5). It replaces
    # ST's USBLC6-2SC6Y, whose supply pin sat on +5V (2026-12-08 to 2026-12-13), which was then
    # tied to raw VBUS and could ring above that part's 6 V.
    # Since 2026-12-24 its automotive version TPD2E2U06QDCKRQ1 (Norman): JLCPCB had run out of the
    # plain one (C1855726: 1,378 on 2026-12-13, 27 on 2026-12-23, 0 on 2026-12-24) and had 1,821 of this one,
    # also an extended part. TI's sheets (SLLSEJ9E against SLLSEG9C) give the same pins, the same package
    # drawing DCK0003A (4220745/F), 5.5 V, 1.5 pF, 12.4 V at 5 A, 5.5 A / 75 W and 25 / 30 kV. It is
    # moisture level 2 (one year out of the bag), the plain one level 1.
    u_esd = sch.add("Power_Protection:TPD2E2U06DCK", "U1", "TPD2E2U06QDCKRQ1", 109.22, 48.26,
                    fields={"LCSC": "C915089", "MPN": "TPD2E2U06QDCKRQ1"},
                    ref_at=(5.08, -7.62, "left"), value_at=(5.08, -5.08, "left"))
    sch.label(u_esd, "1", "USB_DN")
    sch.label(u_esd, "2", "USB_DP")
    sch.power(u_esd, "3", "GND")

    # power flags tell the rule check which nets are sources
    for x, net, direction in ((114.3, "+5V", (0, -1)), (129.54, "GND", (0, 1))):
        sch.power_at(x, 27.94, net, direction)
        sch.wire((x, 27.94), (x + 7.62, 27.94))
        sch.flag_at(x + 7.62, 27.94)

    # ======================================================================
    # 3.3 V buck converter (MCU rail)
    # ======================================================================
    title(144.78, 22.86, "3V3 BUCK - MCU RAIL")
    # TI TPS62932DRLR (2026-12-13, with the USB input like Espressif's DevKit): VIN rated 32 V (SLUSEA4D,
    # 8.1), 3.8 to 30 V working, 2 A, 98 % duty with on-time stretching in dropout. It replaces the
    # TPS62A01 (VIN 6.5 V at most). The 2 A part rather than the 3 A TPS62933 on the same pins: TI asks
    # for an inductor whose saturation current is at least the high-side limit, 4.0 A at most here
    # against 5.8 A. An extended part at JLCPCB, 907 in stock (2026-12-13).
    # - RT to ground: 1.2 MHz (1.0 to 1.35). EN controlled by the input switch PG;
    #   EN is rated 6 V and must never go to +5V.
    # - C1 22 uF and C37 100 nF at VIN (TI: 10 uF and 0.1 uF, 10.2.2.9); C38 100 nF from BST to SW;
    #   C39 10 nF on SS (6.8 nF at least, about 1 ms); R3 383R over R4 120R on FB (0.8 V reference).
    # - L1 Coilcraft XAL4020-222MEC, 2.2 uH (table 10-2 for 3.3 V at 1.2 MHz): saturation 5.6 A at 30 %
    #   drop against the part's 4.0 A limit, 38.7 mOhm at most (Doc 806-1).
    # - Output: C2 22 uF here and C5 10 uF at the module, about 20 uF in effect at 3.3 V: inside TI's
    #   range for 3.3 V at 1.2 MHz (10 uF least, 30 typical).
    # C37 to C39 are numbered after the board's last capacitor, so that no other reference changes.
    u_buck = sch.add("Regulator_Switching:TPS62932", "U2", "TPS62932DRLR", 172.72, 45.72,
                     fields={"LCSC": "C3032935", "MPN": "TPS62932DRLR"})
    vin = u_buck.pos("3")
    sch.wire(vin, (162.56, vin[1]))
    sch.wire((162.56, vin[1]), (152.4, vin[1]))
    sch.junction(162.56, vin[1])
    sch.power_at(152.4, vin[1], "+5V", (0, -1))
    c_in = cap("22uF", 152.4, vin[1] + 3.81)                 # C1
    sch.power_at(*c_in.pos(2), "GND", (0, 1))
    c_hf = sch.add("Device:C", "C37", "100nF/50V", 162.56, vin[1] + 3.81, footprint=CAP["100nF/50V"][0],
                   fields={"LCSC": CAP["100nF/50V"][1], "MPN": CAP["100nF/50V"][2]},
                   ref_at=(3.81, -1.27, "left"), value_at=(3.81, 1.27, "left"))
    sch.power_at(*c_hf.pos(2), "GND", (0, 1))
    sch.power(u_buck, "4", "GND")
    sch.power(u_buck, "1", "GND")                            # RT: 1.2 MHz
    sch.label(u_buck, "2", "BUCK_EN")
    sch.label(u_buck, "7", "BUCK_SS")
    c_ss = sch.add("Device:C", "C39", "10nF/50V", 157.48, 66.04, footprint=CAP["10nF/50V"][0],
                   fields={"LCSC": CAP["10nF/50V"][1], "MPN": CAP["10nF/50V"][2]},
                   ref_at=(3.81, -1.27, "left"), value_at=(3.81, 1.27, "left"))
    sch.label_at(*c_ss.pos(1), "BUCK_SS", 0)
    sch.power_at(*c_ss.pos(2), "GND", (0, 1))
    sch.label(u_buck, "6", "BUCK_BST")
    c_bst = sch.add("Device:C", "C38", "100nF", 195.58, 30.48, footprint=CAP["100nF"][0],
                    fields={"LCSC": CAP["100nF"][1], "MPN": CAP["100nF"][2]},
                    ref_at=(3.81, -1.27, "left"), value_at=(3.81, 1.27, "left"))
    sch.label_at(*c_bst.pos(1), "BUCK_BST", 0)
    sch.label_at(*c_bst.pos(2), "BUCK_SW", 0)

    sw = u_buck.pos("5")
    l1 = sch.add("Device:L", "L1", "2.2uH", 189.23, sw[1], 90,
                 footprint="Inductor_SMD:L_Coilcraft_XAL4020-XXX",
                 fields={"LCSC": "C3151182", "MPN": "XAL4020-222MEC"},
                 ref_at=(-1.27, -2.54, "right"), value_at=(1.27, -2.54, "left"))
    sch.wire(sw, l1.pos(1))
    sch.label_at(*sw, "BUCK_SW", 0)
    out_y = sw[1]
    x_fb, x_cout, x_rail = 203.2, 215.9, 228.6
    sch.wire(l1.pos(2), (x_fb, out_y))
    sch.wire((x_fb, out_y), (x_cout, out_y))
    sch.wire((x_cout, out_y), (x_rail, out_y))
    sch.junction(x_fb, out_y)
    sch.junction(x_cout, out_y)
    sch.power_at(x_rail, out_y, "+3V3", (0, -1))
    sch.wire((x_rail, out_y), (x_rail + 12.7, out_y))
    sch.flag_at(x_rail + 12.7, out_y)
    r_top = res("383R", x_fb, out_y + 3.81)                   # R3
    r_bot = res("120R", x_fb, out_y + 11.43)                  # R4
    sch.power_at(*r_bot.pos(2), "GND", (0, 1))
    sch.junction(*r_top.pos(2))
    sch.label_at(*r_top.pos(2), "BUCK_FB", 180)
    sch.label(u_buck, "8", "BUCK_FB")
    c_out = cap("22uF", x_cout, out_y + 3.81)                # C2
    sch.power_at(*c_out.pos(2), "GND", (0, 1))
    sch.text(144.78, 68.58, "VOUT = 0.8 V x (1 + 383/120) = 3.35 V; RT to GND: 1.2 MHz; EN from U15 PG", size=1.27)

    # ======================================================================
    # 3.3 V LDO (sensor rail)
    # ======================================================================
    title(266.7, 22.86, "3V3_SENS LDO - SENSOR RAIL")
    # SG Micro SGM2210-3.3 since 2026-12-14 (Norman, after two searches of LDOs rated for 20 V; the
    # findings of 2026-12-14's review): SG Micro allows 1.5 to 22 uF effective at its output (datasheet
    # rev. B.2, October 2025, pp. 2-3, 11-12). C4 uses C9's part at OUT. The LD2410S has its own
    # switched branch from the buck (U14). IN and EN rated 22 V, OUT up
    # to the lower of VIN + 5.5 V and 22 V, with reverse-current protection when VOUT > VIN; 300 mA,
    # current limit at least 550 mA (25 C), dropout 380 mV at most at 300 mA, automatic discharge. Its
    # SOT-23-5 pins and land pattern are those of the SGM2211-3.3 it replaces (1 IN, 2 GND, 3 EN, 4 NC,
    # 5 OUT; 0.69 x 0.99 mm lands, rows 2.59 apart), which allowed only 1.5 to 10 uF; the SGM2211 had
    # replaced the TLV75533P (6.0 V at most) on 2026-12-13. It asks 2.2 uF or more at IN: the 10 uF
    # beside it. An extended part at JLCPCB, 5,532 in stock (2026-12-14).
    u_ldo = sch.add("Regulator_Linear:TLV75533PDBV", "U3", "SGM2210-3.3", 309.88, 45.72,
                    fields={"LCSC": "C5151474", "MPN": "SGM2210-3.3XN5G/TR"})
    # Only the pin drawing is shared with the TLV755. Show the fitted part's ratings on U3.
    for field in find(sch.items[-1], "property"):
        if field[1] == "Datasheet":
            field[2] = "https://www.sg-micro.com/rect/assets/6bb1abb1-c17e-4934-9e77-2645d4f07767/SGM2210.pdf"
        elif field[1] == "Description":
            field[2] = "SG Micro SGM2210, 3.3 V, 300 mA LDO with enable and reverse-current protection"
    lin = u_ldo.pos(1)
    sch.wire(lin, (279.4, lin[1]))
    sch.power_at(279.4, lin[1], "+5V", (0, -1))
    c_lin = cap("10uF/25V", 279.4, lin[1] + 3.81)
    sch.power_at(*c_lin.pos(2), "GND", (0, 1))
    sch.label(u_ldo, "3", "SENS_EN")
    sch.power(u_ldo, "2", "GND")
    lout = u_ldo.pos(5)
    sch.wire(lout, (330.2, lout[1]))
    sch.wire((330.2, lout[1]), (342.9, lout[1]))
    sch.junction(330.2, lout[1])
    sch.power_at(342.9, lout[1], "+3V3_SENS", (0, -1))
    c_lout = cap("4.7uF/50V", 330.2, lout[1] + 3.81)
    sch.power_at(*c_lout.pos(2), "GND", (0, 1))
    # R5, SENS_EN's 100 k pull-up here until 2026-12-08: SENS_EN moved to IO8, whose 10 k R8 holds it
    # high now. Its number stays free, so that no other reference changes.
    counters["R"] += 1
    sch.text(266.7, 68.58,
             "SENS_EN (IO10) is pulled low by R21: sensors are off until the MCU\\n"
             "switches them on; it can switch them off to power-cycle the rail.", size=1.27)

    # ======================================================================
    # MCU
    # ======================================================================
    title(20.32, 96.52, "MCU")
    u_mcu = sch.add("climasense:ESP32-C6-WROOM-1", "U4", "ESP32-C6-WROOM-1-N8", 99.06, 154.94,
                    fields={"LCSC": "C5366877", "MPN": "ESP32-C6-WROOM-1-N8"})
    mcu_nets = {
        "3": "EN", "15": "BOOT", "13": "USB_DN", "14": "USB_DP",
        # IO6 has a possible reset pull-up. Keep it on the main-powered display.
        # Standard I2C routes sensor data through IO11 and clock through IO7.
        "6": "EPD_BUSY", "7": "I2C_SCL",
        "19": "LED_G", "20": "LED_R", "21": "LED_B",
        # Re-assigned on 2026-12-07 (Norman), so that the board can be routed with the microphone's
        # clocks (docs/hardware/rev-2.0-mic-light-check.md): every line to the sensor island leaves
        # the module's lower pin row next to the bus (pins 4 to 9), the four display lines that run
        # to the top of the board and on to J5 leave the upper row, as do the radar's lines (the Qwiic port's until 2026-12-09), and RST
        # and BUSY take the lower row's pins 11 and 12 beside the USB pair.
        # Lower row: the microphone on IO4 (SCK), IO5 (SD) and IO0 (WS), the source's current reading
        # on IO1, the panel's reset on IO8 (R8 holds it high, as the start-up configuration needs),
        # SENS_EN on IO10 (floats in reset, so R21 holds it low: the sensor rail is off until the
        # firmware switches it on, since 2026-12-09, Norman) and BUSY, driven by the panel, on IO6. The microphone's three take the pins in the
        # order their lanes to the island need (2026-12-07, evening, Norman: all six lines to the
        # island on the bottom layer; the leftmost pin takes the lowest lane, and the microphone's
        # lines run below the I2C pair): SCK pin 4, SD pin 5, WS pin 8. IO4 and IO5 are start-up
        # configuration pins: SCK is an input of the microphone, R25 holds SD low and the microphone
        # drives it only while it is clocked; they only set an SDIO timing option.
        # (Earlier on 2026-12-07: SD IO4, WS IO5, SCK IO0. Until 2026-12-08: SENS_EN on IO1, pulled
        # high by R5.)
        # Since 2026-12-08 (Norman) SENS_EN is on IO8 (pin 10), whose 10 k R8 already held it high for
        # the start-up configuration, and IO1 (pin 9, ADC1 channel 1) reads the USB-C source's
        # current advertisement on CC1 / CC2 through R26 / R27 (CC_SENSE, drawn at the end).
        # (2026-12-08 to 09: SENS_EN on IO8 with R8 as its pull-up, the panel's reset on IO10 with R21
        # as its pull-up; swapped so that the sensor rail is off by default.)
        "4": "MIC_SCK_MCU", "5": "MIC_SD", "8": "MIC_WS_MCU", "9": "CC_SENSE", "10": "EPD_RST",
        "11": "SENS_EN", "12": "I2C_SDA",
        # Upper row: MOSI on IO20 and the radar's serial port on IO18 / IO19 (pulled up in reset: harmless
        # on an idle data line with CS high; into an unpowered radar module's pin about 60 uA through the
        # chip's weak pull-up), SCK on IO15 (a start-up configuration pin,
        # read only if an eFuse says so), CS on IO17 (pull-up R20), DC on IO16, UART0's TX: the
        # start-up code's boot messages toggle it while CS is high, which the panel ignores.
        # RADAR_EN on IO3, which floats in reset: R15's 100 k pull-down keeps the radar's 5 V off.
        # Since 2026-12-09 (Norman, the radar replaces the Qwiic port): IO19 receives the module's TX
        # (RADAR_TX), IO18 sends to its RX (RADAR_RX); the UART goes through the GPIO matrix, so the
        # two may be swapped in firmware. Until then QWIIC_SDA (IO19), QWIIC_SCL (IO18), QWIIC_EN (IO3).
        # Since 2026-12-24 both lines pass a 330 ohm resistor beside the pins (R51, R52, drawn at the end).
        "18": "EPD_MOSI", "23": "EPD_SCK", "24": "EPD_CS", "25": "EPD_DC",
        "16": "RADAR_RX_MCU", "17": "RADAR_TX_MCU", "26": "RADAR_EN",
        # (Until 2026-12-07: MIC_SD IO0, MIC_SCK IO16, MIC_WS IO17; MOSI IO3, SCK IO18, DC IO4, RST IO5,
        # CS IO15, BUSY IO1; QWIIC_EN IO11, SENS_EN IO10, QWIIC_SDA IO19, QWIIC_SCL IO20.)
    }
    for pin, net in mcu_nets.items():
        sch.label(u_mcu, pin, net)
    # IO2: board ID (2026-12-01, Norman), held low through R22 and R42; R22 is drawn at the end of
    # build() so that no other reference changes. Revision 1.0 leaves IO2 open.
    sch.label(u_mcu, "27", "BOARD_ID")
    sch.power(u_mcu, "2", "+3V3")
    g = [sch.stub(u_mcu, p)[0] for p in ("1", "28", "29")]
    sch.wire(g[0], g[1])
    sch.wire(g[1], g[2])
    sch.junction(*g[1])
    sch.power_at(*g[1], "GND", (0, 1))
    # C5 is 22 uF since 2026-12-09 (Norman; 10 uF before, C9's part): Espressif's peripheral
    # schematic draws 22 uF and 0.1 uF at the module's 3V3 pin (ESP32-C6-WROOM-1 datasheet v1.4,
    # figure 9-1). With C2 at the buck converter's output the rail has 2 x 22 uF, a combination TI
    # lists as tested for stability at 1.8 V and more with 1 uH (SLUSEG9E, table 8-3; 10 to 47 uF).
    cap_between("22uF", 129.54, 116.84, "+3V3")
    cap_between("100nF", 144.78, 116.84, "+3V3")

    # reset: open-drain U16 and button share the EN pull-up
    r_en = res("10k", 27.94, 116.84)
    sch.power_at(*r_en.pos(1), "+3V3", (0, -1))
    n_en = r_en.pos(2)
    # Add the supply symbol after the existing circuit to preserve its power references.
    c_reset = cap("1uF", 488.95, 356.87)
    sch.power_at(*c_reset.pos(2), "GND", (0, 1))
    sw_rst = sch.add("Switch:SW_Push_Shielded", "SW1", "RESET", 48.26, n_en[1],
                     footprint="climasense:Alps_SKRTLBE010_SidePush",
                     fields={"LCSC": "C127481", "MPN": "SKRTLBE010"})
    # The signal is on the switch's middle terminal (pad 2) and the two outer ones (pad 1) are on
    # ground, beside the frame's ground pads, since 2026-12-09 (REVIEW.md, finding 9, and Norman). On
    # 2026-11-25 this was tried and left: one line from the module's lower row stayed open in every
    # seed; the board has been laid out anew since.
    sch.wire(n_en, (n_en[0] + 7.62, n_en[1]))
    sch.label_at(n_en[0] + 7.62, n_en[1], "EN", 0)
    sch.label(sw_rst, "2", "RESET")
    g1 = sw_rst.pos(1)
    sch.wire(g1, (g1[0], g1[1] + 3.81))
    sch.power_at(g1[0], g1[1] + 3.81, "GND", (0, 1))
    # The switch's metal frame is on ground (2026-11-25): a discharge from a finger or a plunger
    # lands on the frame.
    sch.power(sw_rst, "SH", "GND")

    # boot / user button
    r_boot = res("10k", 27.94, 149.86)
    sch.power_at(*r_boot.pos(1), "+3V3", (0, -1))
    n_boot = r_boot.pos(2)
    sw_boot = sch.add("Switch:SW_Push_Shielded", "SW2", "BOOT / USER", 48.26, n_boot[1],
                      footprint="climasense:Alps_SKRTLBE010_SidePush",
                      fields={"LCSC": "C127481", "MPN": "SKRTLBE010"})
    # signal on the middle terminal, as SW1's. No capacitor on BOOT: Espressif warns against a large
    # one on GPIO9 (it can start the chip in download mode; ESP32-C6 hardware design guidelines,
    # schematic checklist, strapping pins) and leaves the 100 nF place on GPIO9 of its own
    # ESP32-C6-DevKitC-1 empty (C13, "NC", schematic v1.4); the firmware debounces the button.
    sch.wire(n_boot, (n_boot[0] + 7.62, n_boot[1]))
    sch.label_at(n_boot[0] + 7.62, n_boot[1], "BOOT", 0)
    sch.label(sw_boot, "2", "BOOT")
    sch.power(sw_boot, "SH", "GND")
    g1 = sw_boot.pos(1)
    sch.wire(g1, (g1[0], g1[1] + 3.81))
    sch.power_at(g1[0], g1[1] + 3.81, "GND", (0, 1))

    # (Revision 2.0 until 2026-12-06: a fallback serial port on three test pads, TP14 to TP16; its
    # pins IO16 and IO17 now carry the microphone's clock and word select. Flashing and the console
    # are on USB.)
    # test pads for a multimeter on the three supplies and ground (revision 2.0: every test and
    # probe pad is KiCad's 1.0 mm one, decided 2026-11-22)
    for i, net in enumerate(("VBUS", "+3V3", "+3V3_SENS", "GND")):
        tp = sch.add("Connector:TestPoint", f"TP{i + 1}", net.lstrip("+"), 157.48 + i * 7.62, 132.08,
                     footprint="TestPoint:TestPoint_Pad_D1.0mm", in_bom=False)
        if i == 0:
            sch.label(tp, "1", net)
        else:
            sch.power(tp, "1", net)
    # Revision 2.0: small probe pads (1.0 mm, copper only) for a logic analyser on the display's
    # SPI lines and BUSY, and on the sensors' I2C bus, which 1.0 brought out on the sensor header J4.
    # The display's pads sit in line on the hand-drawn display tracks (gen_pcb.py, EPD_LINES).
    for i, (ref, net) in enumerate((("TP5", "EPD_SCK"), ("TP6", "EPD_MOSI"), ("TP7", "EPD_CS"), ("TP8", "EPD_BUSY"))):
        tp = sch.add("Connector:TestPoint", ref, net, 157.48 + i * 7.62, 119.38,
                     footprint="TestPoint:TestPoint_Pad_D1.0mm", in_bom=False)
        sch.label(tp, "1", net)
    tp = sch.add("Connector:TestPoint", "TP11", "EPD_DC", 157.48 + 6 * 7.62, 119.38,
                 footprint="TestPoint:TestPoint_Pad_D1.0mm", in_bom=False)
    sch.label(tp, "1", "EPD_DC")
    for i, (ref, net) in enumerate((("TP9", "I2C_SDA"), ("TP10", "I2C_SCL"))):
        tp = sch.add("Connector:TestPoint", ref, net, 157.48 + (i + 4) * 7.62, 119.38,
                     footprint="TestPoint:TestPoint_Pad_D1.0mm", in_bom=False)
        sch.label(tp, "1", net)
    # the microphone's three lines (2026-12-07, Norman), in the centre beside the bus's two pads
    for i, (ref, net) in enumerate((("TP12", "MIC_SCK"), ("TP14", "MIC_SD"), ("TP15", "MIC_WS"))):
        tp = sch.add("Connector:TestPoint", ref, net, 157.48 + (i + 4) * 7.62, 132.08,
                     footprint="TestPoint:TestPoint_Pad_D1.0mm", in_bom=False)
        sch.label(tp, "1", net)
    # a second ground pad for a scope's ground clip by the display parts (TP12 was the BMP580's
    # interrupt until that line went on 2026-12-06; the number is the microphone clock's since 2026-12-07)
    tp = sch.add("Connector:TestPoint", "TP13", "GND", 157.48 + 8 * 7.62, 119.38,
                 footprint="TestPoint:TestPoint_Pad_D1.0mm", in_bom=False)
    sch.power(tp, "1", "GND")
    # The display's driving voltages and its reset line (2026-11-25): with the panel above the
    # parts, the capacitors they used to be measured on are covered.
    for i, net in enumerate(("EPD_VSH1", "EPD_VGH", "EPD_VSL", "EPD_VGL", "EPD_VCOM", "EPD_RST")):
        tp = sch.add("Connector:TestPoint", f"TP{17 + i}", net, 157.48 + i * 7.62, 106.68,
                     footprint="TestPoint:TestPoint_Pad_D1.0mm", in_bom=False)
        sch.label(tp, "1", net)
    # Two more (2026-12-05, Norman): the connector's supply before the series resistor and the
    # fuse (with the 5V pad it shows the board's current) and the panel's 1.8 V (is its controller
    # powered, does the tail sit in J5). TP25, the Qwiic supply's, went with the port on 2026-12-09:
    # the radar's supply is on the module's own pin, reachable from the back.
    # TP23, the connector's supply, went on 2026-12-13: TP1 monitors raw USB and sits
    # where TP23 was (gen_pcb.py). Its number stays free.
    tp = sch.add("Connector:TestPoint", "TP24", "EPD_VDD", 157.48 + 7 * 7.62, 106.68,
                 footprint="TestPoint:TestPoint_Pad_D1.0mm", in_bom=False)
    sch.label(tp, "1", "EPD_VDD")
    # The radar's three lines (2026-12-10, Norman: test points for the radar lines): the module's
    # serial pair and the enable of its 5 V switch, on the back on their hand-drawn lines (gen_pcb.py,
    # RADAR_LINES). Its ground stays on the module's own pins (above), its supply has TP28 since
    # 2026-12-09 (below). TP16 and TP25 were free.
    for i, (ref, net) in enumerate((("TP16", "RADAR_TX"), ("TP25", "RADAR_RX"), ("TP26", "RADAR_EN"))):
        tp = sch.add("Connector:TestPoint", ref, net, 157.48 + (7 + i) * 7.62, 132.08,
                     footprint="TestPoint:TestPoint_Pad_D1.0mm", in_bom=False)
        sch.label(tp, "1", net)
    # Two more (2026-12-09, Norman): VSH2, the one driving voltage without a pad, whose capacitor C20 the
    # panel covers while it runs; and the radar's switched 5 V, U13's output, which TP1 (raw USB) does
    # not show: off until RADAR_EN, lower when U13 limits, and U13's FAULT is not connected.
    tp = sch.add("Connector:TestPoint", "TP27", "EPD_VSH2", 157.48 + 8 * 7.62, 106.68,
                 footprint="TestPoint:TestPoint_Pad_D1.0mm", in_bom=False)
    sch.label(tp, "1", "EPD_VSH2")
    tp = sch.add("Connector:TestPoint", "TP28", "RADAR_5V", 157.48 + 10 * 7.62, 132.08,
                 footprint="TestPoint:TestPoint_Pad_D1.0mm", in_bom=False)
    sch.label(tp, "1", "RADAR_5V")

    # strapping: GPIO8 must be high to enter download mode (GPIO9 low); since 2026-12-09 it is the
    # panel's reset (inactive high), and this is that line's only pull-up (SENS_EN 2026-12-08 to 09)
    pullup("10k", 27.94, 172.72, "+3V3", "EPD_RST")

    # status LED, active low
    led = sch.add("climasense:LED_RGB_19-337", "D1", "19-337/R6GHBHC-A01/2T", 182.88, 187.96,
                  fields={"LCSC": "C264519", "MPN": "19-337/R6GHBHC-A01/2T"},
                  ref_at=(0, 8.89, None), value_at=(0, 11.43, None))
    xa = led.pos(5)[0] + 5.08
    for pin in ("5", "6", "4"):
        p = led.pos(pin)
        sch.wire(p, (xa, p[1]))
    ya = [led.pos(p)[1] for p in ("5", "6", "4")]
    sch.wire((xa, ya[0]), (xa, ya[1]))
    sch.wire((xa, ya[1]), (xa, ya[2]))
    sch.junction(xa, ya[1])
    sch.wire((xa, ya[0]), (xa, ya[0] - 5.08))
    sch.power_at(xa, ya[0] - 5.08, "+3V3", (0, -1))
    for pin, value, net in (("2", "330R", "LED_R"), ("3", "100R", "LED_G"), ("1", "100R", "LED_B")):
        k = led.pos(pin)
        r = res(value, k[0] - 11.43, k[1], horizontal=True)
        sch.wire(r.pos(2), k)
        sch.label_at(r.pos(1)[0], k[1], net, 180)
    sch.text(137.16, 203.2, "Active low: drive the GPIO low to light a colour.", size=1.27)

    sch.text(20.32, 226.06,
             "Boot: IO9 low at reset enters download mode (IO8 must be high).\\n"
             "USB D+/D- go straight to the ESP32-C6 USB Serial/JTAG controller.\\n"
             "IO11/IO7 use standard I2C. IO6 reads panel BUSY.\\n"
             "IO2 is the board ID and reads the input current: R22 to U15 (open on revision 1.0).", size=1.27)

    # ======================================================================
    # Sensors (I2C, powered from +3V3_SENS)
    # ======================================================================
    title(213.36, 96.52, "SENSORS - I2C ON +3V3_SENS (IO11 / IO7)")
    pullup("2.2k", 220.98, 116.84, "+3V3_SENS", "I2C_SDA")
    pullup("2.2k", 238.76, 116.84, "+3V3_SENS", "I2C_SCL")

    u_sht = sch.add("Sensor_Humidity:SHT4x", "U5", "SHT45-AD1B", 279.4, 119.38,
                    fields={"LCSC": "C5221601", "MPN": "SHT45-AD1B-R2"})
    sch.label(u_sht, "1", "I2C_SDA")
    sch.label(u_sht, "2", "I2C_SCL")
    sch.power(u_sht, "3", "+3V3_SENS")
    sch.power(u_sht, "4", "GND")
    cap_between("100nF", 297.18, 119.38, "+3V3_SENS")

    u_scd = sch.add("Sensor_Gas:SCD41-D-R2", "U6", "SCD41-D-R1", 340.36, 119.38,
                    fields={"LCSC": "C3659362", "MPN": "SCD41-D-R1"})
    sch.label(u_scd, "10", "I2C_SDA")
    sch.label(u_scd, "9", "I2C_SCL")
    sch.power(u_scd, "7", "+3V3_SENS")
    sch.power(u_scd, "6", "GND")
    # C9 remains at the island. C4 and C9 together put 11 uF nominal directly on +3V3_SENS,
    # 12 uF counting C11 behind R14. See docs/hardware/rev-2.0-sensor-supply.md for the limits.
    cap_between("4.7uF/50V", 373.38, 119.38, "+3V3_SENS")
    cap_between("100nF", 388.62, 119.38, "+3V3_SENS")

    u_sgp = sch.add("climasense:SGP41", "U7", "SGP41-D-R4", 279.4, 167.64,
                    fields={"LCSC": "C3659325", "MPN": "SGP41-D-R4"},
                    ref_at=(11.43, 10.16, "left"), value_at=(11.43, 12.7, "left"))
    sch.label(u_sgp, "3", "I2C_SDA")
    sch.label(u_sgp, "6", "I2C_SCL")
    sch.label(u_sgp, "1", "SGP_VDD", 5.08)
    sch.power(u_sgp, "5", "+3V3_SENS")
    g = [sch.stub(u_sgp, p)[0] for p in ("2", "4", "7")]
    sch.wire(g[0], g[1])
    sch.wire(g[1], g[2])
    sch.junction(*g[1])
    sch.power_at(*g[1], "GND", (0, 1))
    # RC filter on the logic supply, per the SGP41 datasheet
    r_sgp = res("4.7R", 228.6, 163.83)
    sch.power_at(*r_sgp.pos(1), "+3V3_SENS", (0, -1))
    n_sgp = r_sgp.pos(2)
    c_sgp = cap("1uF", n_sgp[0], n_sgp[1] + 3.81)
    sch.power_at(*c_sgp.pos(2), "GND", (0, 1))
    sch.wire(n_sgp, (n_sgp[0] - 7.62, n_sgp[1]))
    sch.flag_at(n_sgp[0] - 7.62, n_sgp[1])
    sch.wire(n_sgp, (n_sgp[0] + 7.62, n_sgp[1]))
    sch.label_at(n_sgp[0] + 7.62, n_sgp[1], "SGP_VDD", 0)
    cap_between("1uF", 297.18, 167.64, "+3V3_SENS")

    u_bmp = sch.add("climasense:BMP581", "U8", "BMP581", 335.28, 167.64,
                    fields={"LCSC": "C5362283", "MPN": "BMP581"})
    sch.label(u_bmp, "4", "I2C_SDA")
    sch.label(u_bmp, "2", "I2C_SCL")
    # INT unused since 2026-12-06 (its pin IO0 went to the microphone). Tied to ground since 2026-12-07
    # (second pre-order check): Bosch, BMP581 datasheet BST-BMP581-DS004-13, section 6.2: "if the INT pin
    # is not used, it is recommended to be connect it to GND, rather than leaving it floating", with
    # INT_CONFIG.int_en kept disabled, which is its reset value (register 0x14 resets to 0x35: int_en 0,
    # open drain; section 7.5); the pin table allows GND "as long as the IRQ pin is not activated". The
    # firmware never writes INT_CONFIG and must not enable the interrupt on this board. On the board it
    # gives the tenth land the same stub in the mask window as the other nine.
    sch.power(u_bmp, "7", "GND")
    v = [sch.stub(u_bmp, p)[0] for p in ("10", "1")]
    mid = ((v[0][0] + v[1][0]) / 2, v[0][1])
    sch.wire(v[0], mid)
    sch.wire(mid, v[1])
    sch.power_at(*mid, "+3V3_SENS", (0, -1))
    csb, sdo = sch.stub(u_bmp, "6", 5.08)[0], sch.stub(u_bmp, "5", 5.08)[0]
    sch.wire(csb, sdo)
    sch.power_at(*csb, "+3V3_SENS", (1, 0))
    g = [sch.stub(u_bmp, p)[0] for p in ("3", "8", "9")]
    sch.wire(g[0], g[1])
    sch.wire(g[1], g[2])
    sch.junction(*g[1])
    sch.power_at(*g[1], "GND", (0, 1))
    cap_between("100nF", 378.46, 167.64, "+3V3_SENS")
    cap_between("100nF", 393.7, 167.64, "+3V3_SENS")

    # Revision 2.0: no header on the sensor side any more (1.0 had J4: GND, 3V3, SDA, SCL, INT).

    sch.text(350.52, 187.96,
             "I2C addresses\\n"
             "0x29  VEML6031X00  light (fixed)\\n"
             "0x44  SHT45   temperature / humidity\\n"
             "0x47  BMP581  pressure (SDO high)\\n"
             "0x59  SGP41   VOC / NOx\\n"
             "0x62  SCD41   CO2", size=1.27)

    # ======================================================================
    # Radar's enable (2026-12-09): the Qwiic port's parts went with it (U9, C15, C16, R16, R17, J2)
    # ======================================================================
    # Its other parts are drawn at the end of build(), so that no reference changes; the numbers
    # C15, C16, R16 and R17 stay free.
    title(213.36, 203.2, "RADAR - HLK-LD2412 OR HLK-LD2410S, SERIAL ON IO19 / IO18, 5 V SWITCHED BY IO3")
    # pulled low: the LD2412's 5 V is off until the firmware turns it on (IO3 floats in reset)
    r_ren = res("100k", 238.76, 236.22)                       # R15
    sch.label_at(*r_ren.pos(1), "RADAR_EN", 0)
    sch.power_at(*r_ren.pos(2), "GND", (0, 1))
    counters["C"] += 2                                        # C15, C16: the Qwiic regulator's
    counters["R"] += 2                                        # R16, R17: the Qwiic bus's pull-ups

    # ======================================================================
    # E-paper display (revision 2.0): Good Display GDEY0213B74, SSD1680, 24-pin FPC
    # ======================================================================
    # Reference circuit from the panel's specification (page 29). The panel makes its driving
    # voltages itself, switching Q1 through GDR and sensing its current on RESE; L2/Q1/D2
    # boost +3V3 to PREVGH, and C/D3/D4 pump PREVGL negative. VPP (test pin), the
    # temperature-sensor pins and NC stay open. BS1 low selects 4-wire SPI.
    title(431.8, 22.86, "E-PAPER DISPLAY - GDEY0213B74 (SSD1680), 4-WIRE SPI")

    def cap_net(value, x, y, net):
        c = cap(value, x, y)
        top = c.pos(1)
        sch.wire(top, (top[0], top[1] - 2.54))
        sch.label_at(top[0], top[1] - 2.54, net, 90)
        sch.power_at(*c.pos(2), "GND", (0, 1))
        return c

    j5 = sch.add("Connector_Generic_MountingPin:Conn_01x24_MountingPin", "J5", "GDEY0213B74", 556.26, 101.6,
                 footprint="climasense:Kinghelm_KH-FPC0.5-H2.0SMT-24P-QCHF_1x24-1MP_P0.50mm",
                 fields={"LCSC": "C3249999", "MPN": "KH-FPC0.5-H2.0SMT-24P-QCHF"},
                 ref_at=(0, -33.02, None), value_at=(0, 35.56, None))
    fpc = {
        "2": "EPD_GDR", "3": "EPD_RESE", "5": "EPD_VSH2", "9": "EPD_BUSY", "10": "EPD_RST",
        "11": "EPD_DC", "12": "EPD_CS", "13": "EPD_SCK", "14": "EPD_MOSI", "18": "EPD_VDD",
        "20": "EPD_VSH1", "21": "EPD_VGH", "22": "EPD_VSL", "23": "EPD_VGL", "24": "EPD_VCOM",
    }
    # The keys above are the panel's pin numbers. Since 2026-11-24 the panel lies on the component
    # side, above the parts, with its display towards the room. Its tail has to leave towards the
    # sensors, which is to the right seen from the room, so the panel is turned by 180 degrees
    # against the main view of the drawing (specification page 7; that view is the display side,
    # verified 2026-11-23 against Good Display's photos) and its pin 1 is at the bottom. The tail
    # folds back under the panel into J5; the fold keeps each contact's height on the board, and
    # J5, with its opening to the right, has its pin 1 at the bottom too. So the panel's pin N is
    # the connector's pin N. (Until then the panel lay on the back and the tail came through a
    # slot: the board between them turned the order round, pin N on pin 25 - N.)
    FPC_REVERSED = False

    def cpin(panel_pin):
        return str(25 - int(panel_pin)) if FPC_REVERSED else panel_pin

    for pin, net in fpc.items():
        sch.label(j5, cpin(pin), net, 5.08)
    for pin in ("15", "16"):  # VDDIO, VCI
        sch.power(j5, cpin(pin), "+3V3", 5.08)
    for pin in ("8", "17"):   # BS1 (4-wire SPI), VSS
        sch.power(j5, cpin(pin), "GND", 5.08)
    sch.power(j5, "MP", "GND")
    for pin in ("1", "4", "6", "7", "19"):
        sch.nc(j5, cpin(pin))

    # supply and driving-voltage capacitors, 25 V
    for i, net in enumerate(("+3V3", "EPD_VDD", "EPD_VSH1", "EPD_VSH2", "EPD_VSL",
                             "EPD_VGH", "EPD_VGL", "EPD_VCOM")):
        x = 439.42 + i * 10.16
        if net == "+3V3":
            cap_between("1uF/50V", x, 160.02, "+3V3")
        else:
            cap_net("1uF/50V", x, 160.02, net)

    # boost converter
    l2 = sch.add("Device:L", "L2", "47uH", 457.2, 53.34, 90,
                 # Good Display names NR3015 (3 x 3 mm), but those carry only 300 mA; this 4 x 4 mm
                 # part is rated 720 mA (saturation 950 mA). Sunlord's own SWPA4030S470MT, the part
                 # KiCad's footprint was drawn for (2026-11-23: APV's copy APSWPA4030S470MTF, C5363795,
                 # had no stock at JLCPCB; this one 6,400; its pads lie on JLCPCB's within 0.03 mm).
                 footprint="Inductor_SMD:L_Sunlord_SWPA4030S",
                 fields={"LCSC": "C54731", "MPN": "SWPA4030S470MT"},
                 ref_at=(-1.27, -2.54, "right"), value_at=(1.27, -2.54, "left"))
    lin = l2.pos(1)
    sch.wire(lin, (lin[0] - 7.62, lin[1]))
    # F1 (2026-12-19, Norman: "Fuse + firmware check"): a self-resetting fuse between the 3.3 V rail and
    # the converter's input capacitor and inductor, and nothing else behind it; the panel's logic supply
    # (J5.15, J5.16) stays on the rail. Good Display's reference circuit has no fuse here. Without one a
    # MOSFET that stays on puts the rail across L2 and R19 for good: about 2.8 W in R19, under the display,
    # with nothing to end it (docs/decisions.md; docs/hardware/rev-2.0-review-fix-2026-12-18-loop.md).
    # Bourns MF-FSMF010X-2 (data sheet MF-FSMF, rev. K 09/26): 0603, 15 V, 40 A, holds 0.10 A and trips at
    # 0.30 A at 23 degrees C (holds 0.07 A at 50), 0.90 to 6.00 ohm, at most 1.0 s to trip at 0.50 A, marked
    # "II". Not the 0.2 A part of the series (MF-FSMF020X-2, C210356, marked "I"; same lands), which the
    # owner was shown: with the transistor shorted the loop gives 0.53 A at the least, 1.05 times that
    # part's trip current, and this one's 1.25 times (independent review of 2026-12-19, in the report of
    # the loop). A refresh draws 3 mA in the mean (Good Display: 10.5 mW). If the first refreshes on a
    # prototype show that this part disturbs them, the 0.2 A part goes into the same lands.
    f1 = sch.add("Device:Polyfuse", "F1", "0.1A", lin[0] - 15.24, lin[1], 90,
                 footprint="Fuse:Fuse_0603_1608Metric",
                 fields={"LCSC": "C210355", "MPN": "MF-FSMF010X-2"},
                 ref_at=(-1.27, -3.81, "right"), value_at=(1.27, -3.81, "left"))
    f_out, f_in = sorted((f1.pos(1), f1.pos(2)), key=lambda p: -p[0])
    sch.wire((lin[0] - 7.62, lin[1]), f_out)
    sch.label_at(lin[0] - 7.62, lin[1], "EPD_3V3F", 90)
    sch.wire(f_in, (f_in[0] - 5.08, f_in[1]))
    sch.power_at(f_in[0] - 5.08, f_in[1], "+3V3", (0, -1))
    c_bin = cap("4.7uF/25V", lin[0] - 7.62, lin[1] + 3.81)
    sch.power_at(*c_bin.pos(2), "GND", (0, 1))
    lsw = l2.pos(2)
    sch.wire(lsw, (lsw[0] + 2.54, lsw[1]))
    sch.label_at(lsw[0] + 2.54, lsw[1], "EPD_SW", 0)

    q1 = sch.add("Transistor_FET:Si1308EDL", "Q1", "Si1308EDL", 457.2, 81.28,
                 fields={"LCSC": "C469327", "MPN": "SI1308EDL-T1-GE3"})
    sch.label(q1, "3", "EPD_SW")
    sch.label(q1, "1", "EPD_GDR")
    sch.label(q1, "2", "EPD_RESE")
    r_gate = res("1M", 444.5, 96.52)
    sch.label_at(*r_gate.pos(1), "EPD_GDR", 90)
    sch.power_at(*r_gate.pos(2), "GND", (0, 1))
    r_sense = res("2.2R", 469.9, 96.52)
    sch.label_at(*r_sense.pos(1), "EPD_RESE", 90)
    sch.power_at(*r_sense.pos(2), "GND", (0, 1))
    # Panel chip select held high (inactive) while the ESP32 is in reset or IO17 is not yet
    # configured (revision 2.0, R20; CS on IO15 until 2026-12-07).
    pullup("100k", 482.6, 96.52, "+3V3", "EPD_CS")
    # R21: SENS_EN held low (sensor rail off) while the ESP32 is in reset or IO10 is not yet
    # configured (2026-12-09, Norman: every switched supply off by default). From 2026-11-24 it held
    # the panel's reset high (on IO10 until now); R8 does that on IO8.
    r_sens = res("100k", 482.6, 116.84)
    sch.label_at(*r_sens.pos(1), "SENS_EN", 0)
    sch.power_at(*r_sens.pos(2), "GND", (0, 1))

    diodes = []
    for i, (anode, cathode) in enumerate((("EPD_SW", "EPD_VGH"),      # boost to PREVGH
                                          ("EPD_PUMP", "GND"),         # charge pump, ground side
                                          ("EPD_VGL", "EPD_PUMP"))):   # charge pump to PREVGL
        d = sch.add("Diode:MBR0530", f"D{i + 2}", "MBR0530", 495.3, 53.34 + i * 15.24, 0,
                    # onsemi part: Vf <= 430 mV at 0.5 A, as Good Display asks. JSCJ's MBR0530
                    # (C77336) is cheaper but specifies 550 mV. C82046 is onsemi's MBR0530T1G at JLCPCB
                    # (checked 2026-11-23: 166,000 in stock; the number used before, C232832, is another
                    # maker's "MBR0530" with no stock).
                    fields={"LCSC": "C82046", "MPN": "MBR0530T1G"})
        sch.label(d, "2", anode)
        if cathode == "GND":
            sch.power(d, "1", "GND")
        else:
            sch.label(d, "1", cathode)
        diodes.append(d)
    c_pump = cap("4.7uF/50V", 515.62, 99.06)
    top = c_pump.pos(1)
    sch.wire(top, (top[0], top[1] - 2.54))
    sch.label_at(top[0], top[1] - 2.54, "EPD_SW", 90)
    bot = c_pump.pos(2)
    sch.wire(bot, (bot[0], bot[1] + 2.54))
    sch.label_at(bot[0], bot[1] + 2.54, "EPD_PUMP", 270)
    # A second capacitor on VGH and on VGL, at the diodes (2026-11-25, C27 and C28): the reference
    # circuit draws the VGH capacitor at its diode, and the first ones stand at J5, 16 and 26 mm away.
    cap_net("1uF/50V", 439.42 + 8 * 10.16, 160.02, "EPD_VGH")
    cap_net("1uF/50V", 439.42 + 9 * 10.16, 160.02, "EPD_VGL")

    sch.text(431.8, 182.88,
             "Values from the GDEY0213B74 specification, reference circuit (page 29).\\n"
             "Capacitors 0603/0805, X5R/X7R, 25 V or more. PREVGH/PREVGL reach about +/-20 V.\\n"
             "The panel lies above the parts on a frame; its FPC folds back under it into J5,\\n"
             "so panel pin N is connector pin N. C27 and C28 stand at the diodes.", size=1.27)

    # Board ID (2026-12-01, Norman): one firmware image serves every revision and has to know
    # which board it runs on before it touches a pin whose use differs (SENS_EN, BMP_INT). On 1.0
    # IO2 is open, so it reads high with the chip's internal pull-up; here R22 holds it low
    # against that pull-up. Since 2026-12-25 (Norman) R22 goes to U15's ILM pin instead of ground, so that
    # IO2 can also read the board's input current and trip U15 (below, C49 and C50). The path to ground is
    # R22 + R42 = 6.35 kOhm: with the pull-up 0.12 x VDD typical, 0.19 x VDD at the worst (30 kOhm, 0.1 A,
    # tolerances), against the input low limit of 0.25 x VDD; it still reads low down to a pull-up of 20 kOhm.
    # Drawn last so that it takes the next free number and no other reference changes; it sits
    # in the MCU section of the sheet.
    r_id = res("4.7k", 27.94, 195.58)
    sch.label_at(*r_id.pos(2), "IN_LIM", 270)
    px, py = r_id.pos(1)
    sch.wire((px, py), (px, py - 2.54), (px + 2.54, py - 2.54))
    sch.label_at(px + 2.54, py - 2.54, "BOARD_ID", 0)
    sch.text(20.32, 214.63,
             "Board ID: IO2 low = revision 2.0 (R22 and R42 to ground); open on revision 1.0.\\n"
             "Read with the internal pull-up before any other pin is set up. Then IO2 reads\\n"
             "the input current from U15 (0.30 V per A). Driven high it switches U15 off.", size=1.27)

    # U10 (TI TPS25200, the protection switch between VBUS and +5V, 2026-12-06), its limit resistor R23,
    # its enable pull-up R24 and its input capacitor C29 are gone since 2026-12-13 (Norman: a USB input
    # like Espressif's DevKit; docs/decisions.md). Their numbers stay free, so that no other reference
    # changes.
    counters["R"] += 2                                        # R23, R24
    counters["C"] += 1                                        # C29

    # ======================================================================
    # Microphone and light sensor (2026-12-06, Norman; docs/research/microphone-and-light-sensor.md)
    # ======================================================================
    # Drawn last, like R22 and U10, so that no other reference changes: U11, U12, C30, C31, R25.
    title(213.36, 271.78, "MICROPHONE (I2S) AND LIGHT SENSOR (I2C 0x29), ON +3V3_SENS")
    # ICS-43434: I2S on IO4 (SCK), IO0 (WS) and IO5 (SD) (until 2026-12-07: IO16, IO17, IO0).
    # L/R to ground: the left channel, sent
    # while WS is low. SD is driven only during its own half frame and is high impedance otherwise:
    # the datasheet asks for a 100 k pull-down on it (table 8). VDD with 0.1 uF close to the pin
    # (figure 12). On the sensor rail: the firmware stops the clocks and holds them low before it
    # switches that rail off, since the clocks must not run while VDD is off.
    u_mic = sch.add("climasense:ICS-43434", "U11", "ICS-43434", 238.76, 297.18,
                    fields={"LCSC": "C5656610", "MPN": "ICS-43434"})
    sch.label(u_mic, "4", "MIC_SCK")
    sch.label(u_mic, "1", "MIC_WS")
    sch.power(u_mic, "2", "GND")
    sch.label(u_mic, "6", "MIC_SD_SRC")
    sch.power(u_mic, "5", "+3V3_SENS")
    sch.power(u_mic, "3", "GND")
    cap_between("100nF", 266.7, 297.18, "+3V3_SENS")        # C30
    r_sd = res("100k", 281.94, 297.18)                        # R25
    sch.label_at(*r_sd.pos(1), "MIC_SD_SRC", 0)
    sch.power_at(*r_sd.pos(2), "GND", (0, 1))
    # VEML6031X00 on the sensor bus at 0x29 (fixed). Both ground pins to ground; INT is an open-drain
    # output and has no free GPIO: left open, the firmware polls. 100 nF at VDD (datasheet page 6).
    u_als = sch.add("climasense:VEML6031X00", "U12", "VEML6031X00", 330.2, 297.18,
                    fields={"LCSC": "C3678616", "MPN": "VEML6031X00"})
    sch.label(u_als, "2", "I2C_SDA")
    sch.label(u_als, "5", "I2C_SCL")
    sch.nc(u_als, "3")
    sch.power(u_als, "6", "+3V3_SENS")
    g = [sch.stub(u_als, p)[0] for p in ("1", "4")]
    sch.wire(g[0], g[1])
    sch.power_at(*g[0], "GND", (0, 1))
    cap_between("100nF", 355.6, 297.18, "+3V3_SENS")        # C31
    sch.text(213.36, 322.58,
             "U11: SD is high impedance outside its half frame: R25 pulls it low. L/R low = left channel.\\n"
             "Never run SCK and WS while +3V3_SENS is off. Sound levels only, never audio, leave the board.\\n"
             "U12: address 0x29, fixed. INT open (polled).", size=1.27)
    # USB-C source current (2026-12-08, Norman): CC1 and CC2 each through 100 kOhm to one node, which
    # IO1 reads with its ADC. Only the CC line that faces the source's pull-up Rp carries a voltage
    # (across R1 or R2, 5.1 kOhm); the other one sits at 0 V through its own Rd, so the node shows
    # about half of the active line's voltage, 0.512 of it with the other branch's 105.1 kOhm to
    # ground. The two branches load each Rd by 205 kOhm: 5.1 kOhm reads as 4.98 kOhm, inside the
    # Type-C limits for Rd. C32 (100 nF) at IO1, as Espressif asks for an ADC pin (ESP32-C6 hardware
    # design guidelines, "ADC"); the datasheet's ADC accuracy is measured with 100 nF too. It also
    # averages the Power Delivery messages on the CC line. Drawn last: R26, R27, C32.
    r_s1 = res("100k", 50.8, 81.28)                           # R26
    sch.label_at(*r_s1.pos(1), "CC1", 0)
    r_s2 = res("100k", 60.96, 81.28)                          # R27
    sch.label_at(*r_s2.pos(1), "CC2", 0)
    c_s = cap("100nF", 66.04, 91.44)                          # C32
    sch.power_at(*c_s.pos(2), "GND", (0, 1))
    a, b, c = r_s1.pos(2), r_s2.pos(2), c_s.pos(1)
    sch.wire(a, (a[0], c[1]), (b[0], c[1]))
    sch.wire((b[0], c[1]), c)
    sch.wire(b, (b[0], c[1]))
    sch.junction(b[0], c[1])
    sch.label_at(a[0], c[1], "CC_SENSE", 180)
    # C33 (2026-12-08, Norman): 100 nF at U1's supply pin, as ST draws it (DS4260 rev 7, figure 17,
    # C_BUS; section 2.3 asks for a short track from the supply to the pin). Until then the nearest
    # capacitor was C1 (22 uF), about 6 mm of track away. Drawn last, so that no other reference
    # changes.
    counters["C"] += 1                                        # C33, gone with U1's supply pin (2026-12-13)

    # Radar (2026-12-09, Norman; docs/research/radar-presence.md, "Circuit"). Drawn last: U13, R28,
    # C34, J6. One of two modules is fitted by hand on J6's footprint:
    # - LD2412 (pins 1 to 7) on RADAR_5V, which U13 switches from +5V. Its 3V3 pin stays open (it takes
    #   5 V or 3.3 V), and so does OUT: no pin is left, and the serial reports carry the same state.
    # - LD2410S (pins 8 to 12) on RADAR_3V3 (U14, restarted with the sensor rail). OT2
    #   stays open, for the same reason as OUT.
    # Both modules' TX on RADAR_TX (IO19), their RX on RADAR_RX (IO18), 115200 baud.
    # U13 is U10's part, a TPS25200 (TI SLVSCJ0F): the firmware switches the LD2412 off when the
    # source offers only USB's default current and to measure its heat; switched off it blocks reverse
    # current and pulls its output down through 480 to 625 ohm. Its EN turns on above 1.9 V and off
    # below 0.6 V (5.5), so IO3 drives it; R15 holds it low in reset. R28 sets its limit to 238 to
    # 353 mA (TI's equation (1), 1 % resistor; 293 mA typical): the lowest above Hi-Link's "more than
    # 200 mA" for the LD2412, the highest the radar's row in the power budget. C34, 100 nF at IN, as
    # TI asks "for all applications" (8.2.2.2, 8.4.1). C35, 22 uF at OUT, as TI draws it (figure 8-2),
    # since the risk review of 2026-12-09 (Norman): Hi-Link measured the LD2412's peak at 191.7 mA
    # (manual V1.01, figure 9, with a sampling meter), 7 % under U13's lowest limit; a spike above the
    # limit is carried by the capacitor (about 10.7 uF left at 5 V) while U13 regulates, instead of
    # browning the module out. Until then no capacitor was drawn at OUT, because the jump in the
    # input that TI's figure 8-3 shows it for cannot happen behind U10's clamp. Charging it when U13
    # switches on (2.05 ms or more) takes about 54 mA. FAULT stays open, as on U10.
    u_rsw = sch.add("climasense:TPS25200", "U13", "TPS25200DRV", 256.54, 223.52,
                    fields={"LCSC": "C128401", "MPN": "TPS25200DRVR"},
                    ref_at=(-10.16, -8.89, "left"), value_at=(0, -8.89, "left"))
    sch.power(u_rsw, "6", "+5V")
    sch.label(u_rsw, "1", "RADAR_5V")
    sch.power(u_rsw, "5", "GND")
    sch.wire(u_rsw.pos("7"), u_rsw.pos("5"))
    sch.label(u_rsw, "4", "RADAR_EN")
    sch.label(u_rsw, "2", "RADAR_ILIM")
    sch.nc(u_rsw, "3")
    r_rlim = res("330k", 287.02, 233.68)                       # R28
    sch.label_at(*r_rlim.pos(1), "RADAR_ILIM", 180)
    sch.power_at(*r_rlim.pos(2), "GND", (0, 1))
    cap_between("100nF/50V", 215.9, 220.98, "+5V")            # C34 (above 16 V since the direct-input design)
    j_r = sch.add("climasense:HLK-LD2412_LD2410S", "J6", "HLK-LD2412 or HLK-LD2410S", 345.44, 226.06,
                  in_bom=False, ref_at=(-12.7, -14.61, "left"), value_at=(-12.7, -12.07, "left"))
    sch.label(j_r, "1", "RADAR_TX")
    sch.label(j_r, "2", "RADAR_RX")
    sch.power(j_r, "3", "GND")
    sch.power(j_r, "6", "GND")
    sch.nc(j_r, "4")
    sch.label(j_r, "7", "RADAR_5V")
    sch.nc(j_r, "5")
    sch.label(j_r, "10", "RADAR_TX")
    sch.label(j_r, "11", "RADAR_RX")
    sch.power(j_r, "9", "GND")
    sch.label(j_r, "8", "RADAR_3V3")
    sch.nc(j_r, "12")
    # RADAR_5V is driven by U13's OUT, drawn passive like U10's: a power flag
    sch.wire((299.72, 213.36), (299.72, 210.82))
    sch.label_at(299.72, 213.36, "RADAR_5V", 0)
    sch.flag_at(299.72, 210.82)
    cap_net("22uF", 307.34, 236.22, "RADAR_5V")              # C35
    sch.text(213.36, 254.0,
             "J6: fit ONE module by hand, the LD2412 (pins 1-7) or the LD2410S (pins 8-12).\\n"
             "U13 limits the LD2412's 5 V to 238-353 mA (R28); off while RADAR_EN is low (R15).\\n"
             "Never drive RADAR_RX high while the fitted module's supply is off.", size=1.27)
    # Series resistors in the microphone's clock and word select (2026-12-09, Norman), drawn last
    # so that no other reference changes: R29 in SCK, R30 in WS. Both lines run some 115 mm to the
    # microphone; TDK calls 20 to 100 ohm at the driver "often useful" on lines of a few inches or
    # more (docs/research/microphone-and-light-sensor.md, "Series resistors"). 100 ohm since the
    # pre-order check of 2026-12-12 (33 ohm before): the lines are 100 to 146 ohm, not 85 to 100 (a
    # field solution of the bundle's cross-section: the lower end with the neighbours held, the upper
    # with MIC_SD tri-stated beside SCK), and Espressif gives the pin's resistance for drive strength
    # 3 alone (16.5 ohm; ESP32-C6 datasheet 1.6, table 5-4). With 33 ohm the source met the line only
    # at its lower end and only if strength 1 is 66 ohm; at the default strength the far end went
    # beyond the microphone's VDD + 0.3 V (DS-000069, table 6). With 100 ohm the source is at or above
    # the line at the firmware's strength 1, so the edge arrives once and stays at the rail; at the
    # default strength the peak stays at or below about 3.45 V; at the strongest (16.5 ohm) an ideal
    # step reaches 3.67 V at the line's upper end (under 3.6 V only up to 140 ohm): never strength 3
    # on these two pins (corrected 2026-12-12 after the check's third red team; "at any strength at
    # or below 3.5 V" before). The edge at the microphone takes 10 ns at most against the 25 ns
    # allowed (table 5). R30 sits 2 mm from pin 8, R29 on the top layer 12 mm along SCK's line, where
    # the bundle has room.
    for net, y in (("MIC_SCK", 306.07), ("MIC_WS", 313.69)):
        r = res("100R", 210.82, y, horizontal=True)
        sch.label_at(*r.pos(1), net + "_MCU", 180)
        sch.label_at(*r.pos(2), net, 0)
    # C36 and R31, the damped capacitor on +5V of the morning of 2026-12-13, went the same day with the
    # protection switch (the USB input like Espressif's DevKit): its parts are rated for the ringing
    # instead. Their numbers stay free; C37 to C39 are the buck converter's.
    counters.update(R=31, C=39)
    # Hi-Link catalogue 2025 p. 15 asks for >300 mA for the LD2410S alone. SCD4x v1.7
    # section 2.3 limits variation from other loads to 30 mV. Switch the buck's output
    # with the same GPIO as U3. No connection between the two regulated 3.3 V rails.
    title(393.7, 203.2, "LD2410S - SWITCHED 3V3 FROM U2")
    u_low = sch.add("climasense:TPS25200", "U14", "TPS25200DRV", 436.88, 223.52,
                    fields={"LCSC": "C128401", "MPN": "TPS25200DRVR"},
                    ref_at=(-10.16, -8.89, "left"), value_at=(0, -8.89, "left"))
    sch.power(u_low, "6", "+3V3")
    sch.label(u_low, "1", "RADAR_3V3")
    sch.power(u_low, "5", "GND")
    sch.wire(u_low.pos("7"), u_low.pos("5"))
    sch.label(u_low, "4", "SENS_EN")
    sch.label(u_low, "2", "ILIM_3V3")
    sch.nc(u_low, "3")
    # TI SLVSCJ0F, eq. 1. Parallel values already on the BOM set 248.12 kOhm.
    for x, value in ((468.63, "330k"), (487.68, "1M")):
        r = res(value, x, 233.68)
        sch.label_at(*r.pos(1), "ILIM_3V3", 180)
        sch.power_at(*r.pos(2), "GND", (0, 1))
    cap_between("1uF", 401.32, 220.98, "+3V3")          # C40, TI section 8.2.2.2
    cap_net("1uF", 508.0, 236.22, "RADAR_3V3")         # C41, low ESR at OUT
    sch.wire((502.92, 213.36), (502.92, 210.82))
    sch.label_at(502.92, 213.36, "RADAR_3V3", 0)
    sch.flag_at(502.92, 210.82)
    sch.text(393.7, 254.0,
             "SENS_EN switches U3 and U14 together. Only U14 supplies J6 pin 8.\\n"
             "R32 and R33 set a nominal 390 mA limit. J6 pin 7 remains on U13.", size=1.27)
    # Use a separate strip at the bottom of the A2 sheet. Preserve existing references.
    assert counters == {"C": 41, "R": 33}
    title(20.32, 340.36, "USB INPUT PROTECTION - POWER GOOD ENABLES THE 3V3 CONVERTER")
    u = sch.add("climasense:TPS259474L", "U15", "TPS259474LRPWR", 76.2, 368.3,
                fields={"LCSC": "C2864845", "MPN": "TPS259474LRPWR"},
                ref_at=(-12.7, -12.7, "left"), value_at=(0, -12.7, "left"))
    for pin, signal in (("1","IN_UV"), ("2","IN_OV"), ("3","BUCK_EN"), ("4","PG_SENSE"),
                        ("5","VBUS"), ("7","IN_SLEW"), ("9","IN_LIM")):
        sch.label(u, pin, signal)
    sch.power(u, "6", "+5V")
    sch.power(u, "8", "GND")
    sch.label(u, "10", "IN_TIMER")  # C50 (2026-12-25); open until then, for the shortest blanking
    direct = cap("4.7uF/50V", 30.48, 360.68, package="soft")
    sch.label_at(*direct.pos(1), "VBUS", 90)
    for x, rail, a, b, signal in (
            (129.54, "UV_MID", "196k", "150k", "IN_UV"),
            (160.02, "VBUS", "43k", "10k", "IN_OV"),
            (190.5, "+5V", "26.1k", "10k", "PG_SENSE"),
            (220.98, "+5V", "47k", "33k", "BUCK_EN")):
        top, bottom = res(a,x,360.68), res(b,x,375.92)
        if rail in ("VBUS", "UV_MID"):
            sch.label_at(*top.pos(1), rail, 90)
        else:
            sch.power_at(*top.pos(1), rail, (0,-1))
        sch.wire(top.pos(2), (x,368.3), bottom.pos(1))
        sch.label_at(x,368.3,signal,180)
        sch.power_at(*bottom.pos(2),"GND",(0,1))
    limit = res("1.65k", 251.46, 373.38)
    sch.label_at(*limit.pos(1),"IN_LIM",90)
    sch.power_at(*limit.pos(2),"GND",(0,1))
    slew = res("100R",281.94,360.68)
    sch.label_at(*slew.pos(1),"IN_SLEW",90)
    cd = cap("10nF/50V",281.94,375.92)
    sch.wire(slew.pos(2),cd.pos(1))
    sch.label_at(*cd.pos(1),"SLEW_CAP",180)
    sch.power_at(*cd.pos(2),"GND",(0,1))
    cap_between("4.7uF/50V",312.42,369.57,"+5V")
    clamp = sch.add("Diode:MBR0530", "D5", "MBR0530", 342.9, 369.57, 270,
                    ref_at=(3.81,-1.27,"left"), value_at=(3.81,1.27,"left"),
                    fields={"LCSC":"C82046", "MPN":"MBR0530T1G"})
    sch.power_at(*clamp.pos(1),"+5V",(0,-1))
    sch.power_at(*clamp.pos(2),"GND",(0,1))
    # Keep 392k total above EN. The resistor pair in the damping leg shares pulse energy.
    upper = res("196k", 378.46, 368.3)
    sch.label_at(*upper.pos(1), "VBUS", 90)
    sch.label_at(*upper.pos(2), "UV_MID", 270)
    for x in (419.1, 444.5):
        damping = res("1R", x, 360.68)
        sch.label_at(*damping.pos(1), "VBUS", 90)
        sch.wire(damping.pos(2), (x, 368.3))
    sch.wire((419.1, 368.3), (444.5, 368.3))
    sch.label_at(419.1, 368.3, "USB_DAMP", 180)
    dc = cap("4.7uF/50V", 444.5, 375.92, package="soft")
    sch.wire((444.5, 368.3), dc.pos(1))
    # Keep both midpoints floating so a single capacitor short leaves a DC block.
    for first, second, name in (
            (direct, cap("4.7uF/50V", 30.48, 375.92, package="soft"), "IN_PAIR"),
            (dc, cap("4.7uF/50V", 444.5, 388.62, package="soft"), "DAMP_PAIR")):
        sch.wire(first.pos(2), second.pos(1))
        sch.label_at(*second.pos(1), name, 180)
        sch.power_at(*second.pos(2), "GND", (0, 1))
    sch.text(20.32, 393.7, "TP1 measures raw USB. U15 latches off on overload. R42 sets the nominal 2 A trip.", size=1.27)
    # See docs/research/rev-2.0-recovery.md for polarity, leakage and threshold margins.
    sch.power_at(*c_reset.pos(1), "+3V3", (0, -1))
    # D6 since 2026-12-24 PMEG3020EP (C513108; before PMEG3050EP, C50603, same SOD128 land, height and
    # marking bar): warm, it leaks about two fifths as much. With three times the typical leakage a hot
    # start lifts the 3.3 V rail over 3.6 V at about 67 C instead of 53 C. It drops about 26 mV more, so
    # at switch-off the output stands up to 257 mV above the input at 15 C by the study's model with the
    # typical curve (286 mV at 0 C); TI asks for at most 300. PMEG4050EP leaks far less and passes 300 mV
    # in every case (docs/decisions.md, 2026-12-24).
    discharge = sch.add("Device:D_Schottky", "D6", "PMEG3020EP", 463.55, 356.87, 270,
                        footprint="climasense:Nexperia_SOD128",
                        ref_at=(3.81,-1.27,"left"), value_at=(3.81,1.27,"left"),
                        fields={"LCSC": "C513108", "MPN": "PMEG3020EP,115"})
    sch.power(discharge, "1", "+5V")
    sch.power(discharge, "2", "+3V3")
    reset = sch.add("climasense:TLV803EA30", "U16", "TLV803EA30DBZR", 514.35, 356.87,
                    fields={"LCSC": "C5218924", "MPN": "TLV803EA30DBZR"})
    sch.power(reset, "3", "+3V3")
    sch.power(reset, "1", "GND")
    sch.label(reset, "2", "RESET")
    # R47 damps the data edge at U11. R25 stays on the source side, TP14 on the MCU side.
    data = res("100R", 260.35, 313.69, horizontal=True)
    sch.label_at(*data.pos(1), "MIC_SD", 180)
    sch.label_at(*data.pos(2), "MIC_SD_SRC", 0)

    # R51 and R52 (2026-12-24, review finding F76): 330 ohm in each of the radar's serial lines, beside
    # the processor's pins. RADAR_RX runs along the board's top edge behind the case's vents, and neither
    # line has a surge part; the resistors limit what a discharge drives into IO18 and IO19, and to 10 mA
    # what IO18 can feed into a module whose supply is off (3.3 V / 330 ohm; the firmware's rule stays).
    # At 115200 baud a bit lasts 8.7 us; 330 ohm with 50 pF is 17 ns. The chip's weak pull-up (45 kohm
    # typical) lifts a received low by 24 mV. 330 ohm is R9's part. R48 to R50 were parts of circuits
    # that were studied or taken out again, so their numbers stay free.
    counters["R"] = 50
    for net, y in (("RADAR_RX", 248.92), ("RADAR_TX", 256.54)):
        r = res("330R", 345.44, y, horizontal=True)
        sch.label_at(*r.pos(1), net + "_MCU", 180)
        sch.label_at(*r.pos(2), net, 0)

    # C48 and R53 (2026-12-24, layout review of the review-fix run): 10 nF from EN to ground beside the
    # module's pin, because EN is 50 mm of track from there to the reset switch, and 750 ohm between that
    # track and the parts that pull it low, U16 and SW1. Without R53 the capacitor would drive well over
    # U16's 20 mA (TLV803E, SLVSES2J p. 6, absolute maximum) at every power-down; with it the pulse is at
    # most 3.43 V / 742 ohm = 4.6 mA, inside the 5 mA TI recommends (330 ohm and 10.4 mA until 2026-12-25). 10 nF, not the
    # 100 nF first chosen (red team, same day): in a steep fall of the rail EN is low 15 to 21 us later than
    # without a capacitor, with 100 nF and 330 ohm it was 74 to 138 us and the module ran on below its flash's 2.7 V
    # (docs/research/rev-2.0-reset.py). EN is low at 0.26 V, 0.52 V with U16's full 0.3 V, against the
    # module's limit of 0.25 x VDD, and rises to 0.75 x VDD in 0.10 to 0.18 ms after U16's 130 to 270 ms.
    # Espressif's reference circuit has this resistor's place (R2 beside SW1, module data sheet v1.4,
    # figure 9-1, drawn as 0 ohm). 10 nF is the part of C39 and C43.
    reset_cap = cap("10nF/50V", 71.12, 114.30)
    sch.label_at(*reset_cap.pos(1), "EN", 90)
    sch.power_at(*reset_cap.pos(2), "GND", (0, 1))
    assert counters["C"] == 48
    r = res("750R", 345.44, 264.16, horizontal=True)
    sch.label_at(*r.pos(1), "EN", 180)
    sch.label_at(*r.pos(2), "RESET", 0)
    assert counters["R"] == 53

    # C49 and C50 (2026-12-25, Norman, after a to-scale picture): the processor reads the board's input
    # current at U15's ILM pin through R22 and can trip U15 by driving IO2 high.
    # - Reading. ILM sources 165 / 182 / 200 uA per A (TI SLVSFC9C 6.5, from 0.5 A up) into R42, 1.65 kOhm:
    #   0.30 V per A. TI allows an ADC on ILM (8.2.1) but under 50 pF; R22 at U15 keeps the 56 mm of track
    #   and C49 away from the pin. C49, 100 nF at IO2, is Espressif's capacitor for an ADC input
    #   (hardware design guidelines, "ADC").
    # - Trip. IO2 high puts 0.86 V on ILM without load, above the breaker's 0.61 V (0.54 to 0.66 V) and below
    #   the 1.22 V of its fast trip up to about 1.6 A (1.3 A at the worst). By TI's figure 7-3 the timer then
    #   sets the latch; table 7-3 calls an open ILM pin "not latched". To be tested on the first board.
    # - C50, 1 nF at ITIMER: 0.46 to 1.6 ms (TI eq. 6) before an overcurrent trips. It rides through the
    #   recharge peak after a short break of USB (1.6 to 3.4 A for 6 to 20 us, finding F248) and through a
    #   glitch on IO2. TI's example has 2.2 nF, which JLCPCB lists in 0402 as extended parts only.
    # - The limit stays 1.80 / 2.03 / 2.20 A with IO2 as an input. If IO2 is driven or shorted low R22 lies
    #   parallel to R42: 2.4 / 2.7 / 3.0 A.
    adc = cap("100nF", 45.72, 195.58)
    sch.label_at(*adc.pos(1), "BOARD_ID", 90)
    sch.power_at(*adc.pos(2), "GND", (0, 1))
    blank = cap("1nF/50V", 266.7, 388.62)
    sch.label_at(*blank.pos(1), "IN_TIMER", 90)
    sch.power_at(*blank.pos(2), "GND", (0, 1))
    assert counters["C"] == 50

    # Local probe pair for the display switch current, separate from total booster input.
    tp = sch.add("Connector:TestPoint", "TP29", "EPD_RESE", 444.50, 119.38,
                 footprint="TestPoint:TestPoint_Pad_D1.0mm", in_bom=False)
    sch.label(tp, "1", "EPD_RESE")
    tp = sch.add("Connector:TestPoint", "TP30", "GND", 459.74, 119.38,
                 footprint="TestPoint:TestPoint_Pad_D1.0mm", in_bom=False)
    sch.power(tp, "1", "GND")
    # The fuse F1's far side (2026-12-19): with TP2 on the rail it shows the fuse's resistance without
    # power and the voltage across it while the display refreshes, from the back, the panel in place.
    tp = sch.add("Connector:TestPoint", "TP31", "EPD_3V3F", 474.98, 119.38,
                 footprint="TestPoint:TestPoint_Pad_D1.0mm", in_bom=False)
    sch.label(tp, "1", "EPD_3V3F")
    # 5 V behind the USB breaker and the module's reset line on back pads (2026-12-24, review-fix, F32):
    # until then +5V was measured on a capacitor's land and EN on the reset switch's.
    tp = sch.add("Connector:TestPoint", "TP32", "+5V", 490.22, 119.38,
                 footprint="TestPoint:TestPoint_Pad_D1.0mm", in_bom=False)
    sch.power(tp, "1", "+5V")
    tp = sch.add("Connector:TestPoint", "TP33", "EN", 505.46, 119.38,
                 footprint="TestPoint:TestPoint_Pad_D1.0mm", in_bom=False)
    sch.label(tp, "1", "EN")
    # Bring-up from the back alone (2026-12-25, Norman: the board lies on its face then, no wires on the front): the
    # board's current (0.30 V per A behind R22), the USB source's advertisement, BOOT, the enable of the sensor
    # supply and the converter's enable, which U15's power-good releases. Until then they were reached on small parts' lands
    # on the front (C49, C32, R7, R21, R41), C49 only with the panel off. No pad on U15's ILM pin itself: TI allows less than 50 pF there, and CUR shows the same voltage.
    for i, (ref, net) in enumerate((("TP34", "BOARD_ID"), ("TP35", "CC_SENSE"), ("TP36", "BOOT"), ("TP37", "SENS_EN"),
                                   ("TP38", "BUCK_EN"))):
        tp = sch.add("Connector:TestPoint", ref, net, 505.46 + (i % 2) * 15.24, 132.08 + (i // 2) * 12.7,
                     footprint="TestPoint:TestPoint_Pad_D1.0mm", in_bom=False)
        sch.label(tp, "1", net)
    return sch


def main():
    lib = Library(KICAD_SYMBOL_DIR)
    symbols = project_symbols(lib)
    for s in symbols:
        lib.add_project_symbol(PROJECT, s)
    (HW / "lib").mkdir(exist_ok=True)
    (HW / "build").mkdir(exist_ok=True)
    write_symbol_lib(HW / "lib" / f"{PROJECT}.kicad_sym", symbols)

    sch = build(lib)
    nets = sch.netlist()
    (HW / f"{PROJECT}.kicad_sch").write_text(sch.render(), encoding="utf-8", newline="\n")
    (HW / "build" / "expected_netlist.json").write_text(
        json.dumps({k: sorted(map(list, v)) for k, v in sorted(nets.items())}, indent=1), encoding="utf-8")

    (HW / "sym-lib-table").write_text(
        '(sym_lib_table\n\t(version 7)\n\t(lib (name "climasense") (type "KiCad") '
        '(uri "${KIPRJMOD}/lib/climasense.kicad_sym") (options "") (descr "ClimaSense project symbols"))\n)\n',
        encoding="utf-8", newline="\n")

    pro = HW / f"{PROJECT}.kicad_pro"
    if not pro.exists():
        pro.write_text(json.dumps({
            "board": {}, "boards": [],
            "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []},
            "meta": {"filename": pro.name, "version": 3},
            "net_settings": {}, "pcbnew": {}, "schematic": {},
            "sheets": [[sch.root_uuid, "Root"]], "text_variables": {},
        }, indent=2) + "\n", encoding="utf-8", newline="\n")

    # let KiCad re-save the file so its formatting matches what the GUI writes
    if Path(KICAD_CLI).exists():
        subprocess.run([KICAD_CLI, "sch", "upgrade", "--force", str(HW / f"{PROJECT}.kicad_sch")],
                       check=True, capture_output=True)
    else:
        print(f"note: kicad-cli not found at {KICAD_CLI}; schematic left in generator formatting")

    print(f"{len(sch.parts)} parts, {len(nets)} nets")
    for name, members in sorted(nets.items()):
        print(f"  {name:12s} " + " ".join(f"{r}.{p}" for r, p in sorted(members)))


if __name__ == "__main__":
    main()
