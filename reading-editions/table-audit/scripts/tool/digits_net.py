# -*- coding: utf-8 -*-
"""digits_net.py train : trains three networks on the matched figures (digits/own.npz; labels that the first networks contradict strongly are left out), each without a third of the pages -> digits/net_0.pt to net_2.pt.
digits_net.py use DIR : judges the glyphs in DIR with the network that has not seen their page -> DIR/logp.npz; wide glyphs that two or three figures touching each other explain better are replaced by their parts.
Claude Opus 5.6 at effort max, 24 December 2026"""
import sys, os, time, numpy as np, torch, torch.nn as nn, torch.nn.functional as F
W = os.environ.get('GAUSS_WORK', './'); NET = os.environ.get('NET', 'digits/net'); dev = 'cuda'; T0 = time.time(); VS = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X1', 'X2', 'XI1', 'XI2', 'XII']
class Net(nn.Module):
    def __init__(s):
        super().__init__(); s.c = nn.Sequential(nn.Conv2d(1, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.Conv2d(32, 32, 3, padding=1), nn.BatchNorm2d(32), nn.ReLU(), nn.MaxPool2d(2), nn.Conv2d(32, 64, 3, padding=1), nn.BatchNorm2d(64), nn.ReLU(), nn.Conv2d(64, 64, 3, padding=1), nn.BatchNorm2d(64), nn.ReLU(), nn.MaxPool2d(2), nn.Conv2d(64, 96, 3, padding=1), nn.BatchNorm2d(96), nn.ReLU(), nn.MaxPool2d(2)); s.f = nn.Sequential(nn.Linear(96 * 25 + 2, 160), nn.ReLU(), nn.Dropout(.25), nn.Linear(160, 11))
    def forward(s, x, f): return s.f(torch.cat([s.c(x).flatten(1), f], 1))
def feats(box): return torch.from_numpy(np.stack([box[:, 3] / 64, box[:, 2] / 64], 1).astype(np.float32)).to(dev)
def prob(m, im, ft, ix):
    out = torch.empty((len(ix), 11), device=dev); ix = torch.as_tensor(ix, device=dev)
    with torch.no_grad(), torch.autocast('cuda'):
        for k in range(0, len(ix), 16384): j = ix[k:k + 16384]; out[k:k + 16384] = F.log_softmax(m(im[j].float().div_(255)[:, None], ft[j]).float(), 1)
    return out.cpu().numpy()
def train():
    D = W + os.environ.get('DIG', 'digits') + '/'; z = np.load(D + 'logp.npz'); LP = z['lp']; off = z['off']; o = np.load(D + 'own.npz'); Z = [np.load(D + '%s_glyphs.npz' % v) for v in VS]; im = torch.from_numpy(np.concatenate([q['im'] for q in Z])).to(dev); ft = feats(np.concatenate([q['box'] for q in Z])); page = np.concatenate([q['page'] for q in Z]); vol = np.concatenate([np.full(len(q['page']), i) for i, q in enumerate(Z)]); fold = (page * 7 + vol) % 3
    g = off[o['vol']] + o['g']; d = o['d']; q = LP[g][:, :10]; q = q - np.logaddexp.reduce(q, 1)[:, None]; bx = np.concatenate([q2['box'] for q2 in Z]); wv = np.array([np.median(bx[off[k] + o['g'][o['vol'] == k], 2]) if (o['vol'] == k).any() else 18. for k in range(len(VS))]); ok = (np.exp(q[np.arange(len(d)), d]) > .1) & (bx[g, 2] <= 1.55 * wv[o['vol']]); g, d = g[ok], d[ok]; used = np.zeros(len(LP), bool); used[off[o['vol']] + o['g']] = True; x = np.flatnonzero((LP[:, 10] > -.1) & ~used); x = np.random.default_rng(3).choice(x, min(len(x), len(g) // 2), replace=False); IX = np.concatenate([g, x]); Y = np.concatenate([d, np.full(len(x), 10)]); print(len(g), 'figures', len(x), 'other glyphs', (~ok).sum(), 'labels left out', flush=True)
    for f in ([int(x) for x in sys.argv[2:]] or range(3)):
        torch.manual_seed(f); tr = fold[IX] != f; ix = torch.as_tensor(IX[tr], device=dev); y = torch.as_tensor(Y[tr], device=dev); m = Net().to(dev); N = len(ix); B = 2048; ep = 6; opt = torch.optim.AdamW(m.parameters(), 1e-3, weight_decay=.02); sch = torch.optim.lr_scheduler.OneCycleLR(opt, 5e-3, total_steps=(N // B) * ep + 1); sc = torch.amp.GradScaler('cuda')
        for e in range(ep):
            q = torch.randperm(N, device=dev)
            for k in range(0, N - B + 1, B):
                j = ix[q[k:k + B]]; a = im[j].float().div_(255)[:, None]; sx, sy = np.random.randint(-2, 3, 2); a = torch.roll(a, (int(sx), int(sy)), (2, 3))
                with torch.autocast('cuda'): l = F.cross_entropy(m(a, ft[j]).float(), y[q[k:k + B]], label_smoothing=.02)
                opt.zero_grad(set_to_none=True); sc.scale(l).backward(); sc.step(opt); sc.update(); sch.step()
        m.eval(); torch.save(m.state_dict(), W + NET + '_%d.pt' % f); te = np.flatnonzero(~tr); p = prob(m, im, ft, IX[te]); print('%4ds' % (time.time() - T0), 'fold', f, 'right on pages not seen', round(float((p.argmax(1) == Y[te]).mean()), 5), flush=True)
def use(DIR):
    D = W + DIR + '/'; M = []
    for f in range(3): m = Net().to(dev); m.load_state_dict(torch.load(W + NET + '_%d.pt' % f, weights_only=True)); M.append(m.eval())
    L, O, n, vs = [], [], 0, [v for v in VS if os.path.exists(D + v + '_raw.npz')]
    for v in vs:
        z = np.load(D + v + '_raw.npz'); im = torch.from_numpy(z['im']).to(dev); ft = feats(z['box']); fo = (z['page'] * 7 + VS.index(v)) % 3; p = np.empty((len(fo), 11), np.float32)
        for f in range(3): ix = np.flatnonzero(fo == f); p[ix] = prob(M[f], im, ft, ix) if len(ix) else 0
        par, cut = z['parent'], z['cut']; keep = par < 0; sp = {}
        for i in np.flatnonzero(par >= 0): sp.setdefault((int(par[i]), int(cut[i])), []).append(i)
        bx = z['box']; sg = (par < 0) & (p[:, :10].max(1) > -.1) & (bx[:, 3] >= 14) & (bx[:, 3] <= 50); pg = z['page']; wm = {n0: float(np.percentile(bx[sg & (pg == n0), 2], 45)) if (sg & (pg == n0)).sum() > 40 else 18. for n0 in np.unique(pg)}          # the width of one figure on this page
        best = {}
        for (a, c), I in sp.items():
            wide = bx[a, 2] > 1.6 * wm[pg[a]]; s = min(float(p[i][:10].max()) for i in I) if not wide else float(np.mean([p[i][:10].max() for i in I])) - .35 * abs(bx[a, 2] / wm[pg[a]] - c); whole = float(p[a].max()) if p[a].argmax() < 10 else float(p[a][:10].max())
            if (s > -.7 or wide and s > -2.2) and (a not in best or s > best[a][0]): best[a] = (s, I)
        r = 0
        for a, (s, I) in best.items():
            if p[a][:10].max() > -.15 and bx[a, 2] <= 1.6 * wm[pg[a]]: continue                    # one figure after all
            keep[a] = False; keep[I] = True; r += 1
        k = np.flatnonzero(keep); np.savez(D + v + '_glyphs.npz', im=z['im'][k], box=z['box'][k], line=np.zeros(len(k), np.int32), dy=np.zeros(len(k), np.float32), page=z['page'][k], angle=z['angle']); L.append(p[k]); O.append(n); n += len(k); print(v, len(k), 'glyphs,', r, 'taken apart', flush=True)
    np.savez(D + 'logp.npz', lp=np.concatenate(L), vols=np.array(vs), off=np.array(O))
if __name__ == '__main__': train() if sys.argv[1] == 'train' else use(sys.argv[2])
