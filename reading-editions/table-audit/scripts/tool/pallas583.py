# -*- coding: utf-8 -*-
"""pallas583.py : volume VII, leaf 583: each pair phi, log r is an amplitude and phase; r e^(i phi) as a function of x (24 values, 15 degrees apart) must be smooth; -> what misses the run. Claude Opus 5.6 at effort max, 27 December 2026"""
import os
import re, sys, cmath, math
W = os.environ.get('GAUSS_WORK', './'); q = sys.argv[1] if len(sys.argv) > 1 else 'original'; t = open(W + 'rd/VII/gauss_werke_07_%s.tex' % q, encoding='utf-8').read(); i = t.index('\\SourceLeaf{583}'); s = t[i:t.index('\\SourceLeaf{584}', i)]
C = [];
for m in re.finditer(r'\\GaussVIIcolumn\{', s):
    j = m.end(); d = 1
    while d: d += (s[j] == '{') - (s[j] == '}'); j += 1
    b = s[m.end():j - 1]; rows = [re.sub(r'\\\\|\[3pt\]|\\\(|\\\)|\{,\}', lambda k: ',' if k.group(0) == '{,}' else ' ', r) for r in re.split(r'\\\\(?:\[[^\]]*\])?', b)]; C.append([re.sub(r'\\quad|\^0|\'+', ' ', r).split() for r in rows if re.search(r'\d', r)])
print(len(C), [len(c) for c in C], [c[0] for c in C]); names = ['Perihel', 'Excentr.', 'mittl. Laenge', 'log H. A.', 'Knoten', 'Neigung']
cols = [c for c in C if len(c) == 24 and not all(len(r) == 1 and r[0].isdigit() and int(r[0]) % 15 == 0 for r in c)]
print(len(cols))
def ang(r): return sum(float(x) / 60 ** k for k, x in enumerate(r))
for n in range(0, len(cols) - 1, 2):
    a, l = cols[n], cols[n + 1]; L = [float(r[-1].replace(',', '.')) for r in l]; Z = [10 ** (y - (10 if y > 5 else 0)) * cmath.exp(1j * math.radians(ang(r))) for r, y in zip(a, L)]; D = []
    F = [sum(z * cmath.exp(-2j * math.pi * k * m / 24) for m, z in enumerate(Z)) / 24 for k in range(24)]; print(names[n // 2] if n // 2 < 6 else n, 'harmonics', ' '.join('%.4f' % abs(F[k]) for k in range(24)))
    hi = [k for k in range(24) if abs(F[k]) < 3e-3 * max(map(abs, F))]
    for m in range(24):         # residue at m left over from the harmonics that should vanish
        r = sum(F[k] * cmath.exp(2j * math.pi * k * m / 24) for k in hi) * 24 / max(1, len(hi)); D.append((abs(r), 15 * m, a[m], l[m]))
    D.sort(reverse=True); print('   ', [(round(d, 5), x, ' '.join(p), v[-1]) for d, x, p, v in D[:4]])
import numpy as np
print('--- fit by the few harmonics that are there, outliers left out')
SETS = {'Perihel': range(-2, 6), 'Excentr.': range(-1, 2), 'mittl. Laenge': range(-1, 2), 'log H. A.': range(-1, 2), 'Knoten': range(-1, 3), 'Neigung': range(0, 2)}
def dms(a): a = round((a % 360) * 3600); return '%d %d %d' % (a // 3600, a // 60 % 60, a % 60)
for n in range(0, len(cols) - 1, 2):
    nm = names[n // 2]; a, l = cols[n], cols[n + 1]; L = [float(r[-1].replace(',', '.')) for r in l]; Z = np.array([10 ** (y - (10 if y > 5 else 0)) * cmath.exp(1j * math.radians(ang(r))) for r, y in zip(a, L)]); H = list(SETS[nm]); M = np.array([[cmath.exp(2j * math.pi * k * m / 24) for k in H] for m in range(24)]); w = np.ones(24)
    for _ in range(40):
        c = np.linalg.lstsq(M * w[:, None], Z * w, rcond=None)[0]; e = abs(M @ c - Z); s0 = max(np.median(e), 1e-7); w = 1 / (1 + (e / (3 * s0)) ** 2)
    P = M @ c; print(nm, 'middle residue %.6f' % s0)
    for m in range(24):
        if e[m] > 8 * s0: lr = math.log10(abs(P[m])); print('   x = %d: printed %s, %s ; from the others %s, %.5f' % (15 * m, ' '.join(a[m]), l[m][-1], dms(math.degrees(cmath.phase(P[m]))), lr + (10 if L[m] > 5 else 0)))
