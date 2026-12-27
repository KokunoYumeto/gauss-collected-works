# -*- coding: utf-8 -*-
"""classes3.py [original|english|german] : positive determinants of volume II (leaves 485, 486): number of genera and of properly primitive classes recounted by periods of reduced forms (Disquisitiones, art. 183 to 187);
   and the sums by remainders below the two tables of 800 negative determinants (leaves 482, 484). Claude Opus 5.6 at effort max, 27 December 2026"""
import os
import re, sys, math, collections
sys.path.insert(0, os.environ.get('GAUSS_WORK', './') + 'tool'); q = sys.argv[1] if len(sys.argv) > 1 else 'original'; sys.argv = ['x']; import classes as C
t = open(C.W + 'rd/II/gauss_werke_02_%s.tex' % q, encoding='utf-8').read(); H, I = C.sweep(12100)
def hpos(D):
    "properly primitive classes of positive non-square determinant D: periods of reduced forms (a, b, -a')"
    s = math.isqrt(D); F = set()
    for b in range(1, s + 1):
        n = D - b * b
        for a in range(1, n + 1):
            if n % a == 0 and (a + b) ** 2 > D and (a - b < 0 or (a - b) ** 2 < D):
                if math.gcd(math.gcd(a, 2 * b), n // a) == 1: F.add((a, b, -(n // a))); F.add((-a, b, n // a))
    k = 0
    while F:
        f = F.pop(); k += 1; g = f
        while True:
            a, b, c = g; m = abs(c); B = s - ((s + b) % m); g = (c, B, (B * B - D) // c)
            if g == f: break
            F.discard(g)
    return k
def gpos(D):
    "number of genera (Disquisitiones, art. 229 to 231, 261)"
    r = 0; m = D
    while m % 2 == 0: m //= 2
    p = 3
    while p * p <= m:
        if m % p == 0:
            r += 1
            while m % p == 0: m //= p
        p += 2
    if m > 1: r += 1
    k = D % 8; mu = r + (0 if D % 4 == 1 else 2 if k == 0 else 1); return 2 ** (mu - 1) if mu else 1
i = re.search(r'\{\w+-class-count-positive\}', t).start(); s = t[i:t.index('\\SourceLeaf{487}', i)]; parts = re.split(r'(?=\\begin\{longtable\})', s)[1:]; names = ['1', '2', '3', '9', '10', 'rest']; tot = 0
for nm, b in zip(names, parts):
    L, heads, other = C.parse(b, 485 if nm in '123' else 486); S = collections.Counter(); per = collections.defaultdict(list)
    for g, k, D, irr, l in L:
        if D == 'count': continue
        tot += 1; S[D] += 1; per[g].append(D)
        if math.isqrt(D) ** 2 == D: print('hundred', nm, 'square', D, 'under', g, k); continue
        r = (gpos(D), hpos(D) // gpos(D))
        if r != (g, k): print('hundred', nm, D, 'stands under G.', g, k, '| is G.', *r)
    for g, a, c, l in heads:
        n = len([d for d in per[g] if math.isqrt(d) ** 2 != d]); w = sum(gpos(d) and hpos(d) for d in per[g] if math.isqrt(d) ** 2 != d)
        if a and int(a) != n or c and int(c) != w: print('hundred', nm, 'G.', g, 'printed', a, c, '| counted without squares', n, w, '| with squares', len(per[g]))
    if nm != 'rest': lo = 100 * (int(nm) - 1); print('hundred', nm, 'missing', [(D, gpos(D), hpos(D) // gpos(D)) for D in range(lo + 1, lo + 101) if not S[D] and math.isqrt(D) ** 2 != D], 'twice', [D for D in S if S[D] > 1])
print('positive determinants', tot, other)
# sums by remainders
GA = {}
for kind, n, pos, b in C.blocks(t):
    if kind == 'octingenti':
        for g, k, D, irr, l in C.parse(b, 0)[0]:
            if D != 'count': GA.setdefault(n, {})[D] = g * k
A7, A13 = GA['15n7'], GA['15n13']; T7 = range(7, 12000, 15); T13 = range(13, 12000, 15)
for nm, A, T in (('15n+7', A7, T7), ('15n+13', A13, T13)):
    print(nm, 'by the table: mod 8', {r: sum(v for d, v in A.items() if d % 8 == r and d in T) for r in (0, 4, 2, 6, 1, 5, 3, 7)}, 'sum', sum(v for d, v in A.items() if d in T)); print('   right:      mod 8', {r: sum(H[d] for d in T if d % 8 == r) for r in (0, 4, 2, 6, 1, 5, 3, 7)}, 'sum', sum(H[d] for d in T))
    print('   by the table: mod 7', {r: (sum(1 for d in T if d % 7 == r), sum(v for d, v in A.items() if d % 7 == r and d in T)) for r in (0, 1, 2, 4, 3, 5, 6)}); print('   right:      mod 7', {r: (sum(1 for d in T if d % 7 == r), sum(H[d] for d in T if d % 7 == r)) for r in (0, 1, 2, 4, 3, 5, 6)})
    print('   improperly primitive', sum(I[d] for d in T), 'genera', sum(C.genera(d) for d in T)); Q = [H[d] / math.sqrt(d) for d in T]; print('   quotients below .3 .4 .5 .6', [sum(x < .3 for x in Q)] + [sum(a <= x < b for x in Q) for a, b in ((.3, .4), (.4, .5), (.5, .6))] + [sum(x >= .6 for x in Q)])
