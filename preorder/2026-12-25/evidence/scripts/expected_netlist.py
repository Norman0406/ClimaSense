"""Intended netlist from the candidate's circuit-building functions, in memory (no schematic writer).
Usage: python expected_netlist.py <hardware/rev-2.0 dir> <out.json> [<render dir>]
With a render dir the schematic is also rendered there and re-saved by kicad-cli, for a comparison with the committed file."""
import hashlib, json, subprocess, sys
from pathlib import Path
hw, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
sys.path.insert(0, str(hw / "tools"))
import gen_schematic as g
lib = g.Library(g.KICAD_SYMBOL_DIR)
for s in g.project_symbols(lib):
    lib.add_project_symbol(g.PROJECT, s)
sch = g.build(lib)
nets = sch.netlist()
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps({k: sorted(map(list, v)) for k, v in sorted(nets.items())}, indent=1), encoding="utf-8")
print(f"{len(sch.parts)} parts, {len(nets)} nets, sha256 {hashlib.sha256(out.read_bytes()).hexdigest()}")
print("gen_schematic.py sha256", hashlib.sha256((hw/"tools"/"gen_schematic.py").read_bytes()).hexdigest())
if len(sys.argv) > 3:
    d = Path(sys.argv[3]); d.mkdir(parents=True, exist_ok=True)
    f = d / f"{g.PROJECT}.kicad_sch"
    f.write_text(sch.render(), encoding="utf-8", newline="\n")
    subprocess.run([g.KICAD_CLI, "sch", "upgrade", "--force", str(f)], check=True, capture_output=True)
    print("rendered", f)
