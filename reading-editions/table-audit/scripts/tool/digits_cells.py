# -*- coding: utf-8 -*-
"""digits_cells.py V [LEAF-LEAF] : the state of every cell with figures of the tables of V, after digits_list.py: same (all figures seen and the same), other (the scan shows another figure), part (not all figures were found), none (the row was not found). Writes DIR/cells_V.json; with 'sheets' as last word the picture sheets of the cells that are not "same": DIR/cells_V_n.png.
Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, os, re, json, collections, numpy as np
W = os.environ.get('GAUSS_WORK', './'); DIR = os.environ.get('DIG', 'digits'); sys.path.insert(0, W + 'tool'); import digits_fit as D
def cells(v, lo=0, hi=9999):
    z = np.load(W + DIR + '/logp.npz'); VS = [str(x) for x in z['vols']]; o = int(z['off'][VS.index(v)]); LP = z['lp']; G, R = D.load(v); M = json.load(open(W + DIR + '/match.json')); box = G['box']; out = []
    own = {}                                                                                            # a glyph for one row only
    for i, r in enumerate(R):
        m = M.get('%s|%d' % (v, i))
        if m:
            for g, p in m[3]:
                s = m[2] / len(r['digits'])
                if g not in own or s > own[g][0]: own[g] = (s, i)
    for i, r in enumerate(R):
        if not lo <= r['leaf'] <= hi: continue
        m = M.get('%s|%d' % (v, i)); at = {p: g for g, p in m[3] if own[g][1] == i} if m else {}; n = 0
        for k, c in enumerate(r['cells']):
            I = [p for p, w in enumerate(r['own']) if w == k]
            if not I: continue
            f = []
            for p in I:
                if p not in at: f.append(None); continue
                q = LP[o + at[p]][:10]; q = np.exp(q - q.max()); q /= q.sum(); d = int(r['digits'][p]); f.append((d, int(q.argmax()), float(q[d]), float(q.max())))
            bad = [x for x in f if x and x[1] != x[0] and x[2] < .3]; st = 'other' if bad else 'none' if all(x is None for x in f) else 'part' if None in f else 'same'; b = [box[at[p]] for p in I if p in at]; pre = [box[at[p]] for p in range(I[0]) if p in at]; post = [box[at[p]] for p in range(I[-1] + 1, len(r['digits'])) if p in at]
            out.append({'v': v, 'row': i, 'cell': k, 'leaf': m[0] if m else r['leaf'], 'text': c, 'state': st, 'f': f, 'box': [int(min(x[0] for x in b)), int(min(x[1] for x in b)), int(max(x[0] + x[2] for x in b)), int(max(x[1] + x[3] for x in b))] if b else None, 'pre': [int(x) for x in pre[-1]] if pre else None, 'post': [int(x) for x in post[0]] if post else None, 'at': r['at'], 'file': r['file'], 'agree': None})
    ag = collections.defaultdict(list)
    for c in out: ag[c['row']] += [x[0] == x[1] for x in c['f'] if x]
    for c in out: a = ag[c['row']]; c['agree'] = round(sum(a) / len(a), 3) if a else 0
    return out
if __name__ == '__main__':
    v = sys.argv[1]; lo, hi = (int(x) for x in sys.argv[2].split('-')) if len(sys.argv) > 2 and '-' in sys.argv[2] else (0, 9999); C = cells(v, lo, hi); json.dump(C, open(W + DIR + '/cells_%s.json' % v, 'w', encoding='utf-8'), ensure_ascii=False); print(v, 'cells', len(C), collections.Counter(c['state'] for c in C)); L = collections.defaultdict(collections.Counter)
    for c in C: L[c['leaf']][c['state']] += 1
    print('  not same, by leaf:', ' '.join('%d:%d/%d/%d' % (n, x['other'], x['part'], x['none']) for n, x in sorted(L.items()) if x['other'] + x['part'] + x['none']))
