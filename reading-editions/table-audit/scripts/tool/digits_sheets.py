# -*- coding: utf-8 -*-
"""digits_sheets.py NAME CONF V [...] : picture sheets of the places of digits/list.json -> digits/NAME_n.png, with digits/NAME.json (the places in the order of the sheets). Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, os, json, re, numpy as np, cv2, fitz
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont
W = os.environ.get('GAUSS_WORK', './'); DIR = os.environ.get('DIG', 'digits'); sys.path.insert(0, W + 'tool'); import scanpage as sp
if os.environ.get('II63'): sp.P['II'] = sp.P['II63']
Z = 400 / 72; CW, CH, COL, ROW = 470, 84, 4, 21
def pic(a):
    v, n, ang, boxes = a; p = fitz.open(sp.P[v])[n - 1]; k = p.get_pixmap(matrix=fitz.Matrix(Z, Z), colorspace=fitz.csGRAY); g = np.frombuffer(k.samples, np.uint8).reshape(k.height, k.width); H, WW = g.shape; g = cv2.warpAffine(g, cv2.getRotationMatrix2D((WW / 2, H / 2), ang, 1), (WW, H), flags=cv2.INTER_AREA, borderValue=255); out = []
    for x, y, w, h in boxes:
        cx, cy = x + w // 2, y + h // 2; x0, y0 = cx - 200, cy - 27; c = np.full((54, 400), 255, np.uint8); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(WW, x0 + 400), min(H, y0 + 54); c[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] = g[Y0:Y1, X0:X1]; c = cv2.resize(c, (CW - 10, 62), interpolation=cv2.INTER_AREA); out.append((c, (CW - 10) * (200 - w / 2) / 400, (CW - 10) * (200 + w / 2) / 400))
    return out
def cellof(s):
    k = s['own'][s['p']]; c = s['cells'][k]; j = s['p'] - s['own'].index(k); q = -1; o = ''
    for ch in c:
        if ch.isdigit():
            q += 1
            if q == j: o += '<' + ch + '>'; continue
        o += ch
    m = o.index('<'); return o[max(0, m - 14):m + 16]
def sheets(name, S):
    A = {}; ang = {}
    for v in {s['v'] for s in S}: ang.update({(v, int(n)): float(a) for n, a in np.load(W + DIR + '/%s_glyphs.npz' % v)['angle']})
    for i, s in enumerate(S): A.setdefault((s['v'], s['leaf']), []).append(i)
    J = [(v, n, ang[(v, n)], [S[i]['box'] for i in I]) for (v, n), I in A.items()]; C = [None] * len(S)
    with ProcessPoolExecutor(10) as ex:
        for I, o in zip(A.values(), ex.map(pic, J, chunksize=2)):
            for i, c in zip(I, o): C[i] = c
    F = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 15); per = COL * ROW
    for q in range(0, len(S), per):
        T = S[q:q + per]; im = Image.new('L', (COL * CW, ((len(T) + COL - 1) // COL) * CH), 255); g = ImageDraw.Draw(im)
        for j, s in enumerate(T):
            x, y = (j % COL) * CW, (j // COL) * CH; c, a, b = C[q + j]; im.paste(Image.fromarray(c), (x, y + 18)); g.text((x + 2, y), '%d) %s %d  %s  ours %d, scan %d (%.2f)' % (q + j + 1, s['v'], s['leaf'], cellof(s), s['ours'], s['scan'], s['conf']), font=F, fill=0); g.line((x + a, y + 81, x + b, y + 81), fill=0, width=2)
        im.save(W + DIR + '/%s_%d.png' % (name, q // per + 1)); print('%s_%d.png' % (name, q // per + 1), im.size, len(T))
    json.dump(S, open(W + DIR + '/%s.json' % name, 'w', encoding='utf-8'), ensure_ascii=False)
if __name__ == '__main__':
    name, conf = sys.argv[1], float(sys.argv[2]); V = sys.argv[3:]; L = json.load(open(W + DIR + '/list.json', encoding='utf-8')); S = [s for v in V for s in L if s['v'] == v and s['conf'] >= conf and s['agree'] >= .85 and s['near'][0] >= s['near'][1] - 1 and s['near'][1] >= 2]; sheets(name, S)
