# -*- coding: utf-8 -*-
"""georow.py V OUT.png ITEM ... : bands of the scan for rows of our tables, at the place digits_geo.py found or expects. ITEM: LEAF:TEXT (a piece of a cell) or @FILE.json (list of [leaf, text]). H, W, COLS, SC by environment (half height, width, columns, scale).
Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, os, json, numpy as np, cv2, fitz, collections
from PIL import Image, ImageDraw, ImageFont
W = os.environ.get('GAUSS_WORK', './'); DIR = os.environ.get('DIG', 'digits2'); sys.path.insert(0, W + 'tool'); import scanpage as sp, digits_img as IMG
if os.environ.get('II63'): sp.P['II'] = sp.P['II63']
v, out = sys.argv[1:3]; C = json.load(open(W + DIR + '/geo_%s.json' % v, encoding='utf-8')); rows = collections.defaultdict(list)
for c in C: rows[c['row']].append(c)
ang = {int(n): float(a) for n, a in np.load(W + DIR + '/%s_glyphs.npz' % v)['angle']}; Z = 400 / 72; HH = int(os.environ.get('H', 50)); WD = int(os.environ.get('W', 1000)); COLS = int(os.environ.get('COLS', 2)); SC = float(os.environ.get('SC', .8)); I = []; F = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 14); page = {}
IT = []
for a in sys.argv[3:]: IT += [tuple(x) for x in json.load(open(a[1:], encoding='utf-8'))] if a[0] == '@' else [a.split(':', 1)]
for n, s in IT:
    n = int(n); hits = [i for i, r in rows.items() if abs(r[0]['leaf'] - n) <= 1 and any(s in c['text'] for c in r)]
    if not hits: print('no row', n, s); continue
    for i in hits[:2]:
        r = rows[i]; b = [c for c in r if c.get('box') and c['state'] in ('same', 'more')] or [c for c in r if c.get('box')]
        if not b: print('no place', n, s, [c['text'] for c in r][:6]); continue
        q = b[0]['leaf']
        if q not in page:
            p = fitz.open(sp.P[v])[q - 1]; k = p.get_pixmap(matrix=fitz.Matrix(IMG.zoom(v, q), IMG.zoom(v, q)), colorspace=fitz.csGRAY); im = np.frombuffer(k.samples, np.uint8).reshape(k.height, k.width); h, w = im.shape; page[q] = cv2.warpAffine(im, cv2.getRotationMatrix2D((w / 2, h / 2), ang.get(q, 0), 1), (w, h), flags=cv2.INTER_AREA, borderValue=255)
        im = page[q]; y = int(np.median([(c['box'][1] + c['box'][3]) / 2 for c in b])); x0 = max(0, min(c['box'][0] for c in b) - int(os.environ.get('LEFT', 70))); c = im[max(0, y - HH):y + HH, x0:x0 + WD]; c = cv2.resize(c, None, fx=SC, fy=SC, interpolation=cv2.INTER_AREA); I.append((('%d ' % q + ' & '.join(c2['text'] for c2 in r))[:int(WD * SC / 7.2)], c))
cw = int(WD * SC) + 6; L = [(len(I) + COLS - 1) // COLS]; hh = int(2 * HH * SC) + 20; o = Image.new('L', (cw * COLS, hh * ((len(I) + COLS - 1) // COLS)), 255); d = ImageDraw.Draw(o)
for j, (t, c) in enumerate(I): x, y = (j % COLS) * cw, (j // COLS) * hh; d.text((x + 3, y), t, font=F, fill=0); o.paste(Image.fromarray(c), (x, y + 17))
o.save(out); print(len(I), 'rows', o.size)
