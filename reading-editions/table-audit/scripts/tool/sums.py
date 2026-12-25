import os
# -*- coding: utf-8 -*-
"""sums.py V ... : numbers that break a sum which the other rows of their table keep. In every table the program looks for relations between columns that hold in at least 70 % of the rows (at least 8 rows):
   a + b = c and a - b = c, a + b + c = d, and running sums (c = c of the row before + a); rows where such a relation fails are shown with the value that would fit. Last figures may differ by the rounding.
   Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, re, json, collections, itertools
sys.stdout.reconfigure(encoding='utf-8'); W = os.environ.get('GAUSS_WORK', './'); sys.path.insert(0, W + 'tool'); import smooth as S
def num(s):
    s = re.sub(r'\\(?:IIIthreeSum|IVoneSum)(?:\[\])?', '', s); s = re.sub(r'^(?:IIIthreeSum|IVoneSum)(?:\[\])?', '', s); p = S.parse(s)
    if not p: return None
    a = [int(x) for x in p[1]]; q = 0; sx = len(a) >= 2 and all(len(x) <= 2 for x in p[1][1:])
    if sx:
        for x in a: q = q * 60 + x
    else: q = int(''.join(p[1]))
    return p[0] * (q + int(p[2] or 0) / 10 ** len(p[2])), len(p[2]), sx, p[0]
def main(v):
    R = json.load(open(W + 'digits2/%s_rows.json' % v, encoding='utf-8')); T = collections.defaultdict(list); out = []
    for i, r in enumerate(R): T[(r['file'], r['table'], len(r['cells']))].append((i, r))
    for key, L in T.items():
        nc = key[2]
        if len(L) < 8 or nc < 3 or nc > 26: continue
        X = [[num(c) for c in r['cells']] for _, r in L]; good = [k for k in range(nc) if sum(x[k] is not None for x in X) >= 8]
        if len(good) < 3: continue
        import statistics as st
        size = {k: st.median(abs(x[k][0]) * 10 ** x[k][1] for x in X if x[k]) for k in good}; spread = {k: len({x[k][0] for x in X if x[k]}) / sum(x[k] is not None for x in X) for k in good}; good = [k for k in good if size[k] >= 25 and spread[k] > .4]
        if len(good) < 2: continue
        dec = {k: collections.Counter(x[k][1] for x in X if x[k]).most_common(1)[0][0] for k in good}
        def rel(name, cols, f):
            ok = bad = 0; F = []
            for j, x in enumerate(X):
                try: e = f(j, x)
                except TypeError: continue
                if e is None: continue
                u = 10. ** -min(dec[c] for c in cols); 
                if abs(e) <= 2.6 * u: ok += 1
                else: bad += 1; F.append((j, e))
            if ok >= 8 and ok >= .75 * (ok + bad) and bad: out.extend((v, L[j][1]['leaf'], L[j][0], name, round(e, 6), ok, bad, ' & '.join(L[j][1]['cells'][c][:26] for c in cols)) for j, e in F); return True
        for a, b in itertools.combinations(good, 2):
            for c in good:
                if c in (a, b): continue
                if c > a: rel('c%d+c%d=c%d' % (a, b, c), (a, b, c), lambda j, x: x[a][0] + x[b][0] - x[c][0])
        for a in good:
            for c in good:
                if a != c: rel('running sum c%d of c%d' % (c, a), (a, c), lambda j, x: None if j == 0 else X[j - 1][c][0] + x[a][0] - x[c][0]); rel('running sum c%d of c%d (row before)' % (c, a), (a, c), lambda j, x: None if j == 0 else X[j - 1][c][0] + X[j - 1][a][0] - x[c][0])
        if v == 'IX' and nc in (4, 5, 6) and len(good) >= 4:
            a, b, c, d = good[-4:]
            def g(j, x):
                E = [((s * abs(x[a][0]) + x[b][0] + x[c][0] - s * abs(x[d][0]) + 30) % 60) - 30 for s in (1, -1)]; return min(E, key=abs)
            rel('a+b+c=d', (a, b, c, d), g)
    return out
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(8) as ex:
        for v, o in zip(sys.argv[1:], ex.map(main, sys.argv[1:])):
            print('==', v, len(o))
            for x in o: print(' ', x[1], 'row', x[2], x[3], '| off', x[4], '| holds in', x[5], 'fails in', x[6], '|', x[7])
