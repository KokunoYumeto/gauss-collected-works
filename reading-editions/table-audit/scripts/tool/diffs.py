import os
# -*- coding: utf-8 -*-
"""diffs.py V ... : tables in which one column is the difference (or the sum) of two others; shows the rows where it fails. Degrees written 45^0 27' or 45^\\circ 27' are read too.
   Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, re, json, collections, itertools, statistics as st
sys.stdout.reconfigure(encoding='utf-8'); W = os.environ.get('GAUSS_WORK', './'); sys.path.insert(0, W + 'tool'); import sums as U
def num(c):
    if re.search(r'\^\{?(?:0|\\circ|o)\}?', c):
        s = re.sub(r'\\[()]|\$|\\mathord|[{}]', '', c).strip(); g = -1 if re.match(r'-', s) else 1; s = re.sub(r'\^(?:0|\\circ|o)', '^', s); m = re.fullmatch(r"[+-]?\s*(\d+)\^\s*(?:(\d+)(?:[.,](\d+))?\s*(?:'|\^\\prime)?)?(?:\s*(\d+)(?:[.,](\d+))?\s*(?:''|\^\\prime\\prime)?)?", s)
        if not m: return None
        if m[4]: d = len(m[5] or ''); return g * (int(m[1]) * 3600 + int(m[2]) * 60 + float(m[4] + '.' + (m[5] or '0'))), d, True, g
        d = len(m[3] or ''); return g * (int(m[1]) * 60 + float((m[2] or '0') + '.' + (m[3] or '0'))), d, True, g
    try: return U.num(c)
    except Exception: return None
def main(v):
    R = json.load(open(W + 'digits2/%s_rows.json' % v, encoding='utf-8')); T = collections.defaultdict(list); best = {}
    for i, r in enumerate(R): T[(r['file'], r['table'], len(r['cells']))].append((i, r))
    for key, L in T.items():
        nc = key[2]
        if len(L) < 6 or nc < 3 or nc > 24: continue
        X = [[num(c) for c in r['cells']] for _, r in L]; good = [k for k in range(nc) if sum(x[k] is not None for x in X) >= 6]
        dec = {k: collections.Counter(x[k][1] for x in X if x[k]).most_common(1)[0][0] for k in good}; med = {k: st.median(abs(x[k][0]) for x in X if x[k]) for k in good}; sp = {k: len({x[k][0] for x in X if x[k]}) for k in good}
        for a, b in itertools.permutations(good, 2):
            for c in good:
                if c in (a, b) or min(sp[a], sp[b], sp[c]) < 5: continue
                u = 10. ** -min(dec[a], dec[b], dec[c])
                if med[c] < 4 * u or med[a] < 4 * u or med[b] < 4 * u: continue
                for sg, nm in ((-1, 'c%d-c%d=c%d'), (1, 'c%d+c%d=c%d')):
                    if sg == 1 and a > b: continue
                    ok = 0; F = []
                    for j, x in enumerate(X):
                        if not (x[a] and x[b] and x[c]): continue
                        e = x[a][0] + sg * x[b][0] - x[c][0]
                        if abs(e) <= 1.3 * u: ok += 1
                        else: F.append((j, e))
                    if ok >= 6 and ok >= .7 * (ok + len(F)) and F:
                        for j, e in F:
                            k = (L[j][0], tuple(sorted((a, b, c))))
                            if k not in best or best[k][0] < ok: best[k] = (ok, (v, L[j][1]['leaf'], L[j][0], nm % (a, b, c), round(e, 5), ok, len(F), ' & '.join(L[j][1]['cells'][q][:30] for q in (a, b, c)) + '   || ' + ' & '.join(L[j][1]['cells'][:3])[:60]))
    return [x[1] for x in sorted(best.values(), key=lambda x: x[1][2])]
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(9) as ex:
        for v, o in zip(sys.argv[1:], ex.map(main, sys.argv[1:])):
            print('==', v, len(o))
            for x in o: print(' ', x[1], 'row', x[2], x[3], '| off', x[4], '| holds in', x[5], 'fails in', x[6], '|', x[7])
