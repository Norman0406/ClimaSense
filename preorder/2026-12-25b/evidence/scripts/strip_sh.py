"""Take the four old vias of the button frames and their stubs out of a board, so that gen_pcb.py --keep=<it> draws the new ones."""
import sys, wx; wx.DisableAsserts()
import pcbnew
b=pcbnew.LoadBoard(sys.argv[1]); mm=pcbnew.ToMM; n=0
for t in list(b.GetTracks()):
    if t.GetNetname()!='GND': continue
    pts=[(mm(p.x)-100,mm(p.y)-60) for p in ((t.GetPosition(),) if t.GetClass()=='PCB_VIA' else (t.GetStart(),t.GetEnd()))]
    if all(0.85<=y<=1.75 and min(abs(x-c) for c in (26.0,30.0,34.0,38.0))<0.2 for x,y in pts): b.Delete(t); n+=1
print('removed',n); b.Save(sys.argv[2])
