#!/bin/sh
# try.sh <scratch folder>: write the notes from a copy of the board, BOM and placement file, without touching the repository (run in the run folder)
S="$1"; mkdir -p "$S/hardware/rev-2.0/tools" "$S/hardware/rev-2.0/fab" "$S/docs/hardware"
cp ../../hardware/rev-2.0/climasense.kicad_pcb ../../hardware/rev-2.0/climasense.kicad_pro "$S/hardware/rev-2.0/"
cp ../../hardware/rev-2.0/fab/climasense-2.0-cpl.csv "$S/hardware/rev-2.0/fab/"
cp analysis/order-notes/gen_order_notes.py "$S/hardware/rev-2.0/tools/"
python analysis/order-notes/remarks.py ../../docs/hardware/ordering.md "$S/docs/hardware/ordering.md" && python "$S/hardware/rev-2.0/tools/gen_order_notes.py"
