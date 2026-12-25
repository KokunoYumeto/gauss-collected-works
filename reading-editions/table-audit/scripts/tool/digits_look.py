# -*- coding: utf-8 -*-
"""digits_look.py V NAME [state,state] [LEAF-LEAF] [conf] : picture sheets of whole cells from DIR/cells_V.json that are not "same" -> DIR/look_NAME_n.png, places in DIR/look_NAME.json. Above each picture: number, leaf, our cell, and what the network reads.
Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, os, json, re, numpy as np, cv2, fitz
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFont
W = os.environ.get('GAUSS_WORK', './'); DIR = os.environ.get('DIG', 'digits2'); sys.path.insert(0, W + 'tool'); import scanpage as sp, digits_img as IMG
if os.environ.get('II63'): sp.P['II'] = sp.P['II63']
Z = 400 / 72; CW, CH, COL, ROW, WX = (375, 72, 5, 25, 340) if os.environ.get('SMALL') is None else (187, 72, 10, 25, 165)
def pic(a):
    v, n, ang, boxes = a; p = fitz.open(sp.P[v])[n - 1]; k = p.get_pixmap(matrix=fitz.Matrix(IMG.zoom(v, n), IMG.zoom(v, n)), colorspace=fitz.csGRAY); g = np.frombuffer(k.samples, np.uint8).reshape(k.height, k.width); H, WW = g.shape; g = cv2.warpAffine(g, cv2.getRotationMatrix2D((WW / 2, H / 2), ang, 1), (WW, H), flags=cv2.INTER_AREA, borderValue=255); out = []
    for x0, y0, x1, y1 in boxes:
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2; a0, b0 = cx - WX // 2, cy - 25; c = np.full((50, WX), 255, np.uint8); X0, Y0, X1, Y1 = max(0, a0), max(0, b0), min(WW, a0 + WX), min(H, b0 + 50)
        if X1 > X0 and Y1 > Y0: c[Y0 - b0:Y1 - b0, X0 - a0:X1 - a0] = g[Y0:Y1, X0:X1]
        out.append(cv2.resize(c, (CW - 8, 54), interpolation=cv2.INTER_AREA))
    return out
def reads(c):
    if 'read' in c: return c['read']
    s = ''; k = 0
    for ch in c['text']:
        if ch.isdigit():
            f = c['f'][k]; k += 1; s += '_' if f is None else str(f[1])
        else: s += ch
    return s
def sheets(name, S, v):
    ang = {int(n): float(a) for n, a in np.load(W + DIR + '/%s_glyphs.npz' % v)['angle']}; A = {}
    for i, s in enumerate(S): A.setdefault(s['leaf'], []).append(i)
    C = [None] * len(S)
    with ProcessPoolExecutor(10) as ex:
        for I, o in zip(A.values(), ex.map(pic, [(v, n, ang[n], [S[i]['show'] for i in I]) for n, I in A.items()], chunksize=2)):
            for i, c in zip(I, o): C[i] = c
    F = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 14); per = COL * ROW
    for q in range(0, len(S), per):
        T = S[q:q + per]; im = Image.new('L', (COL * CW, ((len(T) + COL - 1) // COL) * CH), 255); g = ImageDraw.Draw(im)
        for j, s in enumerate(T):
            x, y = (j % COL) * CW, (j // COL) * CH; im.paste(Image.fromarray(C[q + j]), (x, y + 16)); g.text((x + 2, y), '%d) %d  %s' % (q + j + 1, s['leaf'], s['text'][-(26 if CW > 300 else 9):]) + ('   ~ ' + reads(s)[-18:]), font=F, fill=0)
        im.save(W + DIR + '/look_%s_%d.png' % (name, q // per + 1))
    print(name, len(S), 'cells', (len(S) + per - 1) // per, 'sheets'); json.dump(S, open(W + DIR + '/look_%s.json' % name, 'w', encoding='utf-8'), ensure_ascii=False)
DEG = re.compile(r'\\circ')
def geo(v, name, small, skip=()):
    S = []
    for c in json.load(open(W + DIR + '/geo_%s.json' % v, encoding='utf-8')):
        if c['state'] in ('same', 'words', 'noplace') or c['state'] == 'more' and c['old'] == 'same' or not c.get('box'): continue
        d = re.sub(r'\D', '', c['text']); r = c.get('read', '')
        if DEG.search(c['text']) and re.sub(r'^\*?\[\d+pt\]', '', c['text']) and r in (re.sub(r'\D', '', re.sub(r'^\*?\[\d+pt\]\s*', '', c['text'])), re.sub(r'\D', '', re.sub(r'^\*?\[\d+pt\]\s*', '', c['text'])) + '0'): continue
        if (v, c['leaf'], c['text']) in skip: continue
        if (len(d) <= 4) != small or c['box'][2] - c['box'][0] > (150 if small else 420) and c['state'] != 'none': continue
        c['show'] = c['box']; S.append(c)
    sheets(name, S, v)
if __name__ == '__main__' and sys.argv[1] == 'geo': geo(sys.argv[2], sys.argv[3], os.environ.get('SMALL') is not None); sys.exit()
if __name__ == '__main__':
    v, name = sys.argv[1:3]; st = sys.argv[3].split(',') if len(sys.argv) > 3 else ['other', 'part']; lo, hi = (int(x) for x in sys.argv[4].split('-')) if len(sys.argv) > 4 else (0, 9999); conf = float(sys.argv[5]) if len(sys.argv) > 5 else 0
    S = []
    for c in json.load(open(W + DIR + '/cells_%s.json' % v, encoding='utf-8')):
        if c['state'] not in st or not lo <= c['leaf'] <= hi or not c['box'] or c['agree'] < .7: continue
        if c['state'] == 'other' and max((x[3] for x in c['f'] if x and x[0] != x[1] and x[2] < .3), default=0) < conf: continue
        if not re.search(r'\d', c['text']) or c['box'][2] - c['box'][0] > 420: continue
        c['show'] = c['box']; S.append(c)
    sheets(name, S, v)
