#!/bin/sh
# Phase 10, scripted part: full regeneration of a candidate commit in an isolated copy.
# closing_run.sh <run folder> <commit> <copy name>   (Git Bash)
set -u
RUN="$1"; SHA="$2"; NAME="$3"
PY="/c/Program Files/KiCad/10.0/bin/python.exe"
OUT="$RUN/evidence/$NAME"; C="$RUN/$NAME"
[ -e "$C" ] && { echo "$C exists"; exit 2; }
mkdir -p "$C" "$OUT"
git -C "$RUN/../.." archive "$SHA" | tar -x -C "$C" || exit 2
cp -r "$RUN/repro/hardware/rev-2.0/jlc" "$C/hardware/rev-2.0/" || exit 2
cd "$C" || exit 2
step() { n="$1"; shift; s=$(date +%s); "$@" > "$OUT/$n.log" 2>&1; echo "$n exit $? in $(( $(date +%s) - s )) s" | tee -a "$OUT/summary.txt"; }
T=hardware/rev-2.0/tools
echo "commit $SHA, $(date '+%Y-%m-%d %H:%M')" > "$OUT/summary.txt"
step expected_netlist python "$RUN/evidence/scripts/expected_netlist.py" hardware/rev-2.0 hardware/rev-2.0/build/expected_netlist.json
step check_schematic python $T/check_schematic.py
step gen_pcb "$PY" $T/gen_pcb.py
step check_pcb python $T/check_pcb.py --require-routed
step audit_pcb "$PY" $T/audit_pcb.py
step gen_fab python $T/gen_fab.py
step check_fab python $T/check_fab.py
step list_pads "$PY" $T/list_pads.py
step gen_images python $T/gen_images.py
step compare_repro "$PY" "$RUN/evidence/scripts/compare_board.py" "$RUN/repro/hardware/rev-2.0/climasense.kicad_pcb" hardware/rev-2.0/climasense.kicad_pcb
echo done >> "$OUT/summary.txt"
