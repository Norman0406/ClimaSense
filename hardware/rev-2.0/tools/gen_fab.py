"""Write the files JLCPCB needs to make and assemble the board, into hardware/rev-2.0/fab/:

  climasense-<rev>-gerbers.zip   copper, mask, paste, silkscreen, outline and drill files
  climasense-<rev>-bom.csv       one line per part type, with the JLCPCB (LCSC) part number
  climasense-<rev>-cpl.csv       where each part goes and how it is turned

Run it with the normal Python:  python hardware/rev-2.0/tools/gen_fab.py
It first runs check_pcb.py and refuses to write anything if the board does not pass
(--no-check skips that).

The placement file is not KiCad's position file as it is. JLCPCB turns and centres each part
as its own footprint for that part number is drawn, and for a few parts that differs from
KiCad's footprint. CORRECTIONS holds those differences. They were measured on 2026-11-19 by
laying the pads of JLCPCB's footprint (EasyEDA data of the part number) over ours; all other
parts on the board agreed without correction. JLCPCB's order page shows the parts placed on
the board before you pay: check there that pin 1 of every chip is where the silkscreen
shows it (see docs/hardware/ordering.md).

In JLCPCB's review of the revision 1.0 order (2026-11-23) the engineer changed the placement of two
part types. What this table does with each:
  - SOT-23-5 (C404027): JLCPCB has two drawings of this part, a quarter turn apart: the EasyEDA data
    of the part number with pins 1-2-3 up the right side ("...-BR"), and its assembly data with them
    along the bottom ("...-BL"). Revision 1.0's file carried the value that fits the first (KiCad's
    angle plus 180); the engineer added a quarter turn (270 to 0) without turning the parts, and the
    boards came right. This table carries revision 1.0's 180 again (2026-12-13, Norman): the order
    page draws its first placement picture from the file by the published drawing (read that day in
    the 1.0 order's record: the picture from our file and the engineer's corrected one both show the
    parts on their pads), and how a file that already carries the engineer's value is treated is not
    known. Until then the table had 270, the engineer's value at once, and the first picture would
    have shown U3 a quarter turn off. Expect the engineer to add the quarter turn again (U3: 90 to
    180); the picture in "Confirm Parts Placement" decides (docs/hardware/ordering.md).
  - USB-C connector: the engineer put its centre 0.064 mm nearer the board edge. (Revision 2.0 no longer
    uses that value: since 2026-12-11 J1's centre puts the pegs of JLCPCB's drawing into our peg holes,
    see the comment at its line in CORRECTIONS.)
"""
import csv
import math
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

HW = Path(__file__).resolve().parent.parent
KICAD_CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
PCB = HW / "climasense.kicad_pcb"
SCH = HW / "climasense.kicad_sch"
OUT = HW / "fab"
NAME = "climasense-2.0"
LAYERS = "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts"

# KiCad footprint -> (degrees to add to the rotation, where JLCPCB's part centre lies in the
# footprint's own frame: x to the right, y down, in mm, footprint not rotated)
CORRECTIONS = {
    # EasyEDA 2026-12-15. C50603 pin 1 starts left of centre, C5218924
    # pin 1 starts bottom right. Both project footprints are drawn as placed.
    "D6": (90, (0.0, 0.0)),
    "U16": (90, (0.0, 0.0)),
    # U1 is TI's TPD2E2U06 in SC70-3 since 2026-12-13 (C1855726; ST's SOT-23-6 before, 270 here). Its
    # line is by reference, ahead of Q1's SOT-323 line below. Measured 2026-12-13 on JLCPCB's drawing
    # ("SC-70-3_L2.0-W1.3-P0.65-LS2.1-BL"): it has pins 1 and 2 along its lower edge, ours has them on the
    # left; turned by 270 every pin lands on ours of its number, origin in the middle (its rows 1.9 mm
    # apart, TI's lands 2.2: each 0.15 mm off, the mean 0). A "...-BL" drawing: only the placement
    # preview shows whether the data JLCPCB places by agrees with it.
    "U1": (270, (0.0, 0.0)),                                            # U1  (C1855726)
    # U2 is TI's TPS62932 in SOT-583-8 since 2026-12-13 (C3032935). Measured the same day on JLCPCB's
    # drawing ("SMD-8_L2.1-W1.2-P0.50-LS1.6-BL"): pins 1 to 4 along its lower edge, ours down the left
    # side; turned by 270 every pin lands on ours of its number, origin in the middle (its rows 1.26 mm
    # apart, TI's lands 1.48: each 0.11 mm off along the pad, the mean 0). Without this line the file
    # would carry KiCad's angle and the part would sit a quarter turn off. Placement preview as for U1.
    "U2": (270, (0.0, 0.0)),                                            # U2  (C3032935)
    # U3 is SG Micro's SGM2210-3.3 since 2026-12-14 (C5151474; the SGM2211-3.3, C3294707, from 2026-12-13),
    # in the same SOT-23-5 with the same pins. JLCPCB draws this number in another footprint than the
    # SGM2211's ("SOT-23-5_L2.9-W1.6-P0.95-LS2.8-BL", the SGM2211's "...-BR"): measured the same day with
    # check_fab.py, only a turn of 270 lays each of its pads on ours of the same number (0 and 180 put
    # pad 2 on none, 90 likewise); its rows are 2.2 mm apart against SG Micro's 2.59, each pad 0.195 mm off
    # along its length, the part 0.039. 180 until then, revision 1.0's value for the TLV75533P (C404027).
    "SOT-23-5": (270, (0.0, 0.0)),                                      # U3  (C5151474)
    # KiCad's origin is in the connector's opening, JLCPCB's in the middle of its pads. Since 2026-12-11
    # the value puts the two pegs of JLCPCB's drawing into our two peg holes (2.60 mm from our origin,
    # 1.206 from JLCPCB's): the pegs and the shell's legs are what seats the connector, and our contact
    # lands are HRO's since that day, 0.198 mm nearer the pegs than those of JLCPCB's drawing, so the
    # lands are no measure of the part's place any more. Until then -1.507, the value JLCPCB's engineer
    # set in revision 1.0's order, a fit between KiCad's lands (0.064 mm off) and the pegs (0.113 mm).
    "USB_C_Receptacle_HRO_TYPE-C-31-M-12": (0, (0.0, -1.394)),          # J1  (C165948)
    # our origin is the middle of the module, JLCPCB's the middle of its pads (no antenna)
    "ESP32-C6-WROOM-1": (0, (0.0, 2.995)),                              # U4  (C5366877)
    # Revision 2.0's new parts, measured the same way on 2026-11-23. All others (the Schottky
    # diodes, the 47 uH inductor, the 0603 and 0805 capacitors) agree without correction.
    # The EasyEDA data of this part number draws the SOT-323 turned by half a turn: its single
    # pin (3, drain) on the left. It is a "...-BR" drawing like the SOT-23-5's, for which the data
    # JLCPCB places by turned out to be a quarter turn further (see above): not known for this part
    # until an order shows it. Like U3's, the value here fits the published drawing; if the engineer
    # adds a quarter turn to Q1's number and the picture is right, it is the other drawing again.
    # C15127 EasyEDA BR: gate below source on right, drain left. KiCad is opposite.
    "SOT-23": (180, (0.0, 0.0)),
    "SOT-323_SC-70": (180, (0.0, 0.0)),                                 # Q1  (C469327)
    # our origin is the middle of the housing, JLCPCB's the middle between the signal pads' and
    # the holding pads' centres
    "Kinghelm_KH-FPC0.5-H2.0SMT-24P-QCHF_1x24-1MP_P0.50mm": (0, (0.0, -1.125)),   # J5  (C3249999)
    # our origin is the front edge of the three terminals, JLCPCB's lies 0.075 mm in front of it
    "Alps_SKRTLBE010_SidePush": (0, (0.0, 0.075)),                      # SW1, SW2  (C127481)
    # No entry for the protection switches U10 and U13 (TI DRV package, C128401; 2026-12-06): the EasyEDA data
    # of the part number has pin 1 at the same corner as our footprint and its origin in the middle
    # (check_fab.py lays it over our pads). As with every part JLCPCB has not placed for us yet,
    # only the placement preview shows whether the data it places by agrees with that drawing.
    # The microphone U11 (TDK ICS-43434, C5656610; second pre-order check, 2026-12-07, two derivations
    # made independently of each other): the EasyEDA data of the part number ("MIC-SMD_6P-L3.5-W2.7-
    # P0.90-BL") draws the part a quarter turn from ours, its sound port towards +x; every one of its
    # pads lands on ours with the same number (worst 0.006 mm) when it is turned by 270 and its origin
    # lies 0.077 mm from the package's middle towards the pin rows. Without this entry the file would
    # carry 0 and JLCPCB would place the microphone a quarter turn off. A "...-BL" drawing: only the
    # placement preview shows whether the data JLCPCB places by agrees with it.
    "TDK_InvenSense_LGA-6_3.5x2.65mm_ICS-43434": (270, (0.0, -0.077)),  # U11  (C5656610)
    # No entry for the light sensor U12 (Vishay VEML6031X00, C3678616): the EasyEDA data has the same
    # six lands, numbering and orientation as ours, origin in the middle.
}


def cli(*args):
    r = subprocess.run([KICAD_CLI, *map(str, args)], capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"kicad-cli {' '.join(map(str, args[:3]))} failed:\n{r.stdout}\n{r.stderr}")


def turn(p, deg):
    """Rotate counter-clockwise as seen on screen (KiCad's sense), with y pointing down."""
    a = math.radians(deg)
    return (p[0] * math.cos(a) + p[1] * math.sin(a), -p[0] * math.sin(a) + p[1] * math.cos(a))


def main():
    if "--no-check" not in sys.argv:
        r = subprocess.run([sys.executable, str(HW / "tools" / "check_pcb.py"), "--require-routed"])
        if r.returncode != 0:
            raise SystemExit("The board does not pass check_pcb.py - no order files written.")

    if OUT.exists():
        shutil.rmtree(OUT)
    gerbers = OUT / "gerbers"
    gerbers.mkdir(parents=True)

    # --- board: Gerbers and drill files, zipped ------------------------------
    cli("pcb", "export", "gerbers", "--output", str(gerbers) + "/", "--layers", LAYERS,
        "--subtract-soldermask", "--check-zones", "--no-x2", "--no-netlist", PCB)
    cli("pcb", "export", "drill", "--output", str(gerbers) + "/", "--format", "excellon", "--drill-origin", "absolute",
        "--excellon-units", "mm", "--excellon-zeros-format", "decimal", "--excellon-oval-format", "alternate",
        "--excellon-separate-th", PCB)
    for junk in gerbers.glob("*.gbrjob"):
        junk.unlink()
    files = sorted(gerbers.iterdir())
    archive = OUT / f"{NAME}-gerbers.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f.name)

    # --- parts list ----------------------------------------------------------
    bom = OUT / f"{NAME}-bom.csv"
    # one line per JLCPCB part number; the comment is the manufacturer's part number
    cli("sch", "export", "bom", "--output", bom, "--fields", "MPN,Reference,Footprint,LCSC",
        "--labels", "Comment,Designator,Footprint,LCSC Part #", "--group-by", "LCSC",
        "--ref-range-delimiter", "", "--exclude-dnp", SCH)
    with open(bom, newline="", encoding="utf-8") as f:
        lines = list(csv.DictReader(f))
    missing = [row["Designator"] for row in lines if not row["LCSC Part #"].strip()]
    if missing:
        raise SystemExit(f"parts without a JLCPCB number: {missing}")
    in_bom = {ref for row in lines for ref in row["Designator"].split(",")}

    # --- placement -----------------------------------------------------------
    raw = OUT / "kicad-pos.csv"
    cli("pcb", "export", "pos", "--output", raw, "--format", "csv", "--units", "mm", "--side", "both", "--exclude-dnp", PCB)
    with open(raw, newline="", encoding="utf-8") as f:
        placed = list(csv.DictReader(f))
    raw.unlink()
    cpl = OUT / f"{NAME}-cpl.csv"
    corrected, seen = [], set()
    with open(cpl, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for row in sorted(placed, key=lambda r: (r["Ref"].rstrip("0123456789"), int("0" + "".join(c for c in r["Ref"] if c.isdigit())))):
            ref = row["Ref"]
            if ref not in in_bom:
                continue                      # mounting holes and the like
            x, y, angle = float(row["PosX"]), float(row["PosY"]), float(row["Rot"])
            key = ref if ref in CORRECTIONS else row["Package"]       # a reference's line before its package's
            add, (ox, oy) = CORRECTIONS.get(key, (0, (0.0, 0.0)))
            dx, dy_down = turn((ox, oy), angle)          # KiCad's position file has y pointing up
            if key in CORRECTIONS:
                corrected.append(ref)
            seen.add(ref)
            w.writerow([ref, f"{x + dx:.3f}mm", f"{y - dy_down:.3f}mm", "Top" if row["Side"].lower() == "top" else "Bottom",
                        f"{(angle + add) % 360:g}"])
    if seen != in_bom:
        raise SystemExit(f"parts list and placement disagree: only in parts list {sorted(in_bom - seen)}")

    print(f"Gerbers: {archive}  ({len(files)} files: {', '.join(f.name.split('-')[-1] if f.suffix != '.drl' else f.name for f in files)})")
    print(f"Parts list: {bom}  ({len(lines)} part types, {len(in_bom)} parts)")
    print(f"Placement: {cpl}  ({len(seen)} parts, corrected for JLCPCB's footprints: {', '.join(corrected)})")


if __name__ == "__main__":
    main()
