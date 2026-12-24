"""Derive every dependent file of a review copy from its KiCad sources.

usage: python exports.py <copy>
Reads <copy>/hardware/climasense.kicad_sch and .kicad_pcb and rewrites: schematic.pdf, netlist.net,
nets.csv, parts.csv, pads.txt, fab/gerbers/*, fab/climasense-2.0-bom.csv, fab/climasense-2.0-cpl.csv.
The order files use the same kicad-cli options and placement offsets as the candidate's.
"""
import csv, json, math, os, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kisch import find, first, parse  # noqa: E402

CLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
KPY = r"C:\Program Files\KiCad\10.0\bin\python.exe"
LAYERS = "F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts"
NAME = "climasense-2.0"
OFFSETS = {k: (v[0], tuple(v[1])) for k, v in json.loads((HERE / "placement-offsets.json").read_text()).items()}


def cli(*a):
    r = subprocess.run([CLI, *map(str, a)], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"kicad-cli {a[:3]} failed\n{r.stdout}\n{r.stderr}")


def turn(p, deg):
    a = math.radians(deg)
    return p[0] * math.cos(a) + p[1] * math.sin(a), -p[0] * math.sin(a) + p[1] * math.cos(a)


def main():
    root = Path(sys.argv[1]).resolve()
    hw, fab = root / "hardware", root / "fab"
    sch, pcb = hw / "climasense.kicad_sch", hw / "climasense.kicad_pcb"
    if fab.exists():
        shutil.rmtree(fab)
    g = fab / "gerbers"
    g.mkdir(parents=True)
    cli("sch", "export", "pdf", "--output", hw / "schematic.pdf", sch)
    net = hw / "netlist.net"
    cli("sch", "export", "netlist", "--output", net, sch)
    t = net.read_text(encoding="utf-8")
    t = re.sub(r'\((source|date|uri) "[^"]*"\)', lambda m: f'({m[1]} "")', t)
    net.write_text(t, encoding="utf-8", newline="\n")
    n = first(parse(t), "nets")
    comps = first(parse(t), "components")
    with open(hw / "nets.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["Net", "Reference", "Pin", "Pin function", "Pin type"])
        for x in find(n, "net"):
            for y in find(x, "node"):
                v = {k: (first(y, k) or [k, ""])[1] for k in ("ref", "pin", "pinfunction", "pintype")}
                w.writerow([first(x, "name")[1], v["ref"], v["pin"], v["pinfunction"], v["pintype"]])
    with open(hw / "parts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["Reference", "Value", "Footprint", "MPN", "LCSC", "DNP"])
        for c in find(comps, "comp"):
            pr = {p[1][1] if isinstance(p[1], list) else p[1]: p for p in find(c, "property")}
            fields = {}
            for p in find(c, "property"):
                d = {q[0]: q[1] if len(q) > 1 else "" for q in p[1:] if isinstance(q, list)}
                fields[d.get("name")] = d.get("value", "1")
            w.writerow([first(c, "ref")[1], first(c, "value")[1], (first(c, "footprint") or ["", ""])[1],
                        fields.get("MPN", ""), fields.get("LCSC", ""), "dnp" if "dnp" in fields else ""])
    r = subprocess.run([KPY, str(HERE / "list_pads.py"), str(pcb)], capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise SystemExit(r.stderr)
    (hw / "pads.txt").write_text(r.stdout, encoding="utf-8", newline="\n")
    cli("pcb", "export", "gerbers", "--output", str(g) + "/", "--layers", LAYERS, "--subtract-soldermask",
        "--check-zones", "--no-x2", "--no-netlist", pcb)
    cli("pcb", "export", "drill", "--output", str(g) + "/", "--format", "excellon", "--drill-origin", "absolute",
        "--excellon-units", "mm", "--excellon-zeros-format", "decimal", "--excellon-oval-format", "alternate",
        "--excellon-separate-th", pcb)
    for j in g.glob("*.gbrjob"):
        j.unlink()
    bom = fab / f"{NAME}-bom.csv"
    cli("sch", "export", "bom", "--output", bom, "--fields", "MPN,Reference,Footprint,LCSC", "--labels",
        "Comment,Designator,Footprint,LCSC Part #", "--group-by", "LCSC", "--ref-range-delimiter", "", "--exclude-dnp", sch)
    with open(bom, newline="", encoding="utf-8") as f:
        inbom = {r for row in csv.DictReader(f) for r in row["Designator"].split(",")}
    raw = fab / "pos.csv"
    cli("pcb", "export", "pos", "--output", raw, "--format", "csv", "--units", "mm", "--side", "both", "--exclude-dnp", pcb)
    with open(raw, newline="", encoding="utf-8") as f:
        placed = list(csv.DictReader(f))
    raw.unlink()
    with open(fab / f"{NAME}-cpl.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for row in sorted(placed, key=lambda r: (r["Ref"].rstrip("0123456789"), int("0" + re.sub(r"\D", "", r["Ref"])))):
            ref = row["Ref"]
            if ref not in inbom:
                continue
            x, y, a = float(row["PosX"]), float(row["PosY"]), float(row["Rot"])
            add, o = OFFSETS.get(ref, OFFSETS.get(row["Package"], (0, (0.0, 0.0))))
            dx, dy = turn(o, a)
            w.writerow([ref, f"{x + dx:.3f}mm", f"{y - dy:.3f}mm", "Top" if row["Side"].lower() == "top" else "Bottom",
                        f"{(a + add) % 360:g}"])
    for junk in list(hw.glob("*.kicad_prl")) + list(hw.glob("fp-info-cache")):
        junk.unlink()
    print("exports written:", root)


if __name__ == "__main__":
    main()
