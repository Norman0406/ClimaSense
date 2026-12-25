#!/bin/sh
# Phase 1: candidate/ (the committed files, kept board) and repro/ (full route) made from one commit.  phase1.sh <run> <commit>   (Git Bash)
set -u
RUN="$1"; SHA="$2"; N="$3"; ROOT="$RUN/../.."; OUT="$RUN/evidence"; PY="/c/Program Files/KiCad/10.0/bin/python.exe"; T=hardware/rev-2.0/tools
echo "commit $SHA, $(date '+%Y-%m-%d %H:%M')" > "$OUT/phase1-$N-summary.txt"
step() { n="$1"; shift; s=$(date +%s); "$@" > "$OUT/$n.log" 2>&1; echo "$n exit $? in $(( $(date +%s) - s )) s" | tee -a "$OUT/phase1-$N-summary.txt"; }
for c in candidate-$N repro-$N; do
  [ -e "$RUN/$c" ] && { echo "$c exists"; exit 2; }
  mkdir -p "$RUN/$c" "$OUT/$c"; git -C "$ROOT" archive "$SHA" | tar -x -C "$RUN/$c" || exit 2
  mkdir -p "$RUN/$c/hardware/rev-2.0/build"; cp -r "$ROOT/hardware/rev-2.0/jlc" "$RUN/$c/hardware/rev-2.0/" || exit 2
  cd "$RUN/$c" || exit 2
  step $c/expected_netlist python "$RUN/evidence/scripts/expected_netlist.py" hardware/rev-2.0 hardware/rev-2.0/build/expected_netlist.json "$RUN/$c/render"
  step $c/gen_footprints python $T/gen_footprints.py
  step $c/check_schematic python $T/check_schematic.py
  cp hardware/rev-2.0/climasense.kicad_pcb "$RUN/$c-committed.kicad_pcb"
  if [ $c = repro-$N ]; then step $c/gen_pcb "$PY" $T/gen_pcb.py; else step $c/gen_pcb "$PY" $T/gen_pcb.py --keep; fi
  step $c/compare_board "$PY" "$RUN/evidence/scripts/compare_board.py" "$RUN/$c-committed.kicad_pcb" hardware/rev-2.0/climasense.kicad_pcb
  step $c/check_pcb python $T/check_pcb.py --require-routed
  step $c/audit_pcb "$PY" $T/audit_pcb.py
  step $c/gen_fab python $T/gen_fab.py
  step $c/check_order_remarks python $T/check_order_remarks.py
  step $c/check_fab python $T/check_fab.py
  step $c/list_pads "$PY" $T/list_pads.py
  step $c/compare_gerbers python "$RUN/evidence/scripts/compare_gerbers.py" "$ROOT/hardware/rev-2.0/fab/gerbers" hardware/rev-2.0/fab/gerbers
  for f in bom cpl; do step $c/compare_$f diff --strip-trailing-cr "$ROOT/hardware/rev-2.0/fab/climasense-2.0-$f.csv" "hardware/rev-2.0/fab/climasense-2.0-$f.csv"; done
done
echo done >> "$OUT/phase1-$N-summary.txt"
