# -*- coding: utf-8 -*-
"""smooth.py V ... : numbers that do not fit the smooth run of their column. For every table column with at least eight numbers in rows that follow one another, each number is compared with the value
   that the three before and the three after it give (interpolation of the fifth degree); where the column is smooth and one number stands out, the fitting value is given. Leading figures that the print leaves out,
   and degrees, minutes and seconds are taken into account. Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, re, json, collections, statistics as st
sys.stdout.reconfigure(encoding='utf-8'); W = '<GAUSS_WORK>/'
def parse(s):
    s = re.sub(r"\\overset\\prime\\prime|\\prime\\prime|''|\^\\circ|\^0|\\quad|\\,|\\BM|\\hfill|[a-z]?\\[A-Za-z]+", ' ', s); s = s.replace("'", ' ').replace('^', ' ').strip()
    m = re.fullmatch(r'([+-]?)\s*(\d+(?:\s+\d+)*)(?:\s*([.,])\s*(\d+(?:\s+\d+)*))?', s)
    if not m: return None
    sg = -1 if m[1] == '-' else 1; a = m[2].split(); d = re.sub(r'\s', '', m[4] or ''); return sg, a, d
def cols(v):
    R = json.load(open(W + v + '_rows.json', encoding='utf-8')); run = []
    for i, r in enumerate(R + [None]):
        if r is not None and run and r['table'] == run[-1][1]['table'] and len(r['cells']) == len(run[-1][1]['cells']) and r['file'] == run[-1][1]['file']: run.append((i, r)); continue
        if len(run) >= 8:
            for k in range(len(run[0][1]['cells'])): yield k, [(i, x['leaf'], x['cells'][k]) for i, x in run]
        run = [(i, r)] if r is not None else []
def test(v):
    out = []
    for k, C in cols(v):
        P = [parse(c[2]) for c in C]; sx = sum(p is not None and len(p[1]) >= 2 and all(len(x) <= 2 for x in p[1][1:]) for p in P) > .6 * len(P)
        dec = collections.Counter(len(p[2]) for p in P if p); 
        if not dec: continue
        dd = dec.most_common(1)[0][0]; X = []; M = None; nd = min((len(''.join(p[1])) + len(p[2]) for p in P if p and len(p[2]) == dd), default=0)
        for p in P:
            if not p or len(p[2]) != dd: X.append(None); continue
            if sx:
                a = [int(x) for x in p[1]]; q = 0
                for x in a: q = q * 60 + x
                X.append(p[0] * (q * 10 ** dd + int(p[2] or 0)))
            else: X.append(p[0] * int(''.join(p[1]) + p[2]))
        if sx: M = min(60 ** len(p[1]) for p in P if p) * 10 ** dd if len({len(p[1]) for p in P if p}) > 1 else 10 ** 30
        else: M = 10 ** nd if max(len(''.join(p[1])) + len(p[2]) for p in P if p and len(p[2]) == dd) - nd >= 2 and nd >= 3 else 10 ** 30
        mod = lambda x: (x + M // 2) % M - M // 2
        E = {}
        for i in range(3, len(X) - 3):
            w = X[i - 3:i + 4]
            if None in w: continue
            t = 20 * w[3] - 15 * (w[2] + w[4]) + 6 * (w[1] + w[5]) - (w[0] + w[6]); E[i] = ((t + 10 * M) % (20 * M) - 10 * M) / 20 if M < 10 ** 30 else t / 20
        # near the ends: four points
        if len(E) < 5: continue
        med = st.median(abs(e) for e in E.values()); lim = max(2.6, 9 * med)
        big = {i for i, e in E.items() if abs(e) > lim}
        if not big or len(big) > .45 * len(E): continue
        for i in sorted(big, key=lambda i: -abs(E[i])):
            if any(j in big and abs(E[j]) > abs(E[i]) for j in range(i - 3, i + 4)): continue
            w0 = {0: 1., 1: -.75, 2: .3, 3: -.05}; rest = [abs(E[j] - E[i] * w0[abs(j - i)]) for j in range(i - 3, i + 4) if j in E]; nb = [abs(E[j]) for j in range(i - 6, i + 7) if j in E and abs(j - i) > 3]; bg = st.median(nb) if len(nb) > 2 else med      # one wrong number leaves this pattern behind, a bend of the curve does not
            if max(rest) > max(2.2, 4 * max(med, bg)) or abs(E[i]) < 6 * bg: continue
            out.append((v, C[i][1], C[i][0], k, C[i][2], round(-E[i], 1), round(med, 2), [c[2] for c in C[max(0, i - 2):i + 3]]))
    return out
if __name__ == '__main__':
    for v in sys.argv[1:]:
        L = test(v); print('=====', v, len(L))
        for x in L[:int(__import__('os').environ.get('MAXN', 60))]: print(x[1], 'row', x[2], 'col', x[3], '|', x[4], '| off by', x[5], '(median', x[6], ') |', ' ; '.join(x[7]))
