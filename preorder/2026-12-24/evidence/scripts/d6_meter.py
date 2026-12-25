"""What a multimeter reads across D6 (PMEG3050EP) on a good, unpowered board. Diode law fitted to Nexperia's typical curves (1 January 2023, fig. 4 and 5)."""
from math import log, exp
def Is(T): return 0.133e-3*2**((T-25)/10.5)          # 25 C: 1 mA at 0.055 V, 0.1 mA at 0.015 V; 85 C curve about 50 times higher
def vt(T): return 8.617e-5*(T+273.15)
def leak(V,T): return Is(T)*(1.2+0.24*V)             # fig. 5 at 25 C: 0.2 mA at 1 V, 0.33 mA at 5 V (table 7)
def fwd(I,T): return vt(T)*log(1+I/Is(T))
def rev(I,T,vmax):
    if I<0.98*Is(T): return min(-vt(T)*log(1-I/Is(T)),vmax)
    v=(I/Is(T)-1.2)/0.24; return min(max(v,0.1),vmax)
print("check: 1 mA %.0f mV, 0.1 mA %.0f mV, 10 mA %.0f mV at 25 C (curve: 55, 15, 115)"%tuple(1e3*fwd(i,25) for i in (1e-3,1e-4,1e-2)))
print("test current | T | red on +3V3, black on +5V | red on +5V, black on +3V3 (compliance 2.5 V)")
for I in (1e-6,1e-5,5e-5,1e-4,2e-4,3e-4,5e-4,1e-3):
    for T in (20,25,30):
        f,r=fwd(I,T),rev(I,T,2.5); print(f"{I*1e6:7.0f} uA | {T} | {f*1e3:6.1f} mV {f/I:6.0f} ohm | {r*1e3:7.1f} mV "+("overload" if r>=2.5 else f"{r/I:6.0f} ohm"))
print("+5V to ground, good board, red on +5V: 24.9 k (R38+R39 beside R40+R41) beside D6 + 620 ohm; small current: D6 about %.0f ohm -> %.0f ohm"%(vt(25)/Is(25), 1/(1/24.9e3+1/(vt(25)/Is(25)+620))))
