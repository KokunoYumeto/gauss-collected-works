# -*- coding: utf-8 -*-
"""classes2.py [original|english|german] : the rest of the class-number table of volume II (leaves 460 to 486): the counts in the last column, the sums, the largest and smallest quotients, the tables of quotients, the sums by remainder,
   and the classes of positive determinants, all recounted; -> what does not agree. Uses classes.py. Claude Opus 5.6 at effort max, 27 December 2026"""
import os
import re, sys, math, collections
sys.path.insert(0, os.environ.get('GAUSS_WORK', './') + 'tool'); q = sys.argv[1] if len(sys.argv) > 1 else 'original'; sys.argv = ['x']; import classes as C
t = open(C.W + 'rd/II/gauss_werke_02_%s.tex' % q, encoding='utf-8').read(); H, I = C.sweep(12100); GA = {}      # GA: Gauss's own number of classes by the table (centas first)
num = lambda x: float(re.sub(r'[^\d.]', '', x.replace('{,}', '.').replace(',', '.')))
for kind, n, pos, b in C.blocks(t):
    lf = int(re.findall(r'\\SourceLeaf\{(\d+)\}', t[:pos + 5])[-1]); L, heads, other = C.parse(b, lf); grp = collections.defaultdict(list); last = None
    for g, k, D, irr, l in L:
        if D == 'count':
            if len(grp[(g, k)]) != int(irr): print(kind, n, 'leaf', l, 'G.', g, 'row', k, 'printed count', irr, 'numbers in the row', len(grp[(g, k)]))
        else:
            grp[(g, k)].append(D); GA.setdefault((kind, n), {}).setdefault(D, g * k)
    x = re.sub(r'\s+', ' ', C.dots(b)); A = GA.get((kind, n), {}); gen = sum(g for g, k, D, i, l in L if D != 'count'); cl = sum(g * k for g, k, D, i, l in L if D != 'count')
    m = re.search(r'(?:Summa|Summe|Sum|Total)\s*(\d+)\D+?(\d+)', x); T = (sum(C.genera(D) for D in A), sum(H[D] for D in A if D <= 12100))
    if kind == 'centas' and m and (int(m.group(1)), int(m.group(2))) != (gen, cl): print(kind, n, 'leaf', lf, 'sum printed', m.group(1), m.group(2), '| of the printed rows', gen, cl, '| right', T)
    m = re.search(r'(?:[Ii]mpr\w*\.?(?: prim\.)?|[Uu]neig\w*\.?)\D{0,12}(\d+)', x)
    if kind == 'centas' and m:
        r = sum(I[D] for D in range(100 * (n - 1) + 1, 100 * n + 1))
        if int(m.group(1)) != r: print(kind, n, 'leaf', lf, 'improperly primitive classes printed', m.group(1), 'counted', r, '|', x[m.start():m.end()])
def cent(n): return {D: v for D, v in GA.get(('centas', n), {}).items() if 100 * (n - 1) < D <= 100 * n}
# largest and smallest quotient of each hundred
s = t[re.search(r'A544-P0485-NEGATIVE-QUOTIENTS', t).start():] if 'A544-P0485-NEGATIVE-QUOTIENTS' in t else t[t.index('\\SourceLeaf{485}'):]; s = s[:s.index('\\end{longtable}')]; n = None
for r in s.split('\\\\'):
    c = r.split('&')
    if len(c) != 4: continue
    a = re.sub(r'\D', '', c[0]); big = bool(a); n = int(a) if a else n; D = int(re.sub(r'\D', '', c[3])); v = num(c[2]); A = cent(n); Q = {d: x / math.sqrt(d) for d, x in A.items()}
    if not Q: print('no hundred', n); continue
    w = (max if big else min)(Q, key=Q.get); d = len(str(v).split('.')[1]); true = H[D] / math.sqrt(D)
    if abs(v - Q.get(D, 0)) > 1.5 * 10 ** -d or w != D: print('quotient hundred', n, 'max' if big else 'min', 'printed', v, 'for', D, '| by the table', round(Q.get(D, 0), 7), '| extreme', w, round(Q[w], 7), '| right', round(true, 7))
# table of quotients below 1/2, between 1/2 and 1, above 1
i = t.index(' 11 Det. & 24. & 1. & 56'); i = t.rindex('\\begin{longtable}', 0, i); s = C.dots(t[i:t.index('\\end{longtable}', i)])
for r in s.split('\\\\'):
    c = [re.sub(r'\D', '', x) for x in r.split('&')]
    if len(c) < 4 or not c[0]: continue
    n = int(c[0]); A = cent(n); Q = [x / math.sqrt(d) for d, x in A.items()]; R = [H[D] / math.sqrt(D) for D in range(100 * (n - 1) + 1, 100 * n + 1)]; f = lambda q: (sum(x < .5 for x in q), sum(x == .5 for x in q), sum(.5 < x < 1 for x in q), sum(x == 1 for x in q), sum(x > 1 for x in q)); p = [x for x in c[1:] if x]
    a, r_ = f(Q), f(R); p3 = [int(p[0]), int(p[-2]), int(p[-1])]
    if (a[0], a[2], a[4]) != tuple(p3) or n == 11: print('quotients hundred', n, 'printed', p, '| by the table', a, '| right', r_)
