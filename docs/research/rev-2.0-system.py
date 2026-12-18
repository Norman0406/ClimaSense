"""Read the Rev 2.0 PCB and BOM. See ../hardware/rev-2.0-system.md for assumptions.
Run with KiCad 10 Python. No board writes. --export PATH writes a proposed snapshot.
"""
import argparse
import contextlib
import csv
import difflib
import io
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys
import tempfile
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
HW = ROOT / "hardware/rev-2.0"
REGISTER = Path(__file__).with_name("rev-2.0-lands.csv")
FOIL = .100  # mm, proposed process, not an assembler commitment
sys.path.insert(0, str(HW / "tools"))
import list_pads  # disables wx assertions before importing pcbnew


def read_board():
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "pads.json"
        with patch.object(sys, "argv", ["list_pads", "--json=" + str(out)]), \
                patch.object(list_pads, "STENCIL", FOIL), contextlib.redirect_stdout(io.StringIO()):
            if list_pads.main():
                raise RuntimeError("pad extraction failed")
        return json.loads(out.read_text(encoding="utf8"))


def register(pads, *, full=False):
    bom = {}
    with (HW / "fab/climasense-2.0-bom.csv").open(encoding="utf-8-sig") as stream:
        for mpn, refs, fp, code in list(csv.reader(stream))[1:]:
            for ref in refs.split(","):
                ref = ref.strip()
                if ref in bom:
                    raise ValueError("Duplicate BOM placement " + ref)
                bom[ref] = (mpn, code, fp)
    missing = bom.keys() - {p["ref"] for p in pads}
    if missing:
        raise ValueError(f"BOM parts absent from board: {sorted(missing)}")
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    keys = "value footprint fp_x fp_y fp_rot side pad net type shape local_x local_y pad_rot size_x size_y drill copper_area mask_margin mask_x mask_y paste_x paste_y paste_area area_ratio".split()
    writer.writerow(["ref", "mpn", "lcsc", "bom_footprint", *keys, "foil_mm", "paste_mm3",
                     "copper_bbox", "mask_bbox", "paste_bbox", "shape_id"])
    for p in pads:
        ref = p["ref"]
        if not full and not ref.startswith(("U", "J", "SW", "D", "L", "Q")):
            continue
        volume = round(p["paste_area"] * FOIL, 6) if "paste_area" in p else ""
        layers = ("copper", "mask", "paste")
        shape = json.dumps([p.get(layer + "_poly") for layer in layers])
        writer.writerow([ref, *bom.get(ref, ("", "", "")), *(p.get(k, "") for k in keys), FOIL, volume,
                         *(p.get(layer + "_bbox", "") for layer in layers), hashlib.sha256(shape.encode()).hexdigest()[:16]])
    return buf.getvalue()


def pin_check(pads):
    # ESP32-C6-WROOM-1 v1.4 table 3-1. Order is module pins 4..27, excluding NC 22.
    gpio = [4, 5, 6, 7, 0, 1, 8, 10, 11, 12, 13, 9, 18, 19, 20, 21, 22, 23, 15, 17, 16, 3, 2]
    fields = ("mic_sck mic_sd epd_busy i2c_sens_scl mic_ws cc_sense epd_rst sens_en i2c_sens_sda "
              "usb_dn usb_dp button radar_tx radar_rx epd_en_n led_g led_r led_b epd_sck epd_cs epd_mosi radar_en id").split()
    nets = ("MIC_SCK_MCU MIC_SD EPD_BUSY I2C_SCL MIC_WS_MCU CC_SENSE EPD_RST SENS_EN I2C_SDA "
            "USB_DN USB_DP BOOT RADAR_RX RADAR_TX EPD_EN_N LED_G LED_R LED_B EPD_SCK EPD_CS EPD_MOSI RADAR_EN BOARD_ID").split()
    text = (ROOT / "firmware/components/board/include/board/pins.h").read_text(encoding="utf8")
    block = text.split("PinMap kPinsRev2_0{")[1].split("};")[0]
    cfg = {k: int(v) for k, v in re.findall(r"\.(\w+)\s*=\s*(\d+)", block)}
    cfg.update(id=int(re.search(r"kBoardIdPin\s*=\s*(\d+)", text)[1]), usb_dn=12, usb_dp=13)
    actual = {int(p["pad"]): p["net"].lstrip("/") for p in pads if p["ref"] == "U4" and p["pad"].isdigit()}
    for pad, io_num, field, name in zip([*range(4, 22), *range(23, 28)], gpio, fields, nets, strict=True):
        if actual.get(pad) != name or cfg.get(field) != io_num:
            raise ValueError(f"Reconcile U4.{pad} {name} with {field} GPIO{io_num}")
    print(len(fields), "signal assignments including native USB and ID")


def check_roles(by_ref):
    # A source/drain swap defeats isolation even if both nets are present.
    for ref, expected in {
        "Q2": {1: "EPD_GATE", 2: "+3V3", 3: "EPD_BOOST"},
        "J5": {8: "+3V3", 11: "GND", 14: "EPD_MOSI", 15: "+3V3", 16: "+3V3"},
        "L2": {1: "EPD_BOOST", 2: "EPD_SW"},
        "TP2": {1: "+3V3"}, "TP11": {1: "EPD_EN_N"},
    }.items():
        actual = {str(row["pad"]): row["net"].lstrip("/") for row in by_ref[ref]}
        for pin, net in expected.items():
            if actual.get(str(pin)) != net:
                raise ValueError(f"Expected {ref}.{pin} on {net}")
    # Electrical assumptions used in the register, independent of vendor and package.
    for ref, value, pair in (
        ("R3", "470R", "+3V3 BUCK_FB"), ("R4", "150R", "BUCK_FB GND"),
        ("R12", "4.7k", "+3V3_SENS I2C_SDA"), ("R13", "4.7k", "+3V3_SENS I2C_SCL"),
        ("R14", "4.7R", "+3V3_SENS SGP_VDD"), ("C11", "1uF", "SGP_VDD GND"),
        ("R15", "100k", "RADAR_EN GND"), ("R20", "100k", "+3V3 EPD_CS"),
        ("R21", "100k", "SENS_EN GND"), ("R22", "4.7k", "BOARD_ID GND"),
        ("R25", "100k", "MIC_SD_SRC GND"), ("R47", "100R", "MIC_SD MIC_SD_SRC"),
        ("R48", "47k", "+3V3 EPD_GATE"), ("R49", "3.3k", "EPD_GATE EPD_EN_N"),
        ("C48", "470nF/25V", "+3V3 EPD_GATE"), ("C25", "4.7uF/25V", "EPD_BOOST GND"),
        ("R29", "100R", "MIC_SCK_MCU MIC_SCK"),
        ("R30", "100R", "MIC_WS_MCU MIC_WS"), ("R38", "26.1k", "+5V PG_SENSE"),
        ("R39", "10k", "PG_SENSE GND"), ("R40", "47k", "+5V BUCK_EN"),
        ("R41", "33k", "BUCK_EN GND"), ("R42", "1.65k", "IN_LIM GND"),
        ("R45", "1R", "VBUS USB_DAMP"), ("R46", "1R", "VBUS USB_DAMP"),
        ("C42", "4.7uF/50V", "VBUS IN_PAIR"), ("C46", "4.7uF/50V", "IN_PAIR GND"),
        ("C45", "4.7uF/50V", "USB_DAMP DAMP_PAIR"), ("C47", "4.7uF/50V", "DAMP_PAIR GND"),
    ):
        rows = by_ref.get(ref, [])
        if sorted(p["net"].lstrip("/") for p in rows) != sorted(pair.split()) or rows[0]["value"] != value:
            raise ValueError(f"Review circuit assumption for {ref}: expected {value} across {pair}")


def compare_options():
    # Evaluate both rail corners, both efficiency screens and all supported population cases.
    # 500 mA is a hypothetical display step, never a component rating.
    power = runpy.run_path(str(Path(__file__).with_name("rev-2.0-fuse-budget.py")))
    for module in ("bare", "3V3", "5V"):
        limit = 1500 if module == "bare" else power["trips"][1650][0]/1.016
        for added in (0, 5.4):  # extra mA on main, receiver plus divider sensitivity
            ceilings = []
            for v in (3.3857, 3.463):
                for vin, eff, bias in ((4.25, .82, 0), (3.868, .80, 10)):
                    demand = power["demand"]("provisioning", module, vin, v, eff)
                    overhead = v/(.620*.9975) + .0012 + added
                    ceilings.append(500 + (limit-demand-bias)*vin*eff/v - overhead)
            print(module, "extra mA", added, "worst screened display allowance mA", round(min(ceilings), 2))


def screens(pads):
    by_ref = {}
    for p in pads:
        by_ref.setdefault(p["ref"], []).append(p)
    check_roles(by_ref)
    compare_options()
    caps = {}
    for ref, rows in by_ref.items():
        if not re.fullmatch("C[0-9]+", ref):
            continue
        number, unit = re.fullmatch(r"([\d.]+)([nu])F(?:/.*)?", rows[0]["value"]).groups()
        node = " to ".join(sorted(p["net"].lstrip("/") for p in rows if p["net"] != "GND"))
        caps[node] = caps.get(node, 0) + float(number) * (.001 if unit == "n" else 1)
    print("Nominal uF by node or floating pair", {k: round(v, 4) for k, v in sorted(caps.items())})
    # A third terminal at either midpoint invalidates the series and fault model.
    for node, pair in (("IN_PAIR", {"C42", "C46"}), ("DAMP_PAIR", {"C45", "C47"})):
        if {p["ref"] for p in pads if p["net"].lstrip("/") == node} != pair:
            raise ValueError(f"Unexpected connection at {node}")
    direct, damped = caps["IN_PAIR"], caps["DAMP_PAIR"]
    other = caps.get("VBUS", 0) + caps.get("USB_DAMP", 0)
    for case, a, b in (("healthy", 2, 2), ("direct short", 1, 2), ("damped short", 2, 1)):
        nominal = direct/a + damped/b + other
        upper = nominal * 1.10 * 1.15
        print(case, "USB ceramics nominal / upper uF, residual to 10 uF",
              *(round(x, 4) for x in (nominal, upper, 10-upper)))
        if case == "healthy" and upper >= 10:
            raise ValueError("No margin for other exposed capacitance")
    apertures = [p for p in pads if p.get("area_ratio")]
    for thickness in (FOIL, .12):
        worst = min(apertures, key=lambda p: p["area_ratio"])
        ratio = worst["area_ratio"] * FOIL / thickness
        print(f"{len(apertures)} paste rows, {thickness:.3f} mm foil minimum area ratio {ratio:.3f} at {worst['ref']}, target >=0.66")
    # Compare necessary conditions, not a pass for the entire board.
    print("Direct mic main/island ratio must be >=", .35/.25, "and <=", .65/.75)
    for main, island in [(3.3, 3.3), (3.15, 3.3495), (3.463, 3.2505)]:
        print("Main/island V", main, island, "mV margin SCD low, BMP low, bus high, mic high/low, clock high/low",
              [round(1000*x, 1) for x in (.25*main-.66, .25*main-.20*island, island-.75*main,
                                          .65*island-.75*main, .25*main-.35*island,
                                          .8*main-.7*island, .3*island-.1*main)])
    # Reducing pull-up resistance improves off-state voltage but costs sink current.
    for r in (4700, 3300, 2200):
        print(r, "ohm: max pF at 1 us, mA at zero, off-state uA at 0.30 V",
              round(min(400, 1e6/(.8473*1.016*r)), 1), round(3349.5/(.984*r), 3), round(3e5/(r*1.016), 2))
    # Linear full-rail equivalent. The SHT45 constraint is local to its operating range.
    c = caps["+3V3_SENS"] + caps["SGP_VDD"]
    print("Island linear ramp at 20 V/ms: 10-90% ms, capacitive mA, remaining mA before load",
          .8*3.3/20, round(c*20, 2), round(300-c*20, 2))
    bounds = runpy.run_path(str(Path(__file__).with_name("rev-2.0-hardware-bounds.py")))
    bounds["verify_bom"]()
    for key in ("cc", "input_limits", "loads", "assembly"):
        bounds[key]()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", type=Path, help="write a separate candidate CSV for comparison")
    parser.add_argument("--all-pads", action="store_true", help="include passives and test pads in export")
    args = parser.parse_args()
    if args.all_pads and not args.export:
        parser.error("--all-pads requires --export")
    pads = read_board()
    snapshot = register(pads, full=args.all_pads)
    if args.export:
        with args.export.open("x", encoding="utf8", newline="") as out:
            out.write(snapshot)
        return
    baseline = REGISTER.read_text(encoding="utf8")
    if baseline != snapshot:
        delta = difflib.unified_diff(baseline.splitlines(), snapshot.splitlines(), n=0)
        print("\n".join(list(delta)[:18]))
        raise SystemExit("Register stale. Review changed parts and dependent limits before using the screens.")
    pin_check(pads)
    screens(pads)
    print("Screens only. Unbounded cases and release holds remain in rev-2.0-system.md.")


if __name__ == "__main__":
    main()
