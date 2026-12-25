#!/bin/sh
# One stage of the last correction round on a repository: round_stage.sh <repo> <group>    (no commit)
set -u; R="$1"; G="$2"; S="$(cd "$(dirname "$0")" && pwd -W)"; M="<repo>"; PY="/c/Program Files/KiCad/10.0/bin/python.exe"
cd "$R" || exit 2
python "$S/stage_gen.py" "$S/round3" . "$G" || exit 1
python "$M/preorder/2026-12-25b/evidence/scripts/text_corrections.py" . "$G" || exit 1
case "$G" in c50|vias|corners|r53)
  [ "$G" = r53 ] && { mkdir -p hardware/rev-2.0/jlc/jlcsearch; cp "$S/round3/hardware/rev-2.0/jlc/jlcsearch/C25132.json" hardware/rev-2.0/jlc/jlcsearch/; }
  K="$S/stage_kept.kicad_pcb"
  if [ "$G" = vias ]; then "$PY" "$S/strip_sh.py" hardware/rev-2.0/climasense.kicad_pcb "$K" 2>/dev/null || exit 1; else cp hardware/rev-2.0/climasense.kicad_pcb "$K"; fi
  sh "$S/keepbuild.sh" "$R" "$K";;
esac
git status --short | grep -v "^??" | wc -l
