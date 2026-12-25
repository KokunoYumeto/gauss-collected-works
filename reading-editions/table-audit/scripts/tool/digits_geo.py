# -*- coding: utf-8 -*-
"""digits_geo.py V ... : every cell with figures of the tables of V is looked for at the place of its column in its printed line (after digits_list.py), and its figures are compared there.
   Anchors: cells that digits_cells.py found the same (three figures or more). The offsets of the columns come from the rows of the same table on the same page; a row without an anchor gets its height from its neighbours.
   Writes DIR/geo_V.json: for each cell the state (same, other, part, none, noplace), our text, what the scan reads, and the place on the page. Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, os, re, json, collections, numpy as np
W = os.environ.get('GAUSS_WORK', './'); DIR = os.environ.get('DIG', 'digits2'); os.environ['DIG'] = DIR; sys.path.insert(0, W + 'tool'); import digits_fit as D
LET = re.compile(r'[^\W\d_]{3,}'); TEX = re.compile(r'\\[A-Za-z]+\*?|\\.|[{}$]')
plain = lambda s: TEX.sub('', re.sub(r'\\(?:tfrac|frac|dfrac)', ' ', s))
def align(Q, d):
    "Q: glyphs x 11 log probabilities in reading order, d: figures; returns the list of glyph numbers (or None) for each figure, and the score"
    n, m = len(Q), len(d); S = np.full((n + 1, m + 1), -1e9); B = np.zeros((n + 1, m + 1), int); S[0, 0] = 0; sk = np.where(Q[:, 10] > -.7, -.15, -2.6) if n else np.zeros(0)
    for i in range(n + 1):
        for j in range(m + 1):
            if i and S[i - 1, j] + (sk[i - 1] if 0 < j < m else sk[i - 1] * .55) > S[i, j]: S[i, j] = S[i - 1, j] + (sk[i - 1] if 0 < j < m else sk[i - 1] * .55); B[i, j] = 1
            if j and S[i, j - 1] - 4.5 > S[i, j]: S[i, j] = S[i, j - 1] - 4.5; B[i, j] = 2
            if i and j:
                x = S[i - 1, j - 1] + max(float(Q[i - 1, d[j - 1]]), -5.0) + 1
                if x > S[i, j]: S[i, j] = x; B[i, j] = 3
    i, j = n, m; at = [None] * m
    while i or j:
        b = B[i, j]
        if b == 3: at[j - 1] = i - 1; i -= 1; j -= 1
        elif b == 1: i -= 1
        else: j -= 1
    return at, float(S[n, m])
def mode(x, w):
    x = np.sort(np.array(x, float)); k = np.searchsorted(x, x + w, 'right') - np.arange(len(x)); a = int(k.argmax()); y = x[a:a + k[a]]; return float(np.median(y)), len(y)
def main(v):
    z = np.load(W + DIR + '/logp.npz'); VS = [str(x) for x in z['vols']]; o = int(z['off'][VS.index(v)]); LP = z['lp']; G, R = D.load(v); box = G['box']; page = G['page']; import digits_cells as K; C = K.cells(v); rows = collections.defaultdict(list)
    for c in C: rows[c['row']].append(c)
    big = np.flatnonzero((box[:, 3] >= 15) & (box[:, 3] < 60) & (box[:, 2] < 60)); byp = {}; cx, cy = box[:, 0] + box[:, 2] / 2, box[:, 1] + box[:, 3] / 2
    for g in big: byp.setdefault(int(page[g]), []).append(g)
    byp = {n: np.array(x) for n, x in byp.items()}
    def anchors(i): return [c for c in rows[i] if c['state'] == 'same' and len(c['f']) >= 3 and c['agree'] >= .8 and c['box'] and c['box'][2] - c['box'][0] < 420]
    # offsets of the columns, by table, page and number of cells
    key = lambda i: (R[i]['table'], len(R[i]['cells'])); OFF = collections.defaultdict(list); A = {}; T = collections.defaultdict(list)
    for i in rows:
        a = anchors(i)
        if a: A[i] = (a[0]['leaf'], a); T[(a[0]['leaf'], R[i]['table'])].append(i)
        for p in a:
            for c in rows[i]:
                if c is not p and c['state'] == 'same' and c['leaf'] == p['leaf'] and c['box'][2] - c['box'][0] < 500: OFF[(p['leaf'],) + key(i) + (p['cell'], c['cell'])].append((c['box'][0] - p['box'][0], c['box'][2] - p['box'][0], abs(c['box'][1] - p['box'][1])))
    wide = collections.defaultdict(list)
    for k, x in OFF.items(): wide[k[1:]] += x
    M = {}
    def off(n, i, j, k):
        q = (n,) + key(i) + (j, k)
        if q not in M:
            x = OFF.get(q, []); x = x if len(x) >= 3 else wide.get(q[1:], []); x = [y for y in x if y[2] < 30]
            if len(x) < 2: M[q] = None
            else:
                l, c = mode([y[0] for y in x], 45); y = [u for u in x if abs(u[0] - l) < 45]; M[q] = (min(u[0] for u in y), max(u[1] for u in y), c, len(x)) if c >= max(2, .3 * len(x)) else None
        return M[q]
    out = []; gap = {}
    for (n, t), I in T.items():
        I.sort(); d = [np.median([b['box'][1] + b['box'][3] for b in A[j][1]]) / 2 - np.median([b['box'][1] + b['box'][3] for b in A[i][1]]) / 2 for i, j in zip(I, I[1:]) if j == i + 1]; d = [x for x in d if 25 < x < 140]; gap[(n, t)] = float(np.median(d)) if d else 0
    cen = lambda i: (float(np.median([(b['box'][1] + b['box'][3]) / 2 for b in A[i][1]])))
    def read(n, x0, x1, y, dy=24):
        g = byp.get(n)
        if g is None: return np.zeros(0, int)
        g = g[(cx[g] > x0) & (cx[g] < x1) & (np.abs(cy[g] - y) < dy)]; return g[np.argsort(cx[g])]
    for i in sorted(rows):
        for c in rows[i]:
            d = [int(ch) for ch in c['text'] if ch.isdigit()]; s = plain(c['text']); e = {k: c[k] for k in ('v', 'row', 'cell', 'leaf', 'text', 'at', 'file')}; e['old'] = c['state']; e['agree'] = c['agree']
            if LET.search(s) or len(d) > 24: e['state'] = 'words'; e['f'] = c['f']; e['box'] = c['box']; e['first'] = c['state']; out.append(e); continue
            P = []                                               # places: (page, x0, x1, y)
            if i in A:
                n, a = A[i]
                for p in a:
                    if p['cell'] == c['cell']: P.append((n, p['box'][0] - 14, p['box'][2] + 14, (p['box'][1] + p['box'][3]) / 2, 9)); continue
                    q = off(n, i, p['cell'], c['cell'])
                    if q: P.append((n, p['box'][0] + q[0] - 16, p['box'][0] + q[1] + 16, (p['box'][1] + p['box'][3]) / 2, 5 - abs(p['cell'] - c['cell']) * .1))
            else:
                for j in sorted(A, key=lambda j: abs(j - i))[:6] if False else [j for u in range(1, 9) for j in (i - u, i + u) if j in A and R[j]['table'] == R[i]['table']][:4]:
                    n, a = A[j]; g = gap.get((n, R[i]['table'])) or 0
                    if not g: continue
                    for p in a[:2]:
                        if key(j) != key(i): q = None
                        elif p['cell'] == c['cell']: q = (-16, p['box'][2] - p['box'][0] + 16)
                        else: q = off(n, j, p['cell'], c['cell'])
                        if q: P += [(n, p['box'][0] + q[0] - 14, p['box'][0] + q[1] + 14, (p['box'][1] + p['box'][3]) / 2 + (i - j) * g + u, 3 - abs(i - j) * .2) for u in (-14, 0, 14)]
            if not P: e['state'] = 'noplace'; e['box'] = c['box']; e['f'] = c['f']; out.append(e); continue
            P.sort(key=lambda x: -x[4]); best = None
            for n, x0, x1, y, _ in (P[:3] if i in A else P[:12]):
                g = read(n, x0, x1, y)
                if not len(g): continue
                at, sc = align(LP[o + g], d); sc /= len(d)
                if best is None or sc > best[0] + .05: best = (sc, n, g, at, x0, x1, y)
            if len(d) <= 6 and P and (best is None or best[0] < .4 or any(a is None or LP[o + best[2][a]][:10].argmax() != k for k, a in zip(d, best[3]))):      # the number of a name of two or three lines stands beside its last line
                n, x0, x1, y, _ = P[0]; gp = gap.get((n, R[i]['table'])) or 46
                for u in (1, 2, -1):
                    g = read(n, x0, x1, y + u * gp, 20)
                    if not len(g): continue
                    at, sc = align(LP[o + g], d); sc /= len(d)
                    if all(a is not None and LP[o + g[a]][:10].argmax() == k for k, a in zip(d, at)) and sc > .4: best = (sc, n, g, at, x0, x1, y + u * gp); e['shift'] = u; break
            if best is None: e['state'] = 'none'; n, x0, x1, y, _ = P[0]; e['leaf'] = n; e['box'] = [int(x0), int(y - 22), int(x1), int(y + 22)]; e['f'] = [None] * len(d); out.append(e); continue
            sc, n, g, at, x0, x1, y = best; f = []
            for k, a in zip(d, at):
                if a is None: f.append(None); continue
                q = LP[o + g[a]][:10]; q = np.exp(q - q.max()); q /= q.sum(); f.append((k, int(q.argmax()), round(float(q[k]), 3), round(float(q.max()), 3)))
            used = {a for a in at if a is not None}; rest = [h for h in range(len(g)) if h not in used and LP[o + g[h]][10] < -1.2]; e['f'] = f; e['leaf'] = n; e['score'] = round(sc, 2); e['read'] = ''.join('' if LP[o + h][10] > -.7 else str(int(LP[o + h][:10].argmax())) for h in g)
            u = [g[a] for a in used]; e['box'] = [int(min(box[h, 0] for h in u)), int(min(box[h, 1] for h in u)), int(max(box[h, 0] + box[h, 2] for h in u)), int(max(box[h, 1] + box[h, 3] for h in u))] if u else [int(x0), int(y - 22), int(x1), int(y + 22)]
            bad = [x for x in f if x and x[1] != x[0] and x[2] < .4]; e['state'] = 'none' if all(x is None for x in f) else 'other' if bad else 'part' if None in f else 'more' if rest else 'same'; out.append(e)
    json.dump(out, open(W + DIR + '/geo_%s.json' % v, 'w', encoding='utf-8'), ensure_ascii=False); return v, collections.Counter(e['state'] for e in out), collections.Counter((e['old'], e['state']) for e in out if e['old'] != 'same' and e['state'] == 'same'), collections.Counter((e['old'], e['state']) for e in out if e['old'] == 'same' and e['state'] != 'same')
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(8) as ex:
        for r in ex.map(main, sys.argv[1:]): print(r[0], dict(r[1]), '| now same:', {k[0]: x for k, x in r[2].items()}, '| no longer same:', {k[1]: x for k, x in r[3].items()})
