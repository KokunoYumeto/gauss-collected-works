# -*- coding: utf-8 -*-
"""digits_tokens.py V ... : third way, for the cells that digits_cells.py and digits_geo.py could not confirm: all strings of figures on the page are read, wherever they stand, and our number is looked for among them, near its row where the row is known.
   DIR/tok_V.json: the cells still open, with "near" (a string that differs in one figure, with its place) or without. Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, os, re, json, collections, numpy as np
W = os.environ.get('GAUSS_WORK', './'); DIR = os.environ.get('DIG', 'digits2'); os.environ['DIG'] = DIR; sys.path.insert(0, W + 'tool'); sys.path.insert(0, W + 'look'); import digits_fit as D
def tokens(box, lp, I, f):
    "chains of glyphs on one page: I glyph numbers, f widest gap in widths of a figure"
    b = box[I]; dg = lp[I][:, :10].max(1) > -1.4; w = float(np.median(b[dg, 2])) if dg.sum() > 5 else 18.; o = np.argsort(b[:, 0]); x, y, ww, h = (b[o, k].astype(float) for k in range(4)); n = len(o); nxt = -np.ones(n, int); pv = -np.ones(n, int); r = x + ww
    for a in range(n):
        j = a + 1
        while j < n and x[j] < r[a] + f * w:
            if x[j] > r[a] - .45 * w and min(y[a] + h[a], y[j] + h[j]) - max(y[a], y[j]) > .4 * min(h[a], h[j]):
                if pv[j] < 0: nxt[a] = j; pv[j] = a
                break
            j += 1
    T = []
    for a in range(n):
        if pv[a] < 0:
            c = [a]
            while nxt[c[-1]] >= 0: c.append(nxt[c[-1]])
            T.append(np.array([I[o[k]] for k in c]))
    return T
def main(v):
    import unver; L = unver.left(v); z = np.load(W + DIR + '/logp.npz'); VS = [str(x) for x in z['vols']]; o0 = int(z['off'][VS.index(v)]); G, R = D.load(v); box = G['box']; page = G['page']; LP = z['lp'][o0:o0 + len(page)]; ok = np.flatnonzero((box[:, 3] >= 13) & (box[:, 3] < 60) & (box[:, 2] < 64)); byp = collections.defaultdict(list)
    for g in ok: byp[int(page[g])].append(g)
    ry = {}
    for c in json.load(open(W + DIR + '/geo_%s.json' % v, encoding='utf-8')):
        if c.get('box') and (c['state'] in ('same', 'more')) and len(c['f']) >= 2: ry.setdefault((c['row'], c['leaf']), []).append((c['box'][1] + c['box'][3]) / 2)
    TK = {}; out = []; done = 0; used = collections.Counter()
    def tk(n):
        if n not in TK:
            I = np.array(byp.get(n, []), int); TK[n] = []
            if len(I) > 3:
                for f in (1.0, 1.7, 2.8): TK[n] += [t for t in tokens(box, LP, I, f) if len(t) >= 2]
        return TK[n]
    for c in L:
        s = [int(x) for x in re.sub(r'\D', '', c['text'])]; m = len(s)
        if m < 2 or m > 24: c['tok'] = 'short'; out.append(c); continue
        best = None; found = False; leaf = R[c['row']]['leaf']
        for n in dict.fromkeys((c['leaf'], leaf, leaf + 1, R[c['row']]['leaf0'])):
            y = ry.get((c['row'], n)); y = float(np.median(y)) if y else None
            for t in tk(n):
                if m > 2: t = t[LP[t][:, 10] < -.9]              # commas, accents and the like between the figures
                if len(t) < m: continue
                q = LP[t]; e = np.exp(q[:, :10] - q[:, :10].max(1, keepdims=True)); e /= e.sum(1, keepdims=True); am = e.argmax(1)
                for a in range(len(t) - m + 1):
                    p = e[np.arange(a, a + m), s]; bad = int(((p < .3) & (am[a:a + m] != s)).sum())
                    if bad > (1 if m >= 4 else 0): continue
                    cy = float(np.median(box[t[a:a + m], 1] + box[t[a:a + m], 3] / 2)); far = y is not None and abs(cy - y) > 70
                    if bad == 0 and not far: found = True; break
                    k = (bad + (1.5 if far else 0), -float(np.log(np.maximum(p, 1e-6)).sum()))
                    if best is None or k < best[0]: b = box[t[a:a + m]]; best = (k, n, [int(b[:, 0].min()), int(b[:, 1].min()), int((b[:, 0] + b[:, 2]).max()), int((b[:, 1] + b[:, 3]).max())], ''.join(map(str, am[a:a + m])), bad, far)
                if found: break
            if found: break
        if found: done += 1; continue
        if best: c['near'] = {'leaf': best[1], 'box': best[2], 'read': best[3], 'bad': best[4], 'far': best[5]}
        out.append(c)
    json.dump(out, open(W + DIR + '/tok_%s.json' % v, 'w', encoding='utf-8'), ensure_ascii=False); return v, len(L), done, len(out), sum(c.get('tok') == 'short' for c in out), sum('near' in c and c['near']['bad'] == 1 and not c['near']['far'] for c in out), sum('near' in c and c['near']['bad'] == 0 for c in out), collections.Counter(c['leaf'] for c in out if c.get('tok') != 'short').most_common(9)
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(8) as ex:
        for r in ex.map(main, sys.argv[1:]): print('%s open %d confirmed %d left %d (one figure long %d, one figure other %d, elsewhere on the page %d)' % r[:7], r[7])
