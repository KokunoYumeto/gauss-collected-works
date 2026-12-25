# -*- coding: utf-8 -*-
"""digits_img2.py DIR V [...] : as digits_img.py, but the ruled lines are taken out first, and a glyph that is too wide for one figure is also given in two or three parts (parent, cut) -> DIR/V_raw.npz, DIR/V_rows.json; digits_net.py use DIR chooses. Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, os, json, numpy as np, cv2, fitz
from concurrent.futures import ProcessPoolExecutor
W = os.environ.get('GAUSS_WORK', './'); sys.path.insert(0, W + 'tool'); import digits_img as A
def norm(m):
    h1, w1 = m.shape; f = 40 / 64; w2, h2 = max(1, min(40, round(w1 * f))), max(1, min(40, round(h1 * f))); r = cv2.resize(m, (w2, h2), interpolation=cv2.INTER_AREA); o = np.zeros((40, 40), np.uint8); a, c = (40 - h2) // 2, (40 - w2) // 2; o[a:a + h2, c:c + w2] = r; return o
def page(a):
    v, n = a; d = fitz.open(A.sp.P[v])
    if not 0 < n <= len(d): return None
    k = d[n - 1].get_pixmap(matrix=fitz.Matrix(A.zoom(v, n), A.zoom(v, n)), colorspace=fitz.csGRAY); g = np.frombuffer(k.samples, np.uint8).reshape(k.height, k.width)
    if v == 'II' and not os.environ.get('II63'): g = cv2.GaussianBlur(g, (0, 0), 1.2); b = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
    else: b = ((g < 140) * 255).astype(np.uint8)
    s = cv2.resize(b, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); h, w = s.shape
    def sc(q): r = cv2.warpAffine(s, cv2.getRotationMatrix2D((w / 2, h / 2), q, 1), (w, h)).sum(1).astype(float); return ((r[1:] - r[:-1]) ** 2).sum()
    a0 = max(np.arange(-1.6, 1.61, .1), key=sc); a1 = max(np.arange(a0 - .1, a0 + .101, .02), key=sc); H, WW = b.shape; b = ((cv2.warpAffine(b, cv2.getRotationMatrix2D((WW / 2, H / 2), a1, 1), (WW, H), flags=cv2.INTER_LINEAR) > 127) * 255).astype(np.uint8)
    # ruled lines
    vr = cv2.morphologyEx(cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((9, 1), np.uint8)), cv2.MORPH_OPEN, np.ones((95, 1), np.uint8)); hr = cv2.morphologyEx(b, cv2.MORPH_OPEN, np.ones((1, 110), np.uint8)); b = cv2.bitwise_and(b, cv2.bitwise_not(cv2.dilate(vr, np.ones((3, 5), np.uint8)) | cv2.dilate(hr, np.ones((5, 3), np.uint8))))
    c = cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); N, lab, st, ce = cv2.connectedComponentsWithStats(c, connectivity=8); G = []
    for i in range(1, N):
        x, y, w1, h1, ar = st[i]
        if w1 > 130 or h1 > 88 or ar < 45 or h1 < 11 or (w1 < 7 and h1 > 20) or w1 < 5: continue
        G.append((int(x), int(y), int(w1), int(h1), i))
    G.sort(); used = set(); M = []
    for i, (x, y, w1, h1, q) in enumerate(G):
        if i in used: continue
        ids = [q]
        for j in range(i + 1, min(i + 7, len(G))):
            if j in used: continue
            X, Y, W1, H1, Q = G[j]
            if X > x + w1: break
            ov = min(x + w1, X + W1) - max(x, X)
            if ov > .6 * min(w1, W1) and max(y + h1, Y + H1) - min(y, Y) < 60 and (max(y, Y) - min(y + h1, Y + H1)) < 7: nx, ny = min(x, X), min(y, Y); w1, h1 = max(x + w1, X + W1) - nx, max(y + h1, Y + H1) - ny; x, y = nx, ny; ids.append(Q); used.add(j)
        if h1 >= 14: M.append((x, y, w1, h1, ids))
    if not M: return None
    ws = np.array([m[2] for m in M if 18 <= m[3] <= 48]); wm = float(np.median(ws)) if len(ws) > 30 else 20.; im, box, par, cut = [], [], [], []
    for (x, y, w1, h1, ids) in M:
        m = np.isin(lab[y:y + h1, x:x + w1], ids).astype(np.uint8) * b[y:y + h1, x:x + w1]; me = len(im); im.append(norm(m)); box.append((x, y, w1, h1)); par.append(-1); cut.append(0)
        if w1 > 1.45 * wm and w1 < 5 * wm and 18 <= h1 <= 62:
            ink = (m > 0).sum(0).astype(float); ink = np.convolve(ink, [.25, .5, .25], 'same')
            for k2 in {max(2, int(w1 / wm)), max(2, round(w1 / wm)), max(2, int(np.ceil(w1 / wm)))}:
                cs = []
                for q in range(1, k2): p = w1 * q / k2; r = .32 * w1 / k2; a2, b2 = int(max(4, p - r)), int(min(w1 - 4, p + r)); cs.append(a2 + int(np.argmin(ink[a2:b2 + 1] + .02 * np.abs(np.arange(a2, b2 + 1) - p))))
                e = [0] + cs + [w1]
                if min(np.diff(e)) < 6: continue
                P = []
                for u, z in zip(e, e[1:]):
                    s2 = m[:, u:z]; r2 = np.flatnonzero(s2.any(1)); c2 = np.flatnonzero(s2.any(0))
                    if len(r2) < 10 or len(c2) < 4: P = None; break
                    P.append((s2[r2[0]:r2[-1] + 1, c2[0]:c2[-1] + 1], (x + u + int(c2[0]), y + int(r2[0]), int(c2[-1] - c2[0] + 1), int(r2[-1] - r2[0] + 1))))
                if P:
                    for s2, bx in P: im.append(norm(s2)); box.append(bx); par.append(me); cut.append(k2)
    return n, np.array(im, np.uint8), np.array(box, np.int32), np.array(par, np.int32), np.array(cut, np.int32), a1
if __name__ == '__main__':
    DIR = sys.argv[1]; os.makedirs(W + DIR, exist_ok=True)
    for v in sys.argv[2:]:
        R = A.rows(v); json.dump(R, open(W + DIR + '/%s_rows.json' % v, 'w', encoding='utf-8'), ensure_ascii=False); L = sorted({r['leaf'] for r in R} | {r['leaf0'] for r in R})
        with ProcessPoolExecutor(int(os.environ.get('NP', '6'))) as ex: Q = [q for q in ex.map(page, [(v, n) for n in L], chunksize=4) if q]
        o = np.cumsum([0] + [len(q[1]) for q in Q])[:-1]; np.savez(W + DIR + '/%s_raw.npz' % v, im=np.concatenate([q[1] for q in Q]), box=np.concatenate([q[2] for q in Q]), parent=np.concatenate([np.where(q[3] < 0, -1, q[3] + a) for q, a in zip(Q, o)]), cut=np.concatenate([q[4] for q in Q]), page=np.concatenate([np.full(len(q[1]), q[0], np.int32) for q in Q]), angle=np.array([(q[0], q[5]) for q in Q])); print(v, len(R), 'rows', len(L), 'pages', sum(len(q[1]) for q in Q), 'glyphs and parts', flush=True)
