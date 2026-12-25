#!/bin/sh
# Blind export of a rebuilt candidate with its checks.  mk_clean.sh <n>   (from the run folder, Git Bash)
set -u; N="$1"; K="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"
python evidence/scripts/build_clean.py candidate-$N clean-$N 2>&1 | tail -4
rm -f clean-$N/supplier-footprints/C478872.json clean-$N/supplier-footprints/C2693064.json
mkdir -p evidence/clean-$N; rm -rf x-check; cp -r clean-$N/hardware x-check
"$K" sch erc --severity-all -o evidence/clean-$N/erc.txt x-check/climasense.kicad_sch 2>&1 | tail -1
"$K" pcb drc --schematic-parity --severity-error -o evidence/clean-$N/drc.txt x-check/climasense.kicad_pcb 2>&1 | tail -3
rm -rf x-check
(cd clean-$N && find . -type f | sort | xargs -d '\n' sha256sum) > evidence/clean-$N/clean.sha256
sha256sum evidence/clean-$N/clean.sha256; find clean-$N -type f | wc -l
for f in bom cpl; do diff --strip-trailing-cr clean-$N/fab/climasense-2.0-$f.csv ../../hardware/rev-2.0/fab/climasense-2.0-$f.csv && echo $f same as main; done
