#!/bin/sh
# Phase 10: kicad-happy's Gerber reader and release gate on a closing run's own files. closing_analysers.sh <run> <copy name>   (Git Bash)
set -u
RUN="$1"; NAME="$2"; OUT="$RUN/evidence/$NAME/kicad-happy"; H="$RUN/$NAME/kept/hardware/rev-2.0"
S="$HOME/.claude/plugins/cache/kicad-happy/kicad-happy/3.0.2/skills/kicad/scripts"; mkdir -p "$OUT"
r() { n="$1"; shift; "$@" > "$OUT/$n.log" 2>&1; echo "$n exit $?" | tee -a "$OUT/summary.txt"; }
r schematic python "$S/analyze_schematic.py" "$H/climasense.kicad_sch" --output "$OUT/schematic.json"
r pcb python "$S/analyze_pcb.py" "$H/climasense.kicad_pcb" --full --proximity --schematic "$OUT/schematic.json" --output "$OUT/pcb.json"
r gerbers python "$S/analyze_gerbers.py" "$H/fab/gerbers" --full --output "$OUT/gerber.json"
r gate python "$S/fab_release_gate.py" --schematic "$OUT/schematic.json" --pcb "$OUT/pcb.json" --gerbers "$OUT/gerber.json" --output "$OUT/gate.json"
