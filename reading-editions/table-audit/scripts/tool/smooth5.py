import os
# -*- coding: utf-8 -*-
"""smooth5.py V ... : like smooth.py, but local: each number against the cubic through its two neighbours on either side. A single wrong number leaves the pattern 1, -2/3, 1/6 in the residues; shown are numbers with that
   pattern for which another figure (or two swapped, or two next to each other changed) gives a value that fits. Runs of a column are cut where a cell is empty; residues are taken modulo 10 (logarithms), 60 and 360 degrees.
   Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, re, json, collections
sys.stdout.reconfigure(encoding='utf-8'); W = os.environ.get('GAUSS_WORK', './'); sys.path.insert(0, W + 'tool'); import smooth as S
def val(s):
    p = S.parse(s)
    if not p: return None
    a = [int(x) for x in p[1]]; q = 0; d = 10 ** len(p[2]); sx = len(a) >= 2 and all(len(x) <= 2 for x in p[1][1:])
    if sx:
        for x in a: q = q * 60 + x
        return p[0] * (q * d + int(p[2] or 0)), len(p[2]), 2 if len(a) == 2 else 3
    return p[0] * int(''.join(p[1]) + p[2]), len(p[2]), 1
def red(e, k, d):
    for m in ((10 * 10 ** d,) if k == 1 and d >= 4 else (60 * 10 ** d, 21600 * 10 ** d) if k == 2 else (3600 * 10 ** d, 1296000 * 10 ** d) if k == 3 else ()):
        r = (e + m / 2) % m - m / 2
        if abs(r) < abs(e): e = r
    return e
def test(v):
    R = json.load(open(W + 'digits2/%s_rows.json' % v, encoding='utf-8')); T = collections.defaultdict(list); out = {}
    for r in R: T[(r['file'], r['table'], len(r['cells']))].append(r)
    for key, L in T.items():
        if len(L) < 6: continue
        for k in range(key[2]):
            C = [(r, r['cells'][k], val(r['cells'][k])) for r in L]; run = []
            for c in C + [(None, '', None)]:
                if c[2] and (not run or (c[2][1], c[2][2]) == (run[-1][2][1], run[-1][2][2])): run.append(c); continue
                if len(run) >= 6:
                    x = [c0[2][0] for c0 in run]; d, kk = run[0][2][1:]; n = len(x); E = {i: red((-x[i - 2] + 4 * x[i - 1] - 6 * x[i] + 4 * x[i + 1] - x[i + 2]) / 6., kk, d) for i in range(2, n - 2)}
                    for i, e in E.items():
                        if abs(e) < 4.4: continue
                        w = [(j, E[j] + 2 * e / 3) for j in (i - 1, i + 1) if j in E] + [(j, E[j] - e / 6) for j in (i - 2, i + 2) if j in E]
                        if len(w) < 2 or any(abs(q) > max(2.4, .3 * abs(e)) for _, q in w): continue
                        s = run[i][1]; D = [p for p, ch in enumerate(s) if ch.isdigit()]; F = []
                        for p in D:
                            for ch in '0123456789':
                                if ch != s[p]: F.append((1, s[:p] + ch + s[p + 1:]))
                        for p, q in zip(D, D[1:]):
                            if s[p] != s[q]: y = list(s); y[p], y[q] = y[q], y[p]; F.append((1, ''.join(y)))
                            for c1 in '0123456789':
                                for c2 in '0123456789':
                                    if c1 != s[p] and c2 != s[q]: F.append((2, s[:p] + c1 + s[p + 1:q] + c2 + s[q + 1:]))
                        F = sorted((m, abs(red(val(y)[0] - x[i] - e, kk, d)), y) for m, y in F if val(y) and abs(red(val(y)[0] - x[i] - e, kk, d)) <= 1.7 + .02 * abs(e))
                        if F and F[0][0] == 1: out[(run[i][0]['leaf'], run[i][0]['cells'][0][:12], k, s)] = (v, run[i][0]['leaf'], run[i][0]['cells'][0][:14], k, s, F[0][2], round(e, 1), max(abs(q) for _, q in w), ' ; '.join(c0[1] for c0 in run[max(0, i - 3):i + 4]))
                run = [c] if c[2] else []
    return sorted(out.values(), key=lambda x: x[1])
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(9) as ex:
        for v, o in zip(sys.argv[1:], ex.map(test, sys.argv[1:])):
            print('==', v, len(o))
            for x in o: print(' ', x[1], '|', x[2], '| col', x[3], '| ours', x[4], '| fits', x[5], '| off', x[6], 'rest', round(x[7], 1), '|', x[8])
