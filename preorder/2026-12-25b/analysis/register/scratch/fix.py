import io
p='HARVEST.md'; s=io.open(p,encoding='utf-8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(a,s.count(a)); s=s.replace(a,b)
r('A: scalable fast trip 201 % of ILIM "(90 µs)", fixed fast trip 22.2 A "(50 µs)", circuit breaker after ITIMER "400 µs".','A: scalable fast trip 201 % of ILIM (90 µs), fixed fast trip 22.2 A (50 µs), circuit breaker after ITIMER 400 µs.')
r('clean-circuit:635; final-circuit-c5:384 |','clean-circuit:293; clean-circuit:635; final-circuit-c5:384 |')
r('SLVSCJ0F, p. 16/17, Eq. 1','SLVSCJ0F, Eq. 1 (reports give p. 15, 16 or 17)')
r('blind-layout:320; blind-layout:32; blind-circuit |','clean-bom:409; clean-circuit:571; claims-verified-08:319; blind-layout:320 |')
r('claims-verified-01:164; claims-verified-01:178 |','claims-verified-01:171; claims-verified-01:178 |')
r('final-circuit-c5:399; loss-assembly:496; claims-verified-07 |','final-circuit-c5:399; loss-assembly:496; claims-verified-07:589 |')
r('verified-mixed:23; verified-mixed:202; final-circuit-c5:231; claims-verified-04:293 |','verified-mixed:23; verified-mixed:24; verified-mixed:202; final-circuit-c5:230; final-circuit-c5:231; claims-verified-04:293 |')
r('claims-verified-12:123; claims-verified-11:68; final-footprints-c5:461 |','claims-verified-12:123; claims-verified-11:68; claims-verified-14:34; final-footprints-c5:461 |')
io.open(p,'w',encoding='utf-8').write(s)
