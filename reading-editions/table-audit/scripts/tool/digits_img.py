# -*- coding: utf-8 -*-
"""digits_img.py V [...] : cuts the pages with number tables into glyphs -> digits/V_glyphs.npz (images 40x40, page, line, position) and digits/V_rows.json (the rows of our original with their digits).
Part of the comparison of all table figures with the scans. Claude Opus 5.6 at effort max, 24 December 2026"""
# Limits of rows(): a table of more than 4,000 characters with a table inside it is not read, nor a row with more than 110 figures. On 24 December 2026 this left out 77,102 figures on 37 leaves (look/skipped.py lists them); look/gap_rows.py reads them.
import sys, os, re, json, numpy as np, cv2, fitz
from concurrent.futures import ProcessPoolExecutor
W = os.environ.get('GAUSS_WORK', './'); sys.path.insert(0, W + 'tool'); import coltest as ct, scanpage as sp
Z = 400 / 72
ZOOM = {('XII', n): 600 / 72 for n in (37, 71, 74, 304, 316, 418, 419)}     # pages in small type
zoom = lambda v, n: ZOOM.get((v, n), Z)
if os.environ.get('II63'): sp.P['II'] = sp.P['II63']          # the printing of 1863, scanned at 400 dpi
LEN = re.compile(r'\\(?:raisebox)\s*\{[^{}]*\}(?:\[[^\]]*\])*|\\(?:makebox|framebox)\s*(?:\[[^\]]*\]|\([^)]*\))*|\\(?:hspace\*?|vspace\*?|phantom|hphantom|vphantom|addlinespace|rule(?:\[[^\]]*\])?\{[^{}]*\})\s*\{[^{}]*\}|\\(?:hskip|vskip|kern)\s*-?[\d.]+\s*(?:pt|em|ex|mm|cm|mu)|\\parbox(?:\[[^\]]*\])*\{[^{}]*\}|^\s*\*?\s*\[-?[\d.]*\s*(?:pt|em|ex|mm|cm|\\[A-Za-z]+)\]|\\begin\{(?:tabular|array|longtable)\*?\}(?:\[[^\]]*\])?\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\}|\b[lcr|]*[pmb]\{[^{}]*\}|(?<![\d.])-?\d*\.?\d+\s*(?:pt|em|ex|mm|cm)\b(?!\s*\d)|\d*\.\d+\\(?:linewidth|textwidth|columnwidth)')     # lengths are no figures of the table
def rows(v):
    "rows of the tables: leaf, table number, file, position of the row, digits, for each digit the cell"
    out = []; tn = 0
    for f in ct.src(v):
        t = open(f, encoding='utf-8').read(); L = [(m.start(), int(re.sub(r'\D', '', next(x for x in m.groups() if x)) or 0)) for m in re.finditer(r'\\SourceLeaf\{([^}]*)\}|\\Xleaf\{[^}]*\}\{[^}]*\}\{(\d+)\}', t)]; P = [a for a, _ in L]
        import bisect
        for p, body in ct.tables(t):
            tn += 1
            if re.search(r'\\begin\{(?:tabular|array|aligned|matrix)', body) and body.count('\\begin{tabular') + body.count('\\begin{array') > 1 and len(body) > 4000: continue
            for r in ct.split(body):
                c = [(a, ct.clean(re.sub(LEN, '', re.sub(r'\\(?:SourceLeaf|Xleaf)(?:\{[^}]*\})+', '', x)))) for a, x in r]; s = ''; own = []
                for k, (a, x) in enumerate(c):
                    x = re.sub(r'\\[A-Za-z]+', ' ', x)
                    for ch in re.findall(r'\d', x): s += ch; own.append(k)
                if 2 <= len(s) <= 110:
                    k = bisect.bisect_right(P, p + r[-1][0]) - 1; k0 = bisect.bisect_right(P, p + r[0][0]) - 1
                    if k < 0: continue
                    out.append({'leaf': L[k][1], 'leaf0': L[max(k0, 0)][1], 'table': tn, 'file': os.path.basename(f), 'at': p + r[0][0], 'digits': s, 'own': own, 'cells': [x for _, x in c]})
    return out
def page(a):
    v, n = a; d = fitz.open(sp.P[v])
    if not 0 < n <= len(d): return None
    p = d[n - 1]; z = Z; k = p.get_pixmap(matrix=fitz.Matrix(z, z), colorspace=fitz.csGRAY); g = np.frombuffer(k.samples, np.uint8).reshape(k.height, k.width)
    if v in ('II',): g = cv2.GaussianBlur(g, (0, 0), 1.2); th, b = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    else: b = ((g < 140) * 255).astype(np.uint8)
    s = cv2.resize(b, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); h, w = s.shape
    def sc(a): m = cv2.getRotationMatrix2D((w / 2, h / 2), a, 1); r = cv2.warpAffine(s, m, (w, h)).sum(1).astype(float); return ((r[1:] - r[:-1]) ** 2).sum()
    A = np.arange(-1.6, 1.61, .1); a0 = max(A, key=sc); a1 = max(np.arange(a0 - .1, a0 + .101, .02), key=sc)
    H, WW = b.shape; b = cv2.warpAffine(b, cv2.getRotationMatrix2D((WW / 2, H / 2), a1, 1), (WW, H), flags=cv2.INTER_LINEAR); b = ((b > 127) * 255).astype(np.uint8)
    c = cv2.morphologyEx(b, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); N, lab, st, ce = cv2.connectedComponentsWithStats(c, connectivity=8); G = []
    for i in range(1, N):
        x, y, w1, h1, ar = st[i]
        if w1 > 100 or h1 > 88 or ar < 60 or h1 < 14 or (w1 < 8 and h1 > 20) or w1 < 5: continue
        G.append([x, y, w1, h1, i])
    # pieces of one broken digit: strong overlap in x, small gap in y
    G.sort(); used = set(); M = []
    for i, (x, y, w1, h1, q) in enumerate(G):
        if i in used: continue
        ids = [q]
        for j in range(i + 1, min(i + 6, len(G))):
            if j in used: continue
            X, Y, W1, H1, Q = G[j]
            if X > x + w1: break
            ov = min(x + w1, X + W1) - max(x, X)
            if ov > .6 * min(w1, W1) and max(y + h1, Y + H1) - min(y, Y) < 60 and (max(y, Y) - min(y + h1, Y + H1)) < 7: nx, ny = min(x, X), min(y, Y); w1, h1 = max(x + w1, X + W1) - nx, max(y + h1, Y + H1) - ny; x, y = nx, ny; ids.append(Q); used.add(j)
        M.append((x, y, w1, h1, ids))
    # lines: chains from left to right
    M.sort(key=lambda g: g[0]); ln = []; asg = []
    for g in M:
        yc = g[1] + g[3] / 2; best = None
        for k, l in enumerate(ln):
            dy = abs(l[0] - yc)
            if dy < 24 and (best is None or dy < best[0]): best = (dy, k)
        if best is None: ln.append([yc]); asg.append(len(ln) - 1)
        else: k = best[1]; ln[k][0] = ln[k][0] * .8 + yc * .2; asg.append(k)
    im = np.zeros((len(M), 40, 40), np.uint8); box = np.zeros((len(M), 4), np.int32)
    for i, (x, y, w1, h1, ids) in enumerate(M):
        m = np.isin(lab[y:y + h1, x:x + w1], ids).astype(np.uint8) * b[y:y + h1, x:x + w1]; f = 40 / 64; w2, h2 = max(1, min(40, round(w1 * f))), max(1, min(40, round(h1 * f))); r = cv2.resize(m, (w2, h2), interpolation=cv2.INTER_AREA); a, c2 = (40 - h2) // 2, (40 - w2) // 2; im[i, a:a + h2, c2:c2 + w2] = r; box[i] = (x, y, w1, h1)
    # order the lines from top to bottom and put the height of the line's middle beside each glyph
    asg = np.array(asg, np.int32); yc = box[:, 1] + box[:, 3] / 2 if len(M) else np.zeros(0); med = {k: float(np.median(yc[asg == k])) for k in set(asg.tolist())}; order = {k: i for i, k in enumerate(sorted(med, key=med.get))}
    return n, im, box, np.array([order[k] for k in asg.tolist()], np.int32), (yc - np.array([med[k] for k in asg.tolist()])).astype(np.float32) if len(M) else np.zeros(0, np.float32), a1
if __name__ == '__main__':
    for v in sys.argv[1:]:
        R = rows(v); json.dump(R, open(W + 'digits/%s_rows.json' % v, 'w', encoding='utf-8'), ensure_ascii=False); L = sorted({r['leaf'] for r in R} | {r['leaf0'] for r in R})
        with ProcessPoolExecutor(int(os.environ.get('NP', '6'))) as ex: Q = [q for q in ex.map(page, [(v, n) for n in L], chunksize=4) if q]
        np.savez(W + 'digits/%s_glyphs.npz' % v, im=np.concatenate([q[1] for q in Q]), box=np.concatenate([q[2] for q in Q]), line=np.concatenate([q[3] for q in Q]), dy=np.concatenate([q[4] for q in Q]), page=np.concatenate([np.full(len(q[1]), q[0], np.int32) for q in Q]), angle=np.array([(q[0], q[5]) for q in Q]))
        print(v, len(R), 'rows', sum(len(r['digits']) for r in R), 'digits', len(L), 'pages', sum(len(q[1]) for q in Q), 'glyphs', flush=True)
