# -*- coding: utf-8 -*-
"""atlas.py [original|english|german] : the tables of V/R, X, Y, Z in the atlas of terrestrial magnetism (volume XII, leaves 439 to 442) against a new calculation from Gauss's 24 coefficients
   (volume V, General theory of terrestrial magnetism, art. 26); -> look/atlas_diff.tsv: leaf, latitude, quantity, longitude, our value, calculated value, difference. Claude Opus 5.6 at effort max, 27 December 2026"""
import os
import re, sys, math, json
import numpy as np
W = os.environ.get('GAUSS_WORK', './')
G = {(1,0):925.782,(2,0):-22.059,(3,0):-18.868,(4,0):-108.855,(1,1):89.024,(2,1):-144.913,(3,1):122.936,(4,1):-152.589,(2,2):.493,(3,2):-73.193,(4,2):-45.791,(3,3):1.396,(4,3):19.774,(4,4):4.127}
H = {(1,1):-178.744,(2,1):-6.030,(3,1):47.794,(4,1):64.112,(2,2):-39.010,(3,2):-22.766,(4,2):42.573,(3,3):-18.750,(4,3):-.178,(4,4):3.175}
def P(n, m, u):
    c, s = math.cos(u), math.sin(u); k = n - m; t = 0; co = 1.; j = 0; d = 0
    while k - 2 * j >= 0:
        e = k - 2 * j; t += co * c ** e * s ** m; d += co * ((-e * c ** (e - 1) * s ** (m + 1) if e else 0) + (m * c ** (e + 1) * s ** (m - 1) if m else 0)); co *= -(e * (e - 1)) / (2 * (j + 1) * (2 * n - 2 * j - 1)); j += 1
    return t, d
def calc(lat, lon, G=G, H=H):
    u = math.radians(90 - lat); l = math.radians(lon); V = X = Y = Z = 0
    for (n, m), g in G.items():
        h = H.get((n, m), 0); p, d = P(n, m, u); a = g * math.cos(m * l) + h * math.sin(m * l); b = m * (-g * math.sin(m * l) + h * math.cos(m * l)); V += a * p; X += -a * d; Z += (n + 1) * a * p
        if m: Y += b * (p / math.sin(u) if abs(math.sin(u)) > 1e-9 else 0)
    return V, X, -Y, Z                      # Y counts positive to the west
def table(q='original', t=None):
    t = t or open(W + 'rd/XII/gauss_werke_12_%s.tex' % q, encoding='utf-8').read(); out = {}; lat = None; bad = []
    for l in (439, 440, 441, 442):
        i = t.index('\\SourceLeaf{%d}' % l); j = t.find('\\SourceLeaf{%d}' % (l + 1), i); s = t[i:j if j > 0 else i + 48000]; block = []
        for r in re.split(r'\\\\(?:\[[^\]]*\])?', s):
            if r.count('&') != 40: continue
            c = [x.strip() for x in r.split('&')]; k = re.search(r'textbf\{\s*(V/R|X|Y|Z|De[ck]lination|In[ck]lination|Intensit(?:ät|y)|Total [Ii]ntensity|Horiz[^{}]*)\s*\}', c[1])
            if not k: continue
            m = re.search(r'([+-]?)\s*(\d+)\s*\^', (c[0] + ' ' + c[-1]).replace('\\;', '')); k1 = k.group(1).replace('Dekl', 'Decl').replace('Inkl', 'Incl'); block.append((k1, m and (m.group(1), int(m.group(2))), c[2:39]))
            if k1 == 'Z' or k1.startswith('Horiz'):
                L = next((x for _, x, _ in block if x), None); la = (L[1] * (-1 if L[0] == '-' else 1)) if L else None
                for q1, _, v in block: out[(l, la, q1)] = v
                if la is None or len(block) != 4: bad.append((l, la, len(block)))
                block = []
    return out, bad
def num(x):
    x = x.replace('\\,', ''); y = re.sub(r"\\(?:text|mathrm|phantom)\{[^}]*\}|[${}\\ ]|quad|!", '', x).replace(',', '.').replace('^circ', '^0').replace('^\\prime', "'"); m = re.search(r"^([+-]?)(\d+)\^0(\d+)?'?$", y)
    if m: return (-1 if m.group(1) == '-' else 1) * (int(m.group(2)) + int(m.group(3) or 0) / 60), y
    m = re.search(r'([+-]?)\.?(\d*\.?\d+)', y); return (float(m.group(1) + m.group(2)) if m else None), y
def value(k, la, lo):
    V, X, Y, Z = calc(la, lo); h = math.hypot(X, Y); k = k[:4]
    return {'V/R': V, 'X': X, 'Y': Y, 'Z': Z, 'Decl': math.degrees(math.atan2(Y, X)), 'Incl': math.degrees(math.atan2(Z, h)), 'Hori': h}.get(k, math.sqrt(h * h + Z * Z))
def dm(x):
    r = round(abs(x) * 60); return '%s%d^0%d\'' % ('-' if x < 0 else '+', r // 60, r % 60)
if __name__ == '__main__':
    q = sys.argv[1] if len(sys.argv) > 1 else 'original'; T, bad = table(q); D = []; E = {}; n = 0; from collections import Counter; cnt = Counter()
    for (l, la, k), v in T.items():
        ang = k[:4] in ('Decl', 'Incl'); lim = 1.6 / 60 if ang else .16
        for i, x in enumerate(v):
            a, y = num(x); c = value(k, la, 10 * i); n += 1; w = dm(c) if ang else '%+.2f' % c
            if a is None: D.append((l, la, k, 10 * i, x, w, 'none')); continue
            d = a - c
            if k[:4] == 'Decl': d = (d + 180) % 360 - 180
            E[(l, la, k, 10 * i)] = d
            if abs(d) > lim: D.append((l, la, k, 10 * i, y, w, ('%+d\'' % round(d * 60)) if ang else '%+.2f' % d)); cnt[(l, k)] += 1
    # a deviation that the places 90, 120 or 180 degrees further on share (up to its sign) comes from the calculation of 1840 and stands in the print; the others are single
    def shared(l, la, k, lo):
        d = E.get((l, la, k, lo)); return d is not None and sum(abs(abs(E.get((l, la, k, (lo + s) % 360), 0)) - abs(d)) < max(.09, .12 * abs(d)) for s in (90, 180, 270, 60, 120, 240, 300)) >= 1 and abs(d) < 60
    S = [x for x in D if not shared(*x[:4])]; open(W + 'look/atlas_single_%s.tsv' % q, 'w', encoding='utf-8').write('\n'.join('\t'.join(map(str, x)) for x in S)); print('single', len(S))
    print('rows', len(T), 'blocks without latitude', bad, 'values', n, 'to look at', len(D), dict(cnt)); open(W + 'look/atlas_diff_%s.tsv' % q, 'w', encoding='utf-8').write('\n'.join('\t'.join(map(str, x)) for x in D))
