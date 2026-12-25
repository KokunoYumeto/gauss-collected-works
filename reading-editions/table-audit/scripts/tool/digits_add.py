# -*- coding: utf-8 -*-
"""digits_add.py : adds the pages of DIR/more_pages.json (volume -> leaves) to DIR/V_raw.npz; after it digits_net.py use DIR, digits_relines.py, the rows, digits_leaf.py and the comparison. Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, os, json, numpy as np
W = os.environ.get('GAUSS_WORK', './'); DIR = os.environ.get('DIG', 'digits2'); sys.path.insert(0, W + 'tool'); import digits_img2 as B
from concurrent.futures import ProcessPoolExecutor
if __name__ == '__main__':
    T = json.load(open(W + DIR + '/more_pages.json'))
    with ProcessPoolExecutor(int(os.environ.get('NP', '14'))) as ex:
        F = {v: [ex.submit(B.page, (v, n)) for n in L] for v, L in T.items()}
        for v, L in F.items():
            Q = [q for q in (f.result() for f in L) if q and len(q[1])]; p = W + DIR + '/%s_raw.npz' % v; z = np.load(p); o = len(z['page']) + np.cumsum([0] + [len(q[1]) for q in Q])[:-1]
            if not Q: continue
            N = dict(im=np.concatenate([z['im']] + [q[1] for q in Q]), box=np.concatenate([z['box']] + [q[2] for q in Q]), parent=np.concatenate([z['parent']] + [np.where(q[3] < 0, -1, q[3] + a) for q, a in zip(Q, o)]), cut=np.concatenate([z['cut']] + [q[4] for q in Q]), page=np.concatenate([z['page']] + [np.full(len(q[1]), q[0], np.int32) for q in Q]), angle=np.concatenate([z['angle'], np.array([(q[0], q[5]) for q in Q])]))
            z.close(); np.savez(p + '.new.npz', **N); os.replace(p + '.new.npz', p); print(v, len(Q), 'pages added,', len(N['page']), 'glyphs and parts', flush=True)
