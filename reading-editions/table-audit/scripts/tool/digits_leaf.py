# -*- coding: utf-8 -*-
"""digits_leaf.py V ... : on which page a row of a table really stands (tables of ours that hold several printed pages have their page marks between them or after them). For each row the numbers of three figures and more are looked for among the strings of figures of the pages leaf-3 to leaf+3;
   where another page has clearly more of them, the row goes there: DIR/V_rows.json gets the new leaf ("leaf0" keeps the old one). Run after the rows, before digits_list.py. Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, os, re, json, collections, numpy as np
W = os.environ.get('GAUSS_WORK', './'); DIR = os.environ.get('DIG', 'digits2'); os.environ['DIG'] = DIR; sys.path.insert(0, W + 'tool'); import digits_fit as D, digits_tokens as K
def main(v):
    z = np.load(W + DIR + '/logp.npz'); VS = [str(x) for x in z['vols']]; o0 = int(z['off'][VS.index(v)]); G, _ = D.load(v); box = G['box']; page = G['page']; LP = z['lp'][o0:o0 + len(page)]; ok = np.flatnonzero((box[:, 3] >= 13) & (box[:, 3] < 60) & (box[:, 2] < 64)); byp = collections.defaultdict(list)
    for g in ok: byp[int(page[g])].append(g)
    p = W + DIR + '/%s_rows.json' % v; R = json.load(open(p, encoding='utf-8')); S = {}
    def strings(n):
        if n not in S:
            I = np.array(byp.get(n, []), int); q = []
            if len(I) > 3:
                for f in (1.0, 1.7, 2.8):
                    for t in K.tokens(box, LP, I, f): t = t[LP[t][:, 10] < -.9]; q.append(''.join(str(int(LP[g, :10].argmax())) for g in t))
            S[n] = ' '.join(q)
        return S[n]
    want = {}
    for i, r in enumerate(R):
        c = [re.sub(r'\D', '', x) for x in r['cells']]; c = [x for x in c if 3 <= len(x) <= 12]
        if len(c) < 2: continue
        n0 = r['leaf']; h = {n: sum(x in strings(n) for x in c) for n in range(n0 - 3, n0 + 4)}; b = max(h, key=lambda n: (h[n], -abs(n - n0)))
        if b != n0 and h[b] >= max(2, .5 * len(c)) and h[b] >= h[n0] + max(1, .3 * len(c)): want[i] = b
        elif h[n0] >= .5 * len(c): want[i] = n0
    mv = collections.Counter(); prev = None
    for i, r in enumerate(R):                                                       # rows that say nothing themselves go with their neighbours of the same table
        if i in want: b = want[i]
        else:
            u = next((want[j] for j in range(i - 1, max(-1, i - 6), -1) if j in want and R[j]['table'] == r['table'] and R[j]['leaf0' if 'moved' in R[j] else 'leaf'] == r['leaf']), None); w = next((want[j] for j in range(i + 1, min(len(R), i + 6)) if j in want and R[j]['table'] == r['table'] and R[j]['leaf'] == r['leaf']), None); b = u if u is not None and u == w else (u or w if (u is None) != (w is None) else r['leaf'])
        if b != r['leaf']: mv[(r['leaf'], b)] += 1; r['leaf0'] = r['leaf']; r['leaf'] = b; r['moved'] = 1
    json.dump(R, open(p, 'w', encoding='utf-8'), ensure_ascii=False); return v, len(R), sum(mv.values()), sorted(mv.items())
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(8) as ex:
        for v, n, m, k in ex.map(main, sys.argv[1:]): print(v, 'rows', n, 'moved', m, ' '.join('%d>%d:%d' % (a, b, c) for (a, b), c in k)[:700])
