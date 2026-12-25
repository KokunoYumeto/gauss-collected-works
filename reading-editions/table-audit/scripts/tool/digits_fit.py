# -*- coding: utf-8 -*-
"""digits_fit.py V [...] : matches the glyphs of digits_img.py with the rows of our original, trains a small network on them and writes digits/suspects.json: every table figure in which the scan shows another digit than our text (the network that judges a page has never seen it), and digits/coverage.json.
First labels: rows whose number of digits and whose gaps fit a printed line. Then three rounds of matching and training. Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, os, json, time, numpy as np
from concurrent.futures import ProcessPoolExecutor
W = os.environ.get('GAUSS_WORK', './'); DIR = os.environ.get('DIG', 'digits'); T0 = time.time()
def log(*a): print('%4ds' % (time.time() - T0), *a, flush=True)
def load(v):
    z = np.load(W + DIR + '/%s_glyphs.npz' % v); G = {k: z[k] for k in ('im', 'box', 'line', 'dy', 'page')}; f = W + DIR + '/%s_line2.npy' % v
    if os.path.exists(f): G['line'] = np.load(f)          # digits_relines.py
    R = json.load(open(W + DIR + '/%s_rows.json' % v, encoding='utf-8')); seen = {}; Q = []
    for r in R:                                             # a table inside another one had been read twice
        k = (r['file'], r['leaf'], r['digits']); w = seen.setdefault(k, [])
        if any(abs(r['at'] - x) < 400 and r['table'] != y for x, y in w): continue
        w.append((r['at'], r['table'])); Q.append(r)
    return G, Q
def lines(G):
    "page -> list of lines, each an array of glyph numbers from left to right"
    o = np.lexsort((G['box'][:, 0], G['line'], G['page'])); P = {}; k = np.stack([G['page'][o], G['line'][o]], 1); c = np.flatnonzero((np.diff(k, axis=0) != 0).any(1)) + 1
    for s in np.split(o, c): P.setdefault(int(G['page'][s[0]]), []).append(s)
    return P
def first(v):
    "labels from rows whose digit count and gaps fit"
    G, R = load(v); P = lines(G); Y = []; box = G['box']; X = []
    by = {}
    for i, r in enumerate(R): by.setdefault(r['leaf'], []).append(i)
    for n, I in by.items():
        L = P.get(n, []); used = {}
        for l in L:
            l = l[box[l, 3] >= 18]
            if len(l) >= 8: used.setdefault(len(l), []).append(l)
        last = -1
        for i in I:
            r = R[i]; d = r['digits']; own = np.array(r['own'])
            if len(d) < 10 or any(any(ch.isalpha() for ch in c) for c in r['cells']): continue
            for l in used.get(len(d), []):
                b = box[l]; gap = b[1:, 0] - b[:-1, 0] - b[:-1, 2]; e = own[1:] != own[:-1]
                if e.sum() < 2 or (~e).sum() < 4: continue
                if np.percentile(gap[~e], 90) < np.percentile(gap[e], 10) and gap[e].min() > 1.2 * np.median(gap[~e]): Y += [(int(g), int(c)) for g, c in zip(l, d)]; break
        for l in L:
            if len(l) > 46: X += l[::3].tolist()
    return v, Y, X
def match(a):
    "rows of one volume against the lines: list of (row, page, glyph, place in row)"
    v, n, idx, LP, lens, rws = a      # LP: list of arrays (glyphs x 11) of log probabilities, one for each line
    k = len(LP); 
    if not k: return []
    L = max(lens); A = np.full((k, L, 11), -9.0, np.float32); C = np.full((k, L), 50.0, np.float32)
    for j, q in enumerate(LP): A[j, :len(q)] = q; C[j, :len(q)] = np.where(q[:, 10] > -.7, .15, 1.8)
    S = np.maximum(A[:, :, :10] + 3, -3); CC = np.concatenate([np.zeros((k, 1), np.float32), np.cumsum(C, 1)], 1); out = []; gt = 2.5
    # tables
    tabs = {}
    for i, r in rws: tabs.setdefault(r[0], []).append((i, r[1]))
    for t, rr in tabs.items():
        E = []
        for i, d in rr:
            H = np.zeros((k, L + 1), np.float32)
            for ch in d:
                M = H - gt; M[:, 1:] = np.maximum(M[:, 1:], H[:, :-1] + S[:, :, int(ch)]); H = np.maximum.accumulate(M + CC, 1) - CC
            E.append(M.max(1))
        # path through the lines
        V = E[0].copy(); B = [np.full(k, -1)]; N0 = 0.0
        for q in range(1, len(rr)):
            j0 = int(V.argmax()); a1 = np.full(k, V[j0] - 1.5, np.float32); b1 = np.full(k, j0)
            for st, bo in ((1, 2.0), (2, .5)):
                if k > st:
                    z = V[:-st] + bo; m = z > a1[st:]; a1[st:][m] = z[m]; b1[st:][m] = np.arange(k - st)[m]
            V = E[q] + a1; B.append(b1)
        j = int(V.argmax()); path = []
        for q in range(len(rr) - 1, -1, -1): path.append((q, j)); j = int(B[q][j]) if q else j
        for q, j in path:
            i, d = rr[q]; e = E[q][j]
            if e < 1.1 * len(d): continue
            m = lens[j]; s = S[j]; c = C[j]; h = [[0.0] * (m + 1)]; bp = []
            for ch in d:
                p = h[-1]; w = int(ch); row = [p[0] - gt]; b = [1]; best = row[0]
                for g in range(m):
                    x = p[g] + s[g][w]; y = p[g + 1] - gt; z = row[-1] - c[g]
                    if x >= y and x >= z: row.append(x); b.append(0)
                    elif y >= z: row.append(y); b.append(1)
                    else: row.append(z); b.append(2)
                h.append(row); bp.append(b)
            g = max(range(m + 1), key=lambda z: h[-1][z]); x = len(d); al = []
            while x > 0:
                w = bp[x - 1][g]
                if w == 0: al.append((g - 1, x - 1)); g -= 1; x -= 1
                elif w == 1: x -= 1
                else: g -= 1
            out.append((i, j, float(e), al[::-1]))
    return [(i, idx[j], e, [(int(g), int(p)) for g, p in al]) for i, j, e, al in out]
def main(VS):
    import torch, torch.nn as nn, torch.nn.functional as F
    torch.manual_seed(1); dev = 'cuda'; G = {}; R = {}; P = {}; off = {}; n = 0
    for v in VS: G[v], R[v] = load(v); P[v] = lines(G[v]); off[v] = n; n += len(G[v]['im'])
    im = torch.from_numpy(np.concatenate([G[v]['im'] for v in VS])).to(dev); box = np.concatenate([G[v]['box'] for v in VS]); ft = torch.from_numpy(np.stack([box[:, 3] / 64, box[:, 2] / 64, np.concatenate([G[v]['dy'] for v in VS]) / 32], 1).astype(np.float32)).to(dev)
    vol = np.concatenate([np.full(len(G[v]['im']), i) for i, v in enumerate(VS)]); fold = (np.concatenate([G[v]['page'] for v in VS]) * 7 + vol) % 3; log(n, 'glyphs')
    class Net(nn.Module):
        def __init__(s):
            super().__init__(); s.c = nn.Sequential(nn.Conv2d(1, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.Conv2d(32, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2), nn.Conv2d(32, 64, 3, padding=1), nn.BatchNorm2d(64), nn.ReLU(), nn.Conv2d(64, 64, 3, padding=1), nn.BatchNorm2d(64), nn.ReLU(), nn.MaxPool2d(2), nn.Conv2d(64, 96, 3, padding=1), nn.BatchNorm2d(96), nn.ReLU(), nn.MaxPool2d(2)); s.f = nn.Sequential(nn.Linear(96 * 25 + 3, 160), nn.ReLU(), nn.Dropout(.25), nn.Linear(160, 11))
        def forward(s, x, f): return s.f(torch.cat([s.c(x).flatten(1), f], 1))
    def fit(ix, y, ep):
        ix = torch.as_tensor(ix, device=dev); y = torch.as_tensor(y, device=dev); m = Net().to(dev); N = len(ix); B = 1024; st = max(1, N // B) * ep; o = torch.optim.AdamW(m.parameters(), 1e-3, weight_decay=.02); sch = torch.optim.lr_scheduler.OneCycleLR(o, 4e-3, total_steps=st + ep + 1); cw = torch.bincount(y, minlength=11).float().clamp(min=1); cw = (cw.sum() / 11 / cw).clamp(max=4).sqrt()
        for e in range(ep):
            q = torch.randperm(N, device=dev)
            for k in range(0, N - B + 1 if N > B else 1, B):
                j = ix[q[k:k + B]]; x = im[j].float().div_(255)[:, None]; sx, sy = np.random.randint(-2, 3, 2); x = torch.roll(x, (int(sx), int(sy)), (2, 3)); l = F.cross_entropy(m(x, ft[j]), y[q[k:k + B]], weight=cw, label_smoothing=.03); o.zero_grad(set_to_none=True); l.backward(); o.step(); sch.step()
        return m.eval()
    @torch.no_grad()
    def prob(m, ix):
        out = torch.empty((len(ix), 11), device=dev); ix = torch.as_tensor(ix, device=dev)
        for k in range(0, len(ix), 8192): j = ix[k:k + 8192]; out[k:k + 8192] = F.log_softmax(m(im[j].float().div_(255)[:, None], ft[j]), 1)
        return out.cpu().numpy()
    with ProcessPoolExecutor(18) as ex:
        ix, y = [], []
        for v, Y, X in ex.map(first, VS): ix += [off[v] + g for g, _ in Y] + [off[v] + g for g in X[:4000]]; y += [c for _, c in Y] + [10] * len(X[:4000]); log('first labels', v, len(Y), 'digits')
        ix, y = np.array(ix), np.array(y); LPg = np.empty((n, 11), np.float32); m = fit(ix, y, 8); LPg[:] = prob(m, np.arange(n)); log('round 0: agrees with its labels', round(float((LPg[ix].argmax(1) == y).mean()), 4))
        for rd in range(3):
            J = []
            for v in VS:
                by = {}
                for i, r in enumerate(R[v]):
                    for z in {r['leaf'], r['leaf0']}: by.setdefault(z, []).append((i, (r['table'], r['digits'])))
                for z, rr in by.items():
                    L = [(q, l) for q, l in enumerate(P[v].get(z, [])) if len(l) >= 2]
                    if L: J.append((v, z, [q for q, _ in L], [LPg[off[v] + l] for _, l in L], [len(l) for _, l in L], rr))
            M = {}
            for (v, z, *_), o in zip(J, ex.map(match, J, chunksize=6)):
                for i, q, e, al in o:
                    if (v, i) not in M or e > M[(v, i)][2]: M[(v, i)] = (z, q, e, al)
            lab = {}; inl = set()
            for (v, i), (z, q, e, al) in M.items():
                l = P[v][z][q]; d = R[v][i]['digits']
                for g, p in al: lab.setdefault(off[v] + int(l[g]), []).append((v, i, p, int(d[p]), e / len(d)))
                inl.update((off[v] + l).tolist())
            one = {g: max(a, key=lambda t: t[4]) for g, a in lab.items()}; nd = sum(len(r['digits']) for v in VS for r in R[v]); log('round', rd + 1, 'rows matched', len(M), 'of', sum(len(R[v]) for v in VS), 'digits compared', len(one), 'of', nd)
            ix = np.fromiter(one.keys(), np.int64, len(one)); y = np.fromiter((a[3] for a in one.values()), np.int64, len(one)); rest = np.array([g for g in inl if g not in one and LPg[g].argmax() == 10], np.int64)
            if len(rest) > len(ix) // 3: rest = np.random.default_rng(1).choice(rest, len(ix) // 3, replace=False)
            IX = np.concatenate([ix, rest]); Y = np.concatenate([y, np.full(len(rest), 10)]); new = np.empty((n, 11), np.float32)
            for f in range(3): tr = fold[IX] != f; te = np.flatnonzero(fold == f); new[te] = prob(fit(IX[tr], Y[tr], 5 if rd < 2 else 7), te)
            LPg = new; log('   judged by a network that has not seen the page: agreement', round(float((LPg[ix].argmax(1) == y).mean()), 5))
    S = []; cov = {}
    for v in VS: cov[v] = [0, sum(len(r['digits']) for r in R[v])]
    for g, (v, i, p, d, e) in one.items():
        cov[v][0] += 1; q = LPg[g]; b = int(q.argmax())
        if b != d and np.exp(q[d]) < .3: r = R[v][i]; S.append({'v': v, 'row': i, 'leaf': int(M[(v, i)][0]), 'p': p, 'ours': d, 'scan': b if b < 10 else 'x', 'conf': round(float(np.exp(q[b])), 3), 'pours': round(float(np.exp(q[d])), 4), 'box': [int(x) for x in box[g]], 'fit': round(e, 2), 'cells': r['cells'], 'own': r['own'], 'digits': r['digits'], 'at': r['at'], 'file': r['file']})
    # digits of matched rows that found no glyph
    miss = {}
    for (v, i), (z, q, e, al) in M.items():
        r = R[v][i]; w = [p for p in range(len(r['digits'])) if p not in {b for _, b in al}]
        if w: miss['%s|%d' % (v, i)] = [int(z), w]
    S.sort(key=lambda s: (s['v'], s['leaf'], s['row'])); json.dump(S, open(W + DIR + '/suspects.json', 'w', encoding='utf-8'), ensure_ascii=False); json.dump({'cov': cov, 'miss': miss, 'unmatched': ['%s|%d' % (v, i) for v in VS for i in range(len(R[v])) if (v, i) not in M]}, open(W + DIR + '/coverage.json', 'w')); np.savez(W + DIR + '/logp.npz', lp=LPg, vols=np.array(VS), off=np.array([off[v] for v in VS]))
    log('suspects', len(S), {v: sum(s['v'] == v for s in S) for v in VS}); log('coverage', {v: '%.1f%%' % (100 * a / max(b, 1)) for v, (a, b) in cov.items()})
if __name__ == '__main__': main(sys.argv[1:])
