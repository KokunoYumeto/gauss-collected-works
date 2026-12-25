# -*- coding: utf-8 -*-
"""numfix.py ROWS.json [go] : puts a figure right in a table, in all texts at once: reading edition (original, German, English; for a new English a row in V/corrections/final_en.json) and archive (original, German, English of the current books).
   ROWS: [{"v": volume, "file": file of the original, "at": position of the row there, "cell": number of the cell, "old": figures of the cell as they stand, "new": the right figures (as many as before) or "raw": [old piece, new piece], "why": ..}, ...] (rows of digits_cells.py / digits_list.py).
   In every text the number is looked for together with the other numbers of its row; a place that is not found once is reported and left alone. Log: numfix_log.tsv.
Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, re, os, json, glob
W = os.environ.get('GAUSS_WORK', './'); sys.path.insert(0, W + 'tool'); import coltest as ct, ofix, ocrcmp as o
sys.stdout.reconfigure(encoding='utf-8'); SIX = ('IV', 'X1', 'X2', 'XI1', 'XI2', 'XII'); END = re.compile(r'\\\\|\\tabularnewline|\\hline|\\endhead|\\endfirsthead|\\begin\{(?:longtable|tabular|array)|\\end\{(?:longtable|tabular|array)')
rd = lambda p: open(p, encoding='utf-8', newline='').read(); dig = lambda s: re.sub(r'\D', '', s)
def core(raw, want):
    "the piece from the first to the last figure of the cell"
    for m in re.finditer(r'\d', raw):
        s = m.start(); i = s; k = 0
        while i < len(raw) and k < len(want):
            if raw[i].isdigit():
                if raw[i] != want[k]: break
                k += 1
            i += 1
        if k == len(want) and (i == len(raw) or not raw[i].isdigit()) and (s == 0 or not raw[s - 1].isdigit()): return raw[s:i]
def rowof(t, i):
    a = 0
    for m in END.finditer(t, max(0, i - 3000), i): a = m.end()
    m = END.search(t, i); return a or max(0, i - 3000), m.start() if m else min(len(t), i + 1500)
def place(t, c, ctx):
    P = [m.start() for m in re.finditer(r'(?<!\d)(?<!\d[.,])' + re.escape(c) + r'(?!\d)(?![.,]\d)', t)]
    if not P: return None, 'number not there'
    S = []
    for p in P: a, b = rowof(t, p); r = t[a:b]; S.append((sum(len(x) for x in ctx if x in r), p))
    S.sort(reverse=True)
    if ctx and S[0][0] == 0 and len(P) > 1: return None, 'row not found (%d places)' % len(P)
    if len(S) > 1 and S[0][0] == S[1][0]: return None, 'not one place (%d)' % len(S)
    return S[0][1], 'done'
def main(F, go):
    T, NEWEN, LOG = {}, {}, []; bad = 0
    def text(p):
        if p not in T: T[p] = [rd(p)] * 2
        return T[p][1]
    AF = {}
    for f in F:
        v = f['v']; sv = 'XI1' if v == 'XB' else v; base = W + ('final/' if v in SIX else 'rd/') + v + '/'; t0 = rd(base + f['file']); C = ct.split(t0[f['at']:f['at'] + 9000] + ' ')[0]; raw = C[f['cell']][1]
        if 'raw' in f: c, n = f['raw']
        else:
            c = core(raw, f['old']); assert c, (v, f['at'], raw, f['old']); assert len(f['new']) == len(f['old']), f; it = iter(f['new']); n = re.sub(r'\d', lambda m: next(it), c)
        ctx = []
        for k, (_, x) in enumerate(C):
            if k == f['cell']: continue
            for y in re.findall(r'\d+(?:(?:\\[, ]|[.,]|\{,\})\d+)*', x):
                if len(dig(y)) >= 2: ctx.append(y)
        if v not in AF: u = [g.replace('\\', '/') for g in glob.glob(W + 'main/original-language/%s/**/*.tex' % ofix.AR[v], recursive=True) if ofix.used(g)]; x = [g.replace('\\', '/') for g in glob.glob(W + 'main/translations/volume_%s/**/*.tex' % sv, recursive=True) if ofix.used(g)]; AF[v] = {'archive o': u, 'archive d': [g for g in x if '/german' in g], 'archive e': [g for g in x if '/german' not in g and '/english-2026' not in g]}
        J = [('o', [p for p in glob.glob(W + 'rd/%s/*_original*.tex' % v)]), ('d', glob.glob(W + 'rd/%s/*_german*.tex' % v)), ('e', [W + '%s/english/%s_english.tex' % (v, o.N[v])] if v in SIX else glob.glob(W + 'rd/%s/*_english*.tex' % v))] + list(AF[v].items()); st = []
        for name, files in J:
            if not files: continue
            hit = []; why = ''
            for p in files:
                p = p.replace('\\', '/'); q, s = place(text(p), c, ctx)
                if q is not None: hit.append((p, q))
                elif s != 'number not there': why = s
            if len(hit) > 1:                                           # several files: the one whose row has more of the other numbers
                h = []
                for p, q in hit: a, b = rowof(T[p][1], q); h.append((sum(len(x) for x in ctx if x in T[p][1][a:b]), p, q))
                h.sort(reverse=True); hit = [h[0][1:]] if h[0][0] > h[1][0] else []; why = 'several files'
            if not hit:
                new_there = any(place(text(p.replace('\\', '/')), n, ctx)[0] is not None for p in files); st.append(name + ': ' + ('already' if new_there else why or 'number not there')); bad += not new_there; continue
            p, q = hit[0]; t = T[p][1]
            if name == 'e' and v in SIX:
                a, b = rowof(t, q); piece = t[a:b]; NEWEN.setdefault(v, []).append([f['leaf'], piece.strip('\n'), (piece[:q - a] + n + piece[q - a + len(c):]).strip('\n'), f.get('why', 'figure compared with the scan')])
            T[p][1] = t[:q] + n + t[q + len(c):]; st.append(name + ': done')
        LOG.append((v, str(f['leaf']), c, n, ' | '.join(st), f.get('why', ''))); print(*LOG[-1][:5], sep='\t')
    print('rows', len(F), 'places not found', bad)
    if go:
        for p, (a, b) in T.items():
            if a != b and '/english/gauss_werke' not in p: open(p, 'w', encoding='utf-8', newline='').write(b)
        for v, R in NEWEN.items(): p = W + v + '/corrections/final_en.json'; E = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []; json.dump(E + R, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        with open(W + 'numfix_log.tsv', 'a', encoding='utf-8', newline='\n') as h: h.writelines('\t'.join(x) + '\n' for x in LOG)
        print('written', sum(a != b for a, b in T.values()), 'texts')
if __name__ == '__main__': main(json.load(open(sys.argv[1], encoding='utf-8')), len(sys.argv) > 2)
