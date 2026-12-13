"""Fine raster (0.02 mm) of the copper at the LD2412's two pin rows, for the close-up of the pour cut.

Run with KiCad's Python:
  "C:/Program Files/KiCad/10.0/bin/python.exe" docs/images/research/rev-2.0-radar-pour-cut-closeup.py OUT.npz

Uses read_board() of rev-2.0-radar-heat-study.py with its grid narrowed to each window.
"""
import importlib.util
import sys

import numpy as np

spec = importlib.util.spec_from_file_location("study", "docs/images/research/rev-2.0-radar-heat-study.py")
study = importlib.util.module_from_spec(spec)
spec.loader.exec_module(study)

WINDOWS = {"top": (85.0, 0.4, 94.0, 7.4), "bottom": (84.0, 26.6, 93.0, 33.6)}
out = {}
for name, (x0, y0, x1, y1) in WINDOWS.items():
    study.G = 0.02
    study.X0, study.Y0, study.X1, study.Y1 = x0, y0, x1, y1
    study.NX, study.NY = int(round((x1 - x0) / study.G)), int(round((y1 - y0) / study.G))
    study.XS, study.YS = study.cell_centres()
    study.TRACKS.clear()
    board, top, bot, _ = study.read_board()
    out[f"{name}_board"], out[f"{name}_top"], out[f"{name}_bot"] = board, top, bot
    out[f"{name}_ttop"], out[f"{name}_tbot"] = study.TRACKS["top"], study.TRACKS["bot"]
    out[f"{name}_win"] = np.array([x0, y0, x1, y1])
np.savez_compressed(sys.argv[1], **out)
print("wrote", sys.argv[1])
