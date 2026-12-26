"""Courtyard boxes of every fitted part of a board, in the case's frame (x from the antenna end, y down from the top edge). KiCad's Python.
usage: courtyards.py <board> <out.json>"""
import json, sys
import wx; wx.DisableAsserts()
import pcbnew
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM; d = {}
for f in b.GetFootprints():
    lay = pcbnew.B_CrtYd if f.IsFlipped() else pcbnew.F_CrtYd
    c = f.GetCourtyard(lay)
    if not c.OutlineCount(): continue
    q = c.BBox()
    d[f.GetReference()] = [round(mm(q.GetLeft()) - 100, 2), round(mm(q.GetTop()) - 60, 2), round(mm(q.GetRight()) - 100, 2), round(mm(q.GetBottom()) - 60, 2), "back" if f.IsFlipped() else "front"]
json.dump(d, open(sys.argv[2], "w"), indent=0); print(len(d), "courtyards")
