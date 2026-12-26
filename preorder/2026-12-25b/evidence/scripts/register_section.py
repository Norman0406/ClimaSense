"""Turn analysis/register/HARVEST.md into a section of the reference register.

usage: register_section.py <run folder> <register.md> [--write]
Rows that the lead settled in the maker's document are replaced or dropped here.
"""
import re, sys, pathlib
run, reg = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
H = (run / 'analysis/register/HARVEST.md').read_text(encoding='utf-8').splitlines()
groups, docs, cur = {}, [], None
for l in H:
    if l.startswith('## '):
        cur = l[3:]; continue
    if l.startswith('| ') and not l.startswith('| Part') and not l.startswith('| Document'):
        c = [x.strip() for x in l.strip().strip('|').split(' | ')]
        if cur and cur.startswith('Documents'):
            docs.append(c)
        elif cur in ('Power', 'Sensors, sound and light', 'Display, radar, module', 'USB, case and supplier'):
            groups.setdefault(cur, []).append(c)
assert [len(groups[g]) for g in groups] == [46, 31, 24, 21], {g: len(v) for g, v in groups.items()}
# (group, start of part, piece of the fact) -> new (part, source, fact) or None to drop
fix = [
 ('Power', 'U16 TLV803EA30 (moisture', None, ('U16 TLV803EA30DBZR (moisture)', 'SLVSES2J, packaging table p. 29 *', 'Level 1, 260 °C. The entry of 24 December said 2: that is the SC70 version')),
 ('Power', 'L1 XAL4020-222', None, ('L1 XAL4020-222', 'Coilcraft doc 806-1, 25 February 2026, p. 1 *', '30 % less inductance at 5.6 A; 20 °C warmer at 4.0 A, 40 °C at 5.5 A. Three reports had the row of the 1.5 µH part (7.1 A)')),
 ('Power', 'F1 MF-FSMF010X', '9 V', ('F1 MF-FSMF010X', 'Bourns MF-FSMF Rev. K, p. 1 *', '15 V. One report gives 9 V, the value of the 020X')),
 ('Power', 'F1 MF-FSMF010X', '1.00 × 1.00', ('F1 MF-FSMF010X, lands', 'Bourns MF-FSMF, p. 2 *', 'Pads 0.70 × 1.00 mm, gap 1.00 mm: ours. One report had the two numbers exchanged')),
 ('Power', 'U3 SGM2210-3.3 (dropout)', None, ('U3 SGM2210-3.3 (dropout)', 'REV. B.2, p. 5 *', '100 mA: 80 mV typical, 95 at most, 130 over temperature. 300 mA: 240, 280, 380 mV. Reports with "130 mV at 300 mA" had a row that slipped')),
 ('Power', 'U3 SGM2210-3.3 (output', None, ('U3 SGM2210-3.3 (capacitors)', 'REV. B.2, p. 2 *', 'Effective at least 1 µF at the input and 1.5 to 22 µF at the output. Older sheets allow 1 to 22 µF. The values are measured with 2.2 µF at both')),
 ('Power', 'U3 SGM2210-3.3 (input', None, None),
 ('Power', 'U3 SGM2210-3.3 (thermal)', None, None),
 ('Power', 'U15 TPS259474L (response', None, ('U15 TPS259474L (response times)', 'SLVSFC9C §6.6, p. 11 *', 'Breaker 2 µs after the timer has run out; fast trip 500 ns above three times the limit and at the fixed level. All typical, no limits. Reports with 400, 90 and 50 µs had rows that slipped')),
 ('Power', 'U15 TPS259474L', 'Scalable fast trip 201', ('U15 TPS259474L (fast trip)', 'SLVSFC9C, p. 10 *', 'At 201 % of the limit and at 22.2 A, both typical; no minimum or maximum given')),
 ('Power', 'U15 TPS259474L', 'Reverse blocking', ('U15 TPS259474L (reverse)', 'SLVSFC9C, p. 10 *', 'Blocks when the output is 22 to 36 mV above the input; 4.86 µA typical flow back into an unpowered input side')),
 ('Display, radar, module', 'ESP32-C6 (GPIO2', None, ('ESP32-C6, GPIO2 (IO2) at reset', 'v1.6, Table 2-1, p. 16 *', 'Input on, **no pull**, at and after reset. Three reports had a pull-up from a row that slipped. So nothing pushes U15\'s ILM up while the processor starts')),
]
used = [0] * len(fix)
def conv(g, c):
    part, src, fact = c[0], c[1], c[2]
    for i, (fg, fp, fc, new) in enumerate(fix):
        if g == fg and part.startswith(fp) and (fc is None or fc in fact):
            used[i] += 1
            return new
    return part, src, fact
N = '\n'
out = ['### Pre-order check · 25 December 2026', '',
 'Facts read by the reviewers of the check of 25 December that are new here, differ from an entry above or fill a gap. At least 108 further values agree with the entries above. Each row with its reports: [harvest](../../preorder/2026-12-25b/analysis/register/HARVEST.md). '
 'Values as a reviewer quotes them; those with * the lead looked up in the maker\'s document as a picture. The points that decided something are in the [section before](#second-look-at-binding-sentences--25-december-2026).', '',
 '**Reading tables:** a table taken from a PDF as text can shift by a row. Three wrong readings of this check came from that (L1, U3, U15, and IO2\'s pull at reset). Look at the page itself before a value decides anything.', '']
n = 0
for g, rows in groups.items():
    out += ['**' + g + '**', '', '| Part | Source | Fact |', '|---|---|---|']
    for c in rows:
        r = conv(g, c)
        if r is None: continue
        n += 1
        out.append('| ' + ' | '.join(r) + ' |')
    out.append('')
assert all(u == 1 for u in used), used
out += ['**Documents read that the index below does not have, or has in another edition**', '', '| Document | Address |', '|---|---|']
for d in docs:
    a = re.sub(r'(?<![(<])(https?://[^\s,;)]+)', r'<\1>', d[1])
    out.append(f'| {d[0]} | {a} |')
out.append('')
text = N.join(out)
text = text.replace('Three wrong readings of this check came from that (L1, U3, U15, and IO2\'s pull at reset).', 'Four wrong readings of this check came from that (L1, U3, U15 and IO2\'s pull at reset).')
print(n, 'rows,', len(docs), 'documents,', len(text), 'characters')
raw = reg.read_bytes(); crlf = b'\r\n' in raw
t = raw.decode('utf-8').replace('\r\n', '\n')
mark = '### Right-hand sensor island\n'
assert t.count(mark) == 1 and '### Pre-order check · 25 December 2026\n' not in t
t = t.replace(mark, text + '\n' + mark)
old = '| Moisture levels | TI addenda | Level 2 at 260 °C: U1, U13, U14, U15, U16. Level 1: U2 | None |'
assert t.count(old) == 1
t = t.replace(old, '| Moisture levels | TI addenda | Level 2 at 260 °C: U1, U13, U14, U15. Level 1: U2 and U16 (corrected 25 December) | None |')
if '--write' in sys.argv:
    reg.write_bytes((t.replace('\n', '\r\n') if crlf else t).encode('utf-8')); print('written')
else:
    (run / 'analysis/register/section.md').write_text(text, encoding='utf-8')
