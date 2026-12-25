# -*- coding: utf-8 -*-
"""digits_list.py : matches once more with the finished network (digits/logp.npz) and writes digits/list.json: the figures of our tables in which the scan shows another digit, only from rows that agree otherwise; digits/cover.json: what was compared, leaf by leaf.
digits_list.py sheets V [...] : picture sheets of these places, digits/sheet_V_n.png with digits/sheet_V.txt. Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, os, json, time, collections, numpy as np
W = os.environ.get('GAUSS_WORK', './'); DIR = os.environ.get('DIG', 'digits'); sys.path.insert(0, W + 'tool'); import digits_fit as D
def jobs():
    z = np.load(W + DIR + '/logp.npz'); LP = z['lp']; VS = [str(v) for v in z['vols']]; off = dict(zip(VS, z['off'].tolist())); G, R, P, J = {}, {}, {}, []
    for v in VS:
        G[v], R[v] = D.load(v); P[v] = D.lines(G[v]); by = {}
        for i, r in enumerate(R[v]):
            for q in {r['leaf'], r['leaf0'], r['leaf'] + 1}: by.setdefault(q, []).append((i, (r['table'], r['digits'])))
        for q, rr in by.items():
            L = [(a, l) for a, l in enumerate(P[v].get(q, [])) if len(l) >= 2]
            if L: J.append((v, q, [a for a, _ in L], [LP[off[v] + l] for _, l in L], [len(l) for _, l in L], rr))
    return LP, VS, off, G, R, P, J
def main():
    from concurrent.futures import ProcessPoolExecutor
    LP, VS, off, G, R, P, J = jobs(); M = {}
    with ProcessPoolExecutor(18) as ex:
        for (v, q, *_), o in zip(J, ex.map(D.match, J, chunksize=6)):
            for i, a, e, al in o:
                if (v, i) not in M or e > M[(v, i)][2]: M[(v, i)] = (q, a, e, al)
    json.dump({'%s|%d' % k: [int(q), int(a), round(float(e), 2), [[int(P[k[0]][q][a][g]), int(p)] for g, p in al]] for k, (q, a, e, al) in M.items()}, open(W + DIR + '/match.json', 'w'))
    own = {}                                                   # one glyph belongs to one row
    for k, (q, a, e, al) in M.items():
        l = P[k[0]][q][a]; n = len(R[k[0]][k[1]]['digits'])
        for g, p in al:
            x = (k[0], int(l[g]))
            if x not in own or e / n > own[x][0]: own[x] = (e / n, k[1], p)
    K = list(own.items()); np.savez(W + DIR + '/own.npz', vol=np.array([VS.index(k[0][0]) for k in K]), g=np.array([k[0][1] for k in K]), d=np.array([int(R[k[0][0]][k[1][1]]['digits'][k[1][2]]) for k in K]), vols=np.array(VS))
    out = []; cov = collections.defaultdict(lambda: [0, 0, 0]); rowok = {}
    byrow = collections.defaultdict(list)
    for (v, g), (e, i, p) in own.items(): byrow[(v, i)].append((p, g))
    for v in VS:
        for i, r in enumerate(R[v]):
            c = cov['%s|%d' % (v, r['leaf'])]; c[1] += len(r['digits']); a = sorted(byrow.get((v, i), []))
            if not a: continue
            q = LP[off[v] + np.array([g for _, g in a])][:, :10]; q = np.exp(q - q.max(1, keepdims=True)); q /= q.sum(1, keepdims=True); d = np.array([int(r['digits'][p]) for p, _ in a]); ok = q.argmax(1) == d; ag = ok.mean(); cov_ok = ag >= .75
            if cov_ok: c[0] += len(a); c[2] += int(ok.sum())
            rowok[(v, i)] = (float(ag), len(a))
            for k, (p, g) in enumerate(a):
                if ok[k] or q[k][d[k]] > .3 or not cov_ok: continue
                nb = ok[max(0, k - 3):k].sum() + ok[k + 1:k + 4].sum(); nn = min(3, k) + min(3, len(a) - k - 1)
                out.append({'v': v, 'row': i, 'leaf': int(M[(v, i)][0]), 'g': g, 'p': p, 'ours': int(d[k]), 'scan': int(q[k].argmax()), 'conf': round(float(q[k].max()), 3), 'px': round(float(np.exp(LP[off[v] + g][10])), 3), 'agree': round(float(ag), 3), 'n': len(a), 'near': [int(nb), int(nn)], 'box': [int(x) for x in G[v]['box'][g]], 'digits': r['digits'], 'own': r['own'], 'cells': r['cells'], 'at': r['at'], 'file': r['file']})
    json.dump(out, open(W + DIR + '/list.json', 'w', encoding='utf-8'), ensure_ascii=False); json.dump(cov, open(W + DIR + '/cover.json', 'w')); json.dump({'%s|%d' % k: x for k, x in rowok.items()}, open(W + DIR + '/rowok.json', 'w'))
    for v in VS:
        a = [c for k, c in cov.items() if k.startswith(v + '|')]; s = [o for o in out if o['v'] == v]; print(v, 'compared %d of %d (%.1f%%)' % (sum(c[0] for c in a), sum(c[1] for c in a), 100 * sum(c[0] for c in a) / max(1, sum(c[1] for c in a))), 'agree %.4f' % (sum(c[2] for c in a) / max(1, sum(c[0] for c in a))), '| other digit', len(s), 'sure', sum(o['conf'] > .8 and o['near'][0] >= o['near'][1] - 1 for o in s))
if __name__ == '__main__': main()
