# -*- coding: utf-8 -*-
"""numfix_xb.py ROWS.json [go] : like numfix.py for Birck's section (XI.1, pp. 405-506): birck/orig.tex, birck/de.tex, the new English by rows in XB/corrections/final_en.json, and the archive's three texts.
Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, re, json, os, glob
W = os.environ.get('GAUSS_WORK', './'); sys.path.insert(0, W + 'tool'); import numfix as N, coltest as ct, ofix
def main(F, go):
    t0 = N.rd(W + 'final/XI1/' + F[0]['file']); T = {}; E = []; LOG = []; bad = 0
    A = {'archive o': [g.replace('\\', '/') for g in glob.glob(W + 'main/original-language/%s/**/*.tex' % ofix.AR['XI1'], recursive=True) if ofix.used(g)]}; X = [g.replace('\\', '/') for g in glob.glob(W + 'main/translations/volume_XI1/**/*.tex', recursive=True) if ofix.used(g)]
    A['archive d'] = [g for g in X if 'german' in g.lower()]; A['archive e'] = [g for g in X if 'english' in g.lower()]
    J = [('o', [W + 'birck/orig.tex']), ('d', [W + 'birck/de.tex']), ('e', [W + 'birck/en.tex'])] + list(A.items())
    for f in F:
        C = ct.split(t0[f['at']:f['at'] + 9000] + ' ')[0]; ctx = [y for k, (_, x) in enumerate(C) if k != f['cell'] for y in re.findall(r'\d+(?:(?:\\[, ]|[.,]|\{,\})\d+)*', x) if len(N.dig(y)) >= 2]; st = []
        if 'raw' in f: c, n = f['raw']
        else: c = N.core(C[f['cell']][1], f['old']); it = iter(f['new']); n = re.sub(r'\d', lambda m: next(it), c)
        g = [re.escape(x) for x in re.findall(r'\d+', c)]; pat = re.compile(r'(?<!\d)' + r'(?:\\[,;: !]|\s|~|[.,]|\{,\})*'.join(g) + r'(?!\d)')
        for name, files in J:
            best = []
            for p in files:
                t = T.setdefault(p, [N.rd(p)] * 2)[1]
                for m in pat.finditer(t): a, b = N.rowof(t, m.start()); best.append((sum(len(x) for x in ctx if x in t[a:b]), p, m.start(), m[0], a, b))
            best.sort(key=lambda x: -x[0])
            if not best or (len(best) > 1 and best[0][0] == best[1][0]): st.append(name + ': ' + ('no place' if not best else 'not one place %d' % len(best))); bad += 1; continue
            _, p, q, c1, a, b = best[0]
            if c1 == n or re.sub(r'[{}]', '', c1) == re.sub(r'[{}]', '', n): st.append(name + ': already'); continue
            t = T[p][1]
            if name == 'e': E.append([f['leaf'], t[a:b].strip('\n'), (t[a:q] + n + t[q + len(c1):b]).strip('\n'), f.get('why', '')])
            T[p][1] = t[:q] + n + t[q + len(c1):]; st.append(name + ': done')
        LOG.append(('XB', str(f['leaf']), c, n, ' | '.join(st), f.get('why', ''))); print(*LOG[-1][:5], sep='\t')
    print('rows', len(F), 'not placed', bad, 'English rows', len(E))
    if go:
        for p, (a, b) in T.items():
            if a != b and not p.endswith('birck/en.tex'): open(p, 'w', encoding='utf-8', newline='').write(b)
        p = W + 'XB/corrections/final_en.json'; o = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []; json.dump(o + E, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        with open(W + 'numfix_log.tsv', 'a', encoding='utf-8', newline='\n') as h: h.writelines('\t'.join(x) + '\n' for x in LOG)
        print('written', [p[len(W):] for p, (a, b) in T.items() if a != b])
if __name__ == '__main__': sys.stdout.reconfigure(encoding='utf-8'); main(json.load(open(sys.argv[1], encoding='utf-8')), len(sys.argv) > 2)
