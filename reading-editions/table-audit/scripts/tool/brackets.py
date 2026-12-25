import os
# -*- coding: utf-8 -*-
"""brackets.py ROWS.txt [go] : certain misprints in tables of the volumes without a list of misprints: German and English (reading edition and archive) get the right figure in brackets, the original stays as printed.
   A line: V | LEAF | number as printed | number with the brackets | why.  The place is found by the other numbers of its row in the original.
   Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, re, glob
W = os.environ.get('GAUSS_WORK', './'); sys.path.insert(0, W + 'tool'); import numfix as N, coltest as ct, ofix, ocrcmp as o
SEP = r'(?:\\[,;: !]|\\mathord|\s|~|[.,{}$&]|\\quad)*'
def pat(s): return re.compile((re.escape(s[0]) + r'[\s${}]*' if s[0] in '+-' else r'(?<![\d.,])') + SEP.join(re.findall(r'\d+', s)) + r'(?!\d)(?![.,]\d)')
def main(F, go):
    T = {}; LOG = []; bad = 0; tx = lambda p: T.setdefault(p, [N.rd(p)] * 2)[1]
    for l in open(W + F, encoding='utf-8'):
        if not l.strip() or l[0] == '#': continue
        v, leaf, a, b, why = [x.strip() for x in l.split('|')]; leaf = int(leaf); O = glob.glob(W + 'rd/%s/*_original*.tex' % v)[0]; t = N.rd(O); P = pat(a); H = [m for m in P.finditer(t) if abs(int(re.sub(r'\D', '', str(ct.leafof(t, m.start())))) - leaf) <= 1]
        near = [m for m in H if '&' in t[slice(*N.rowof(t, m.start()))]]
        if len(near) != 1: print('ORIGINAL not one place', l[:60], len(H), len(near)); bad += 1; continue
        m = near[0]; r = t[slice(*N.rowof(t, m.start()))]; ctx = [y for y in re.findall(r'\d+(?:(?:\\[, ;]|[.,]|\{,\})\d+)*', r.replace(m[0], ' ')) if len(N.dig(y)) >= 2]; keys = [N.dig(y) for y in ctx]
        X = [g.replace('\\', '/') for g in glob.glob(W + 'main/translations/volume_%s/**/*.tex' % v, recursive=True) if ofix.used(g)]
        J = [('d', glob.glob(W + 'rd/%s/*_german*.tex' % v)), ('e', glob.glob(W + 'rd/%s/*_english*.tex' % v)), ('archive d', [g for g in X if 'german' in g.lower()]), ('archive e', [g for g in X if 'english' in g.lower()])]; st = []
        # the new piece: figures of the printed form, those inside the brackets replaced
        def new(c):
            out = ''; i = 0; q = b
            if q[0] == '[' and a[0] in '+-' and not q[1].isdigit(): sgn = '[-]' if a[0] == '+' else '[+]'; k = c.index(a[0]); return c[:k] + sgn + c[k + 1:]
            if '[.]' in q: n1 = len(N.dig(q.split('[.]')[0])); k = [i for i, ch in enumerate(c) if ch.isdigit()][n1]; return c[:k] + '[.]' + c[k:]
            if '[7,]' in q: k = [i for i, ch in enumerate(c) if ch.isdigit()][0]; return c[:k] + '[7,]' + c[k:]
            seq = []; ins = False
            for ch in q:
                if ch == '[': ins = True; seq.append(['', True]); continue
                if ch == ']': ins = False; continue
                if ch.isdigit():
                    if ins: seq[-1][0] += ch
                    else: seq.append([ch, False])
            D = [i for i, ch in enumerate(c) if ch.isdigit()]; pos = 0; last = 0
            for s, br in seq:
                i0, i1 = D[pos], D[pos + len(s) - 1]; out += c[last:i0] + ('[' + s + ']' if br else s); last = i1 + 1; pos += len(s)
                if br and i1 - i0 != len(s) - 1: raise ValueError('figures of a bracket stand apart: ' + c)
            return out + c[last:]
        for name, files in J:
            C = []
            for p in files:
                x = tx(p)
                for mm in P.finditer(x): r2 = x[slice(*N.rowof(x, mm.start()))]; d2 = re.sub(r'[^\d&]', '', r2); C.append((sum(len(k) for k in keys if k in d2), p, mm.start(), mm[0]))
            C.sort(key=lambda z: -z[0])
            if not C or C[0][0] == 0 or (len(C) > 1 and C[0][0] == C[1][0]):
                br = re.compile(SEP.join(re.escape(z) for z in re.findall(r'\d+|\[|\]', b))); st.append(name + (': already' if any(br.search(tx(p)) for p in files) else ': NOT PLACED %d' % len(C))); bad += 'NOT' in st[-1]; continue
            _, p, q, c = C[0]; n = new(c); T[p][1] = T[p][1][:q] + n + T[p][1][q + len(c):]; st.append('%s: %s' % (name, n))
        LOG.append('\t'.join((v, str(leaf), a, b, ' ; '.join(st), why))); print(LOG[-1][:230])
    print('not placed', bad)
    if go:
        for p, (x, y) in T.items():
            if x != y: open(p, 'w', encoding='utf-8', newline='').write(y)
        open(W + 'brackets_log.tsv', 'a', encoding='utf-8', newline='\n').write('\n'.join(LOG) + '\n'); print('written', sum(x != y for x, y in T.values()))
if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); main(sys.argv[1], len(sys.argv) > 2)
