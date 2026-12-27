# -*- coding: utf-8 -*-
"""noon.py [original|english|german] : volume VI, leaves 174 to 176, log A and log B for the noon from equal altitudes: A = x/(60 pi sin x), B = x/(60 pi tan x), x = the argument (0h 1m to 6h) as an angle, 15 degrees to the hour;
   and leaf 242, Ceres, tables I and III: every column against the values above and below (fourth differences). Claude Opus 5.6 at effort max, 27 December 2026"""
import os
import re, sys, math
W = os.environ.get('GAUSS_WORK', './'); q = sys.argv[1] if len(sys.argv) > 1 else 'original'; t = open(W + 'rd/VI/gauss_werke_06_%s.tex' % q, encoding='utf-8').read()
def leaf(l): i = t.index('\\SourceLeaf{%d}' % l); j = t.find('\\SourceLeaf{%d}' % (l + 1), i); return t[i:j]
def log(x): return round(math.log10(x) + 10, 4)
n = bad = 0
for l, start in ((174, 1), (175, 120), (176, 240)):
    s = leaf(l); H = 0; last = None; seen = []
    for r in re.split(r'\\\\(?:\[[^\]]*\])?', s):
        c = [re.sub(r'\s+', ' ', x) for x in r.split('&')]
        if len(c) < 3: continue
        a = re.findall(r'\$([^$]*)\$', c[0][-60:]); A = re.search(r'(\d)[.,{}]+(\d{4})', c[1]); B = re.search(r'(\d)[.,{}]+(\d{4})', c[2])
        if not A or not a: 
            if re.search(r'\d', c[1] + c[2]) and 'multicolumn' not in r: print(l, 'not read', r[:80])
            continue
        h = re.search(r'(\d+)\^\{?\\mathrm\{? ?h\}?\}?', a[-1]); mi = re.findall(r'\d+', re.sub(r'\d+\^\{?\\mathrm\{? ?h\}?\}?', '', a[-1])); H = int(h.group(1)) if h else H; m = 60 * H + int(mi[-1])
        if last is not None and m not in (last, last + 1): print(l, 'argument jumps from', divmod(last, 60), 'to', divmod(m, 60))
        last = m; seen.append(m); x = math.radians(m / 4); la, lb = log(x / (60 * math.pi * math.sin(x))), (log(x / (60 * math.pi * math.tan(x))) if m < 360 else None); n += 2
        va = float(A.group(1) + '.' + A.group(2)); vb = float(B.group(1) + '.' + B.group(2)) if B else None
        if abs(va - la) > .00011: print(l, '%dh %dm' % divmod(m, 60), 'log A', va, 'calculated', la); bad += 1
        if vb is not None and lb is not None and abs(vb - lb) > .00011: print(l, '%dh %dm' % divmod(m, 60), 'log B', vb, 'calculated', lb); bad += 1
    print(l, 'from', divmod(seen[0], 60), 'to', divmod(seen[-1], 60), 'rows', len(seen), 'different arguments', len(set(seen)))
print(q, 'values', n, 'do not agree', bad)
# Ceres
s = leaf(242); C = []
for b in re.findall(r'\\begin\{tabular\}\{r@.*?\\end\{tabular\}', s, re.S) or []:
    rows = []
    for r in re.split(r'\\\\(?:\[[^\]]*\])?', b):
        c = r.split('&')
        if len(c) != 8: continue
        v = [re.sub(r'\^\{(?:\\prime)+\}', '.', re.sub(r'\\hline|\\cline\{[^}]*\}|\$|\\,|\s', '', x)) for x in c]; k = re.match(r'(\d+)$', v[0])
        if k: rows.append((int(k.group(1)), [float(x.strip('.')) if re.match(r'\d+(\.\d+)?\.?$', x) else None for x in v[1:7]], v[7]))
    C.append(rows)
print('tables of 242:', [len(r) for r in C], 'missing rows', [[k for k in range(31) if k not in [x[0] for x in r]] for r in C])
for ti, rows in enumerate(C):
    for k, _, r in rows:
        if r != str(30 - k): print('table', ti + 1, 'right argument', k, r)
    # columns joined to one run 0 ... 180 degrees, signs from continuity are tried
    R = {k: v for k, v, _ in rows}; seq = [R[i][c] if i in R else None for c in range(6) for i in range(30 if c < 5 else 31)]
    for c in range(5):
        if rows[-1][0] == 30 and rows[-1][1][c] != rows[0][1][c + 1]: print('table', ti + 1, 'end of column', c + 1, rows[-1][1][c], 'start of the next', rows[0][1][c + 1])
    best = [seq[0] or 0.]
    for i, v in enumerate(seq[1:], 1):
        if v is None: best.append(None); continue
        p = 2 * (best[-1] or 0) - (best[-2] if len(best) > 1 and best[-2] is not None else best[-1] or 0); best.append(min((v, -v), key=lambda w: abs(w - p)))
    D = []
    for i in range(2, len(best) - 2):
        w = best[i - 2:i + 3]
        if None in w: print('table', ti + 1, 'empty at', i); continue
        D.append((abs(w[2] - (-w[0] + 4 * w[1] + 4 * w[3] - w[4]) / 6), i, w))
    med = sorted(d[0] for d in D)[len(D) // 2]; print('table', ti + 1, 'middle deviation', round(med, 3)); 
    for d, i, w in sorted(D, reverse=True)[:8]: print('   column', i // 30 + 1, 'row', i % 30, 'deviation', round(d, 2), w)
