"""Numpy re-implementation of Graves-style handwriting synthesis inference
(weights from sjvasquez/handwriting-synthesis). Produces pen strokes, not font glyphs."""
import os
import numpy as np
try:
    from scipy.signal import savgol_filter
except ImportError:                     # numpy fallback (window 7, order 3, mode 'nearest')
    def savgol_filter(x, window, order, mode='nearest'):
        h = window // 2
        A = np.vander(np.arange(-h, h + 1), order + 1, increasing=True)
        coef = np.linalg.pinv(A)[0]
        xp = np.concatenate([np.full(h, x[0]), x, np.full(h, x[-1])])
        return np.convolve(xp, coef[::-1], mode='valid')

ALPHABET = [
    '\x00', ' ', '!', '"', '#', "'", '(', ')', ',', '-', '.',
    '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', ':', ';',
    '?', 'A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J', 'K',
    'L', 'M', 'N', 'O', 'P', 'R', 'S', 'T', 'U', 'V', 'W', 'Y',
    'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l',
    'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x',
    'y', 'z'
]
A2N = {c: i for i, c in enumerate(ALPHABET)}
V = len(ALPHABET)
UMLAUT = {'ä': 'a', 'ö': 'o', 'ü': 'u', 'Ä': 'A', 'Ö': 'O', 'Ü': 'U'}


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def softplus(x):
    return np.logaddexp(0.0, x)


class Hand:
    def __init__(self, model_dir):
        W = np.load(os.path.join(model_dir, 'weights.npz'))
        self.K = [W['lstm_cell_kernel'], W['lstm_cell_1_kernel'], W['lstm_cell_2_kernel']]
        self.B = [W['lstm_cell_bias'], W['lstm_cell_1_bias'], W['lstm_cell_2_bias']]
        self.Wa, self.ba = W['attention_weights'], W['attention_biases']
        self.Wg, self.bg = W['gmm_weights'], W['gmm_biases']
        self.model_dir = model_dir
        self._cache = {}

    @staticmethod
    def _lstm(x, h, c, K, b):
        z = np.concatenate([x, h], 1) @ K + b
        i, j, f, o = np.split(z, 4, 1)
        c = sigmoid(f + 1.0) * c + sigmoid(i) * np.tanh(j)
        h = sigmoid(o) * np.tanh(c)
        return h, c

    def _step(self, x, s, onehot, u):
        h1, c1 = self._lstm(np.concatenate([s['w'], x], 1), s['h1'], s['c1'], self.K[0], self.B[0])
        att = softplus(np.concatenate([s['w'], x, h1], 1) @ self.Wa + self.ba)
        alpha, beta, dk = np.split(att, 3, 1)
        kappa = s['kappa'] + dk / 25.0
        beta = np.maximum(beta, 0.01)
        phi = np.sum(alpha[:, :, None] * np.exp(-np.square(kappa[:, :, None] - u) / beta[:, :, None]), 1)
        w = phi @ onehot
        h2, c2 = self._lstm(np.concatenate([x, h1, w], 1), s['h2'], s['c2'], self.K[1], self.B[1])
        h3, c3 = self._lstm(np.concatenate([x, h2, w], 1), s['h3'], s['c3'], self.K[2], self.B[2])
        return dict(h1=h1, c1=c1, h2=h2, c2=c2, h3=h3, c3=c3, kappa=kappa, w=w), phi

    def _sample(self, h3, bias, rng):
        p = (h3 @ self.Wg + self.bg)[0]
        pis, sig, rho, mu, e = p[:20], p[20:60], p[60:80], p[80:120], p[120]
        pis = pis * (1 + bias)
        sig = sig - bias
        pis = np.exp(pis - pis.max()); pis /= pis.sum()
        pis[pis < .01] = 0; pis /= pis.sum()
        sig = np.maximum(np.exp(sig), 1e-4)
        rho = np.clip(np.tanh(rho), -1 + 1e-8, 1 - 1e-8)
        e = np.clip(sigmoid(e), 1e-8, 1 - 1e-8)
        if e < .01:
            e = 0.0
        k = rng.choice(20, p=pis)
        z1, z2 = rng.standard_normal(2)
        dx = mu[k] + sig[k] * z1
        dy = mu[20 + k] + sig[20 + k] * (rho[k] * z1 + np.sqrt(1 - rho[k] ** 2) * z2)
        return np.array([dx, dy, float(rng.random() < e)])

    # optional result cache (deterministic: same text/style/bias/seed -> same strokes). Speeds up re-runs after a reroll.
    memo = None

    def load_memo(self, path):
        import pickle
        self.memo_path = path
        try:
            with open(path, 'rb') as fh:
                self.memo = pickle.load(fh)
        except Exception:
            self.memo = {}
        self._memo_n0 = len(self.memo)

    def save_memo(self):
        import pickle
        if self.memo is not None and len(self.memo) != self._memo_n0:
            with open(self.memo_path, 'wb') as fh:
                pickle.dump(self.memo, fh)

    def write(self, text, style=None, bias=0.75, seed=None, max_retries=4):
        """Returns (strokes Nx3 [dx, dy, pen_up], char_idx N, mapped_text)."""
        if self.memo is not None:
            mk = (text, style, round(float(bias), 4), int(seed) if seed is not None else None, max_retries)
            if mk not in self.memo:
                m, self.memo = self.memo, None
                try:
                    m[mk] = self.write(text, style, bias, seed, max_retries)
                finally:
                    self.memo = m
            off, idx, mapped = self.memo[mk]
            return off.copy(), idx.copy(), mapped
        rng = np.random.default_rng(seed)
        mapped = ''.join(UMLAUT.get(ch, ch) for ch in text)
        bad = [ch for ch in mapped if ch not in A2N]
        if bad:
            raise ValueError(f'unsupported characters: {sorted(set(bad))}')
        for attempt in range(max_retries):
            out = self._write_once(mapped, style, bias, rng)
            if out is not None:
                return (*out, mapped)
        return (*self._write_once(mapped, style, bias, rng, force=True), mapped)

    def _primed(self, style):
        if style not in self._cache:
            xp = np.load(os.path.join(self.model_dir, f'style-{style}-strokes.npy'))
            cp = np.load(os.path.join(self.model_dir, f'style-{style}-chars.npy')).tobytes().decode()
            enc = [A2N[c] for c in cp + ' ']          # style text plus separating space
            Lp = len(enc) + 8
            oh = np.zeros((Lp, V)); oh[np.arange(len(enc)), enc] = 1.0
            up = np.arange(Lp, dtype=float)[None, None, :]
            sp = self._zero()
            for t in range(len(xp)):
                sp, phip = self._step(xp[t:t + 1].astype(float), sp, oh, up)
            self._cache[style] = (sp, int(np.argmax(phip)), cp)
        return self._cache[style]

    @staticmethod
    def _zero():
        z = lambda: np.zeros((1, 400))
        return dict(h1=z(), c1=z(), h2=z(), c2=z(), h3=z(), c3=z(), kappa=np.zeros((1, 10)), w=np.zeros((1, V)))

    def _write_once(self, mapped, style, bias, rng, force=False):
        if style is not None:
            sp, cur0, cp = self._primed(style)
            full = cp + ' ' + mapped
            offset = len(cp) + 1
            s = dict(sp)
        else:
            full, offset, s, cur0 = mapped, 0, self._zero(), 0
        enc = [A2N[c] for c in full] + [0]
        L = len(enc)
        Lpad = L + 8
        onehot = np.zeros((Lpad, V)); onehot[np.arange(L), enc] = 1.0
        u = np.arange(Lpad, dtype=float)[None, None, :]
        pts, idx = [], []
        x = self._sample(s['h3'], bias, rng)
        cur = cur0
        maxT = 40 * len(mapped) + 40
        finished = False
        for t in range(maxT):
            pts.append(x); idx.append(cur - offset)
            s, phi = self._step(x[None, :], s, onehot, u)
            cur = int(np.argmax(phi[0]))
            x = self._sample(s['h3'], bias, rng)
            if (cur >= L - 1 and x[2] == 1) or cur >= L:
                finished = True
                break
        if not finished and not force:
            return None
        return np.array(pts), np.array(idx)


def to_coords(offsets, idx, scale=1.0):
    """offsets -> absolute, smoothed, de-rotated coordinates (image y-down)."""
    o = offsets.copy()
    o[:, :2] *= scale
    c = np.concatenate([np.cumsum(o[:, :2], 0), o[:, 2:3]], 1)
    parts = np.split(np.arange(len(c)), np.where(c[:, 2] == 1)[0] + 1)
    for p in parts:
        if len(p) >= 7:
            c[p, 0] = savgol_filter(c[p, 0], 7, 3, mode='nearest')
            c[p, 1] = savgol_filter(c[p, 1], 7, 3, mode='nearest')
    X = np.c_[np.ones(len(c)), c[:, 0]]
    off, slope = np.linalg.lstsq(X, c[:, 1], rcond=None)[0]
    th = np.arctan(slope)
    R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
    c[:, :2] = c[:, :2] @ R
    c[:, 1] -= off
    c[:, 1] *= -1
    return c, idx


def split_strokes(c):
    out, cur = [], []
    for x, y, up in c:
        cur.append((x, y))
        if up == 1:
            if cur:
                out.append(np.array(cur))
            cur = []
    if cur:
        out.append(np.array(cur))
    return out
