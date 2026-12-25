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
# The board to be ordered is the committed one (kept routes): regenerate it with --keep, make its order files, compare all three with the commit.
K="$C/kept"; mkdir -p "$K"; git -C "$RUN/../.." archive "$SHA" | tar -x -C "$K" || exit 2
cp -r "$RUN/repro/hardware/rev-2.0/jlc" "$K/hardware/rev-2.0/" || exit 2
mkdir -p "$K/hardware/rev-2.0/build"; cp hardware/rev-2.0/build/expected_netlist.json "$K/hardware/rev-2.0/build/"
cp "$K/hardware/rev-2.0/climasense.kicad_pcb" "$C/committed.kicad_pcb"
cd "$K" || exit 2
step kept_check_schematic python $T/check_schematic.py
step kept_gen_pcb "$PY" $T/gen_pcb.py --keep
step kept_compare_board "$PY" "$RUN/evidence/scripts/compare_board.py" "$C/committed.kicad_pcb" hardware/rev-2.0/climasense.kicad_pcb
step kept_check_pcb python $T/check_pcb.py --require-routed
step kept_audit_pcb "$PY" $T/audit_pcb.py
step kept_gen_fab python $T/gen_fab.py
step kept_check_fab python $T/check_fab.py
step kept_compare_gerbers python "$RUN/evidence/scripts/compare_gerbers.py" "$RUN/../../hardware/rev-2.0/fab/gerbers" hardware/rev-2.0/fab/gerbers
for f in bom cpl; do step kept_compare_$f diff --strip-trailing-cr "$RUN/../../hardware/rev-2.0/fab/climasense-2.0-$f.csv" "hardware/rev-2.0/fab/climasense-2.0-$f.csv"; done
[ -f $T/gen_order_notes.py ] && step kept_gen_order_notes python $T/gen_order_notes.py
echo done >> "$OUT/summary.txt"
