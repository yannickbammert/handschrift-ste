"""Shape check for generated digits: nearest-reference chamfer distance in the same hand."""
import numpy as np


def cloud(strokes, step=0.06):
    pts = []
    for s in strokes:
        s = np.asarray(s, float)
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(s, axis=0).T))] if len(s) > 1 else np.zeros(1)
        t = np.arange(0, d[-1] + 1e-9, step) if d[-1] > 0 else np.zeros(1)
        pts.append(np.c_[np.interp(t, d, s[:, 0]), np.interp(t, d, s[:, 1])])
    p = np.vstack(pts)
    lo, hi = p.min(0), p.max(0)
    h = max(hi[1] - lo[1], 1e-6)
    return (p - (lo + hi) / 2) / h


def chamfer(a, b):
    d = np.sqrt(((a[:, None, :] - b[None, :, :]) ** 2).sum(-1))
    return 0.5 * (d.min(1).mean() + d.min(0).mean())


class DigitChecker:
    def __init__(self, refs, five_bar=0.66, five_flag=False):
        self.refs = {d: [cloud(s) for s in v] for d, v in refs.items()}
        self.five_bar = five_bar          # min. relative width of the top flag of a 5 (None = no check; per hand)
        self.five_flag = five_flag        # hands that draw the flag of a 5 as a separate stroke: require it

    def scores(self, strokes):
        c = cloud(strokes)
        return {d: min(chamfer(c, r) for r in v) for d, v in self.refs.items()}

    CONFUSABLE = {('5', '3'): 1.6, ('3', '5'): 1.4, ('1', '7'): 1.4, ('7', '1'): 1.4, ('8', '3'): 1.4,
                  ('8', '6'): 1.3, ('9', '4'): 1.3, ('4', '9'): 1.3, ('0', '6'): 1.3}

    def check(self, strokes, target, thr=0.085, margin=1.2):
        sc = self.scores(strokes)
        best = min(sc, key=sc.get)
        ok = best == target and sc[target] < thr
        if target == '5' and self.five_bar:    # a 5 needs a real flag on top, not a hook (else it reads as 3)
            p = cloud(strokes)
            band = p[p[:, 1] < p[:, 1].min() + 0.18]
            if np.ptp(band[:, 0]) / max(np.ptp(p[:, 0]), 1e-6) < self.five_bar:
                ok = False
        if target == '5' and self.five_flag:   # separate short stroke in the top 30 % (else it reads as 3)
            allp = np.vstack([np.asarray(s_, float) for s_ in strokes])
            y0, hh, ww = allp[:, 1].min(), max(np.ptp(allp[:, 1]), 1e-6), max(np.ptp(allp[:, 0]), 1e-6)
            if not any((np.asarray(s_)[:, 1].max() - y0) / hh <= 0.3 and np.ptp(np.asarray(s_)[:, 0]) / ww >= 0.35
                       for s_ in strokes if len(s_) >= 3):
                ok = False
        for d, v in sc.items():
            if d != target and v <= self.CONFUSABLE.get((target, d), margin) * sc[target]:
                ok = False
        return ok, best, sc[target]
