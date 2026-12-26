"""Boards with one deliberate fault each, to prove the check sees it."""
import wx; wx.DisableAsserts()
import pcbnew, sys
F=pcbnew.FromMM
def at(x,y): return pcbnew.VECTOR2I(F(100+x),F(60+y))
def track(b,x0,y0,x1,y1,l):
    t=pcbnew.PCB_TRACK(b); t.SetStart(at(x0,y0)); t.SetEnd(at(x1,y1)); t.SetWidth(F(0.2)); t.SetLayer(l); t.SetNet(b.FindNet("GND")); b.Add(t)
def via(b,x,y):
    v=pcbnew.PCB_VIA(b); v.SetPosition(at(x,y)); v.SetWidth(F(0.6)); v.SetDrill(F(0.3)); v.SetNet(b.FindNet("GND")); b.Add(v)
T,B=pcbnew.F_Cu,pcbnew.B_Cu
cases={
 "u5-back-track": lambda b: track(b,123.0,19.0,124.6,19.0,B),
 "u5-top-track": lambda b: track(b,123.8,18.0,123.8,20.0,T),
 "u8-scl-0.05-under-edge": lambda b: track(b,105.0,26.0,109.0,26.0,B),      # its edge at y 25.9: 0.05 mm inside the package's edge at 25.95
 "u8-via": lambda b: via(b,107.0,24.95),
 "u12-track": lambda b: track(b,118.3,2.45,119.3,2.45,T),
 "u12-back-track-allowed": lambda b: track(b,118.3,2.45,119.3,2.45,B),
 "sw1-track": lambda b: track(b,35.2,1.0,36.8,1.0,T),
 "sw2-via": lambda b: via(b,28.0,1.0),
 "u4-back-track": lambda b: track(b,5.0,9.0,5.0,12.0,B),
 "u5-missing": lambda b: b.Delete(b.FindFootprintByReference("U5")),
 "u5-turned-and-moved": lambda b: (b.FindFootprintByReference("U5").SetPosition(at(60.0,25.0)),),
}
for n,f in cases.items():
    b=pcbnew.LoadBoard("climasense.kicad_pcb"); f(b); pcbnew.SaveBoard(f"case-{n}.kicad_pcb",b)
