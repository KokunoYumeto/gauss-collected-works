# -*- coding: utf-8 -*-
"""ctxfix.py ITEMS.json [go] : a correction by its context, in all texts at once (reading edition: original, German, English; for a new English a row in V/corrections/final_en.json; archive: original, German, English of the current books).
   ITEMS: [{"v": volume, "leaf": leaf, "find": regular expression whose group 1 is the piece to be replaced, "new": the right piece, "why": .., "only": letters of the texts (o d e), if not all, "times": how many places in each text (1)}, ...]. A text where the number of places is another one is reported and left alone. Log: numfix_log.tsv. Claude Opus 5.6 at effort max, 27 December 2026"""
import sys, re, os, json, glob
W = os.environ.get('GAUSS_WORK', './'); sys.path.insert(0, W + 'tool'); import ofix, ocrcmp as o
sys.stdout.reconfigure(encoding='utf-8'); SIX = ('IV', 'X1', 'X2', 'XI1', 'XI2', 'XII'); T = {}; NEWEN = {}; LOG = []; bad = 0
def text(p):
    if p not in T: T[p] = [open(p, encoding='utf-8', newline='').read()] * 2
    return T[p][1]
def files(v):
    s = 'XI1' if v == 'XB' else v; u = [g.replace('\\', '/') for g in glob.glob(W + 'main/original-language/%s/**/*.tex' % ofix.AR[s], recursive=True) if ofix.used(g)]; x = [g.replace('\\', '/') for g in glob.glob(W + 'main/translations/volume_%s/**/*.tex' % s, recursive=True) if ofix.used(g)]
    A = [('archive o', u), ('archive d', [g for g in x if 'german' in g.lower()]), ('archive e', [g for g in x if 'german' not in g.lower() and '/english-2026' not in g])]
    if v == 'XB': return [('o', [W + 'birck/orig.tex']), ('d', [W + 'birck/de.tex']), ('e', [W + 'birck/en.tex'])] + A
    return [('o', glob.glob(W + 'rd/%s/*_original*.tex' % v)), ('d', glob.glob(W + 'rd/%s/*_german*.tex' % v)), ('e', [W + '%s/english/%s_english.tex' % (v, o.N[v])] if v in SIX else glob.glob(W + 'rd/%s/*_english*.tex' % v))] + A
for f in json.load(open(sys.argv[1], encoding='utf-8')):
    st = []; r = re.compile(f['find'], re.S)
    for name, fs in files(f['v']):
        if not fs or name.split()[-1] not in f.get('only', 'ode'): continue
        H = [(p.replace('\\', '/'), m) for p in fs for m in r.finditer(text(p.replace('\\', '/')))]
        if len(H) != f.get('times', 1):
            done = sum(len(re.findall(f.get('done', '(?!)'), text(p.replace('\\', '/')), re.S)) for p in fs); st.append('%s: %s' % (name, 'already' if done else '%d places' % len(H))); bad += not done; continue
        for p, m in reversed(H):
            t = T[p][1]; a, b = m.span(1); n = f['new']
            if name == 'e' and (f['v'] in SIX or f['v'] == 'XB'):
                i = t.rfind('\n', 0, m.start()) + 1; j = t.find('\n', m.end()); j = len(t) if j < 0 else j; NEWEN.setdefault(f['v'], []).append([f['leaf'], t[i:j], t[i:a] + n + t[b:j], f.get('why', '')])
            T[p] = [T[p][0], t[:a] + n + t[b:]]
        st.append(name + ': done')
    LOG.append((f['v'], str(f['leaf']), f['find'], f['new'], ' | '.join(st), f.get('why', ''))); print(*LOG[-1][:5], sep='\t')
print('items', len(LOG), 'texts where the place was not found', bad)
if len(sys.argv) > 2:
    for p, (a, b) in T.items():
        if a != b and '/english/gauss_werke' not in p and not p.endswith('birck/en.tex'): open(p, 'w', encoding='utf-8', newline='').write(b)
    for v, R in NEWEN.items(): p = W + v + '/corrections/final_en.json'; E = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []; json.dump(E + R, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    with open(W + 'numfix_log.tsv', 'a', encoding='utf-8', newline='\n') as h: h.writelines('\t'.join(x) + '\n' for x in LOG)
    print('written', [p[len(W):] for p, (a, b) in T.items() if a != b])
