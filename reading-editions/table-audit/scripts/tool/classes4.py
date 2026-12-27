# -*- coding: utf-8 -*-
"""classes4.py [original|english|german] : the marks of irregularity (*2*), (*3*) ... in the class-number table of volume II and the counts "Irreg.": the principal genus is the group of the squares of the class group of discriminant -4D;
   its order divided by its exponent is the exponent of irregularity (Disquisitiones, art. 306). Claude Opus 5.6 at effort max, 27 December 2026"""
import os
import re, sys, math, collections, time
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.environ.get('GAUSS_WORK', './') + 'tool'); q = sys.argv[1] if len(sys.argv) > 1 else 'original'; sys.argv = ['x']; import classes as C
def reduce(a, b, c):
    while True:
        if b > a or b <= -a: k = (a - b) // (2 * a); c = a * k * k + b * k + c; b += 2 * a * k
        if a > c: a, b, c = c, -b, a
        elif a == c and b < 0: b = -b
        else:
            if -a < b <= a: return a, b, c
def ext(a, b):
    x0, x1, y0, y1 = 1, 0, 0, 1
    while b: k, a, b = a // b, b, a % b; x0, x1 = x1, x0 - k * x1; y0, y1 = y1, y0 - k * y1
    return a, x0, y0
def mul(f, g, d):
    a1, b1, c1 = f; a2, b2, c2 = g; s = (b1 + b2) // 2; n = b2 - s
    e, u, v = ext(a1, a2)
    if s % e == 0: h, x, y, w = e, u, v, 0
    else: h, z, w = ext(e, s); x, y = u * z, v * z
    A = a1 // h; B = a2 // h; b3 = b2 + 2 * B * ((y * (s - b2) - w * c2) % A); a3 = A * B; return reduce(a3, b3, (b3 * b3 - d) // (4 * a3))
def irr(D):
    d = -4 * D; F = []; b = 0
    while 3 * b * b <= D:
        m = D + b * b; a = max(1, 2 * b)
        while a * a <= m:
            if m % a == 0:
                c = m // a
                if math.gcd(math.gcd(a, 2 * b), c) == 1:
                    F.append((a, 2 * b, c))
                    if not (b == 0 or 2 * b == a or a == c): F.append((a, -2 * b, c))
            a += 1
        b += 1
    one = reduce(1, 0, D); S = {mul(f, f, d) for f in F}; n = len(S); ex = 1
    for f in S:
        o = 1; g = f
        while g != one: g = mul(g, f, d); o += 1
        ex = ex * o // math.gcd(ex, o)
        if ex == n: break
    return D, n // ex
if __name__ == '__main__':
    t = open(C.W + 'rd/II/gauss_werke_02_%s.tex' % q, encoding='utf-8').read().replace('(${}^{*}$)', '(${}^{*}99^{*}$)').replace('(${}^{*}3$)', '(${}^{*}3^{*}$)').replace('(${}^{*}2$)', '(${}^{*}2^{*}$)').replace('(${}^{*}.3^{*}$)', '(${}^{*}3^{*}$)');       # 99: the mark without a number, (*)
    B = [(k, n, p, b, int(re.findall(r'\\SourceLeaf\{(\d+)\}', t[:p + 5])[-1])) for k, n, p, b in C.blocks(t)]; E = [(k, n, l, C.parse(b, l)[0], b) for k, n, p, b, l in B]; DS = sorted({D for _, _, _, L, _ in E for g, k, D, i, l in L if D != 'count' and D > 0})
    with ProcessPoolExecutor(10) as ex: R = dict(ex.map(irr, DS, chunksize=60))
    n = 0
    for k, nr, lf, L, b in E:
        for g, kk, D, i, l in L:
            if D == 'count': continue
            i = int(i) if i else 1; n += i > 1
            if i == 99 and R[D] > 1: print(k, nr, 'leaf', l, D, 'G.', g, 'row', kk, '| mark without a number | calculated', R[D])
            elif R[D] != i: print(k, nr, 'leaf', l, D, 'G.', g, 'row', kk, '| mark', i, '| calculated', R[D])
        m = re.search(r'Irreg\.\s*(\d+)', C.dots(b)); c = sum(1 for g, kk, D, i, l in L if D != 'count' and i)
        if k == 'centas' and m and int(m.group(1)) != c: print(k, nr, 'leaf', lf, 'Irreg. printed', m.group(1), '| marks', c, '| calculated', sum(R[D] > 1 for g, kk, D, i, l in L if D != 'count'))
    print(q, 'determinants', len(DS), 'marks', n)
