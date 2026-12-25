# -*- coding: utf-8 -*-
"""digits_relines.py : makes the lines again, with the height of each figure's middle put right by its kind (old-style figures: 6 and 8 stand high, 3 4 5 7 9 low) -> digits/V_line2.npy; digits_fit.load takes them where they exist. Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, os, numpy as np
W = os.environ.get('GAUSS_WORK', './'); DIR = os.environ.get('DIG', 'digits')
def pagelines(X, Y, w, isd, H):
    "X left, Y corrected middle, w width; chains from left to right over curved lines"
    o = np.argsort(X); ln = []; asg = np.zeros(len(X), np.int32)          # ln: [y, last right end, digits seen]
    for g in o:
        y, x = Y[g], X[g]; best = None
        for k, l in enumerate(ln):
            dy = abs(l[0] - y); gap = x - l[1]
            if gap < -8: continue
            t = H * .42 if gap < 60 else H * .47
            if dy < t and (best is None or dy < best[0]): best = (dy, k)
        if best is None: ln.append([y, x + w[g], 1]); asg[g] = len(ln) - 1
        else:
            k = best[1]; l = ln[k]; a = .35 if isd[g] else .12; l[0] = l[0] * (1 - a) + y * a; l[1] = x + w[g]; l[2] += 1; asg[g] = k
    m = {k: float(np.median(Y[asg == k])) for k in range(len(ln))}; r = {k: i for i, k in enumerate(sorted(m, key=m.get))}; return np.array([r[k] for k in asg], np.int32)
if __name__ == '__main__':
    z = np.load(W + DIR + '/logp.npz'); LP = z['lp']
    for v, o in zip(z['vols'], z['off']):
        q = np.load(W + DIR + '/%s_glyphs.npz' % v); box, dy, page = q['box'], q['dy'], q['page']; lp = LP[o:o + len(box)]; c = lp[:, :10].argmax(1); isd = lp[:, 10] < -.7; yc = box[:, 1] + box[:, 3] / 2
        off = np.array([np.median(dy[isd & (c == d)]) if (isd & (c == d)).sum() > 50 else 0 for d in range(10)]); off -= np.median(off[[0, 1, 2]])
        if not dy.any(): off = np.array({'II': [0, 0, 0, 3.5, 3, 3, -5, 3.5, -5, 3.5], 'IV': [0, 0, 0, 4.5, 3.5, 3.5, -4.5, 4, -4.2, 4], 'V': [0, 0, 0, 3, 2.1, 2.5, -3.5, 2.8, -3.2, 2.5], 'VI': [0, 0, 0, 4, 3, 3.5, -4.5, 3, -4.2, 3.5]}.get(str(v), [0.] * 10))          # digits_img2.py gives no lines of its own
        Y = yc - np.where(isd, off[c], 0); out = np.zeros(len(box), np.int32); n1 = n2 = 0
        for n in np.unique(page):
            I = np.flatnonzero(page == n); D = I[isd[I]]
            # distance of the lines: from figures one above the other
            H = 52.0
            if len(D) > 60:
                x, y = box[D, 0], Y[D]; k = np.argsort(y); g = []
                for a in np.random.default_rng(1).choice(len(D), min(200, len(D)), replace=False):
                    b = y[(np.abs(x - x[a]) < 30) & (y > y[a] + 26)]
                    if len(b): g.append(b.min() - y[a])
                if len(g) > 20: H = float(np.clip(np.median(g), 38, 75))
            out[I] = pagelines(box[I, 0], Y[I], box[I, 2], isd[I], H); n1 += len(np.unique(q['line'][I])); n2 += len(np.unique(out[I]))
        np.save(W + DIR + '/%s_line2.npy' % v, out); print(v, 'offsets', off.round(1).tolist(), 'lines before', n1, 'now', n2, flush=True)
