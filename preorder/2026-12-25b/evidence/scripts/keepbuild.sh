#!/bin/sh
# usage: keepbuild.sh <copy> <board whose route is kept>
cd "$1" || exit 2; PY="/c/Program Files/KiCad/10.0/bin/python.exe"; T=hardware/rev-2.0/tools; L=hardware/rev-2.0/build
step() { n="$1"; shift; s=$(date +%s); "$@" > "$L/keep_$n.log" 2>&1; echo "$n exit $? in $(( $(date +%s) - s )) s"; }
step gen_schematic python $T/gen_schematic.py
step check_schematic python $T/check_schematic.py
rm -f $L/climasense.route.json
step gen_pcb "$PY" $T/gen_pcb.py --keep="$2"
step check_pcb python $T/check_pcb.py --require-routed
step audit_pcb "$PY" $T/audit_pcb.py
step gen_fab python $T/gen_fab.py
step check_fab python $T/check_fab.py
