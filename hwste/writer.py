"""Handwriting writer (pen strokes in mm, y down) and ballpoint ink rendering."""
import os, re, zlib, json
import numpy as np
try:
    import cv2
except ImportError:          # fallback renderer uses Pillow
    cv2 = None
from .hand import Hand, to_coords, split_strokes, UMLAUT
from .digitcheck import DigitChecker


def _baseline(c):
    bots = []
    for s in split_strokes(c):
        y = s[:, 1]
        if len(y) >= 3:
            i = np.where((y[1:-1] >= y[:-2]) & (y[1:-1] >= y[2:]))[0] + 1
            bots.extend(y[i])
    if len(bots) < 2:
        return np.percentile(c[:, 1], 88)
    bots = np.array(bots)
    lo, hi = np.percentile(c[:, 1], [5, 95])
    bots = bots[bots > lo + 0.45 * (hi - lo)]
    return np.median(bots) if len(bots) else np.percentile(c[:, 1], 88)


class Writer:
    def __init__(self, hand, style, bias=1.0, cap_mm=3.0, seed=0, reroll=None):
        self.h, self.style, self.bias, self.cap = hand, style, bias, cap_mm
        self.rng = np.random.default_rng(seed)
        self.seed = seed
        self.reroll = reroll or {}
        self.registry = None          # list -> (key, x0, y0, x1, y1) in mm of every text token placed by line()
        rp = os.path.join(hand.model_dir, f'digitrefs-style{style}.json')
        self.checker = None
        if os.path.exists(rp):
            refs = json.load(open(rp))
            meta = refs.pop('_meta', {})
            self.checker = DigitChecker({k: [[np.array(s) for s in st] for st in v] for k, v in refs.items()},
                                        five_bar=meta.get('five_bar', 0.66), five_flag=meta.get('five_flag', False))
        hs = []
        for i, t in enumerate(['HELLO', '4500', 'BEN']):
            off, idx, _ = hand.write(t, style=style, bias=2.0, seed=7 + i)
            c, _ = to_coords(off, idx)
            hs.append(np.percentile(c[:, 1], 97) - np.percentile(c[:, 1], 3))
        self.cap_units = float(np.median(hs))

    # ---------------------------------------------------------------- single token from the model
    def token(self, text, bias=None, key=None):
        """strokes in mm, origin = left end of baseline, y down"""
        if text == '/':                    # not in the model alphabet: one slanted stroke
            r, c = self.rng.normal, self.cap
            t = np.linspace(0, 1, 9)
            x = (0.42 + r(0, 0.03)) * c * t + 0.03 * c * np.sin(np.pi * t)
            y = (0.12 - 1.10 * t) * c + r(0, 0.01, 9)
            return [np.c_[x, y]], float(x.max())
        if text == '@':                    # model 'a' inside a hand-drawn ring
            st, w = self.token('a', bias=bias, key=key)
            pts = np.vstack(st)
            lo, hi = pts.min(0), pts.max(0)
            k = 0.62 * self.cap / max(hi[1] - lo[1], 1e-3)
            st = [(s - (lo + hi) / 2) * k for s in st]
            R = 0.62 * self.cap
            th = np.linspace(-0.25, 2 * np.pi - 0.75, 40)
            ring = np.c_[R * 1.05 * np.cos(th), -R * np.sin(th)] + self.rng.normal(0, 0.02, (40, 2))
            ring[:, 1] *= 1 + 0.04 * np.sin(3 * th)
            st = [s + [R * 1.1, -0.5 * self.cap] for s in st + [ring]]
            x0 = min(s[:, 0].min() for s in st)
            return [s - [x0, 0] for s in st], max(s[:, 0].max() for s in st) - x0
        if text in ('Z', 'X', 'Q'):        # capitals the model lacks: enlarged z/x, O with tail
            st, w = self.token({'Z': 'z', 'X': 'x', 'Q': 'O'}[text], bias=bias, key=key)
            pts = np.vstack(st); hgt = max(-pts[:, 1].min(), 1e-3)
            if text != 'Q':
                top, bot = pts[:, 1].min(), pts[:, 1].max()
                k = (0.97 + self.rng.normal(0, 0.03)) * self.cap / max(bot - top, 1e-3)
                st = [(s - [0, bot]) * k for s in st]
            else:
                x0, x1 = pts[:, 0].min(), pts[:, 0].max(); wq = x1 - x0
                st.append(np.array([[x0 + 0.55 * wq, -0.3 * hgt], [x0 + 0.8 * wq, -0.08 * hgt], [x1 + 0.12 * wq, 0.12 * hgt]]))
            return st, max(s[:, 0].max() for s in st)
        seed = zlib.crc32(f'{self.seed}|{key}|{text}'.encode()) + self.reroll.get(key, 0) * 7919
        punct = ''
        if len(text) > 1 and text[-1] in '.,':
            punct, text = text[-1], text[:-1]          # final period/comma drawn by hand below
        off, idx, mapped = self.h.write(text + ' ', style=self.style, bias=bias or self.bias, seed=seed)
        c, idx = to_coords(off, idx)
        k = self.cap / self.cap_units
        base = _baseline(c)
        c[:, 0] -= c[:, 0].min(); c[:, 1] -= base
        c[:, :2] *= k
        parts = [p for p in np.split(np.arange(len(c)), np.where(c[:, 2] == 1)[0] + 1) if len(p)]
        if len(parts) > 1 and len(parts[0]) <= 2:     # isolated start point
            parts = parts[1:]
        # strokes attending past the word (the padding space) start the next word -> cut;
        # late t-bars/i-dots attend at n and stay
        n = len(text)
        parts = [p for p in parts if not (idx[p].min() >= n + 1 or (idx[p].min() >= n and idx[p].max() >= n + 1))] or parts
        strokes = [c[p, :2].copy() for p in parts]
        # tiny marks: keep on the baseline only for punctuation, high up only for i/j dots
        tiny = lambda s: np.ptp(s[:, 0]) < 0.14 * self.cap and np.ptp(s[:, 1]) < 0.14 * self.cap
        keep = []
        for s in strokes:
            if not tiny(s) or len(strokes) == 1:
                keep.append(s); continue
            low = s[:, 1].mean() > -0.3 * self.cap
            if (low and re.search('[.,:;]', text)) or (not low and re.search('[ij]', mapped)):
                keep.append(s)
        strokes = keep or strokes
        # umlaut dots
        for j, ch in enumerate(text):
            if ch in UMLAUT:
                sel = c[idx == j] if np.sum(idx == j) >= 3 else c[(idx == j) | (idx == j + 1)]
                if len(sel) == 0:
                    continue
                cx = np.median(sel[:, 0]); top = np.percentile(sel[:, 1], 8)
                w = max(np.ptp(sel[:, 0]), 0.6 * self.cap)
                up = 0.75 if ch.isupper() else 0.42
                for sgn in (-1, 1):
                    x = cx + sgn * 0.2 * w + self.rng.normal(0, 0.06)
                    y = top - up * self.cap + self.rng.normal(0, 0.08)
                    dx, dy = 0.18 + self.rng.normal(0, 0.05), -0.12 + self.rng.normal(0, 0.05)
                    strokes.append(np.array([[x, y], [x + dx / 2, y + dy / 2], [x + dx, y + dy]]))
        width = max(s[:, 0].max() for s in strokes)
        if punct:
            r = self.rng.normal
            x = width + (0.16 + abs(r(0, 0.04))) * self.cap
            y = r(0, 0.05)
            if punct == '.':
                strokes.append(np.array([[x, y], [x + 0.08, y + 0.04], [x + 0.16 + r(0, .03), y - 0.01]]))
            else:
                strokes.append(np.array([[x + 0.12, y - 0.08], [x + 0.10, y + 0.25], [x + 0.02, y + 0.55],
                                         [x - 0.12 + r(0, .04), y + 0.85]]))
            width = x + 0.2
        x0 = min(s[:, 0].min() for s in strokes)
        return [s - [x0, 0] for s in strokes], width - x0

    # ---------------------------------------------------------------- checked single glyphs / numbers
    CTX = {'8': ('185', 1)}        # glyphs the model only writes well inside a context

    def token_ctx(self, ch, bias=None, key=None):
        ctx, pos = self.CTX[ch]
        seed = zlib.crc32(f'{self.seed}|{key}|ctx{ctx}'.encode()) + self.reroll.get(key, 0) * 7919
        off, idx, _ = self.h.write(ctx, style=self.style, bias=bias or self.bias, seed=seed)
        c, idx = to_coords(off, idx)
        k = self.cap / self.cap_units
        c[:, 1] -= _baseline(c)
        c[:, :2] *= k
        parts = [p for p in np.split(np.arange(len(c)), np.where(c[:, 2] == 1)[0] + 1) if len(p)]
        sel = [c[p, :2].copy() for p in parts if abs(np.median(idx[p]) - pos) < 0.75 and len(p) > 2]
        if not sel:
            return self.token(ch, bias=bias, key=key)
        x0 = min(s[:, 0].min() for s in sel)
        x1 = max(s[:, 0].max() for s in sel)
        return [s - [x0, 0] for s in sel], x1 - x0

    def glyph(self, ch, key, bias=1.8, tries=30):
        """one character on its own; digits are shape-checked against reference digits and re-drawn"""
        best = None
        gen = self.token_ctx if ch in self.CTX else self.token
        for att in range(tries):
            st, w = gen(ch, bias=bias, key=f'{key}~{att + self.reroll.get(key, 0)}')
            if not (ch.isdigit() and self.checker):
                return st, w
            ok, pred, sc = self.checker.check(st, ch)
            if ok:
                return st, w
            if best is None or sc < best[2]:
                best = (st, w, sc)
        return best[0], best[1]

    def number(self, part, key):
        """numbers digit by digit (checked); . , ' - drawn by hand"""
        out, cx, prev, r, cap = [], 0.0, False, self.rng.normal, self.cap
        for i, ch in enumerate(part):
            if ch.isdigit():
                if prev:
                    cx += (0.13 + abs(r(0, 0.05))) * cap
                st, w = self.glyph(ch, f'{key}:{i}')
                dy = r(0, 0.025) * cap
                out += [s + [cx, dy] for s in st]; cx += w; prev = True
            elif ch in '.,':
                x, y = cx + (0.12 + abs(r(0, 0.03))) * cap, r(0, 0.04)
                if ch == '.':
                    out.append(np.array([[x, y], [x + 0.08, y + 0.04], [x + 0.15, y - 0.01]]))
                else:
                    out.append(np.array([[x + 0.12, y - 0.08], [x + 0.10, y + 0.25], [x + 0.02, y + 0.55], [x - 0.12, y + 0.85]]))
                cx, prev = x + 0.15 + 0.2 * cap, False
            elif ch == "'":
                x = cx + 0.1 * cap
                out.append(np.array([[x + 0.08, -1.0 * cap], [x + 0.04, -0.85 * cap], [x, -0.68 * cap]]))
                cx, prev = x + 0.25 * cap, False
            elif ch == '-':
                x, y = cx + 0.15 * cap, -0.42 * cap + r(0, 0.03)
                out.append(np.array([[x, y], [x + 0.25 * cap, y - 0.02], [x + 0.5 * cap, y + 0.01]]))
                cx, prev = x + 0.65 * cap, False
        return out, cx

    @staticmethod
    def _tokens(text):
        out = []
        for w in text.split(' '):
            if not w:
                continue
            if re.search('[QXZ/@]', w):
                out.append([p for p in re.split('([QXZ/@])', w) if p])
            else:
                out.append([w])
        return out

    def line(self, text, x, base, max_w, key='', drift=True, align='left'):
        """strokes placed on page (mm); x = left edge (align=left) or right edge (align=right)"""
        placed, cx = [], 0.0
        groups = self._tokens(text)
        for gi, grp in enumerate(groups):
            for pi, part in enumerate(grp):
                if re.fullmatch(r"[\d.'\-]*\d[\d.'\-]*[.,]?", part):
                    st, w = self.number(part, key=f'{key}/{gi}.{pi}')
                else:
                    st, w = self.token(part, key=f'{key}/{gi}.{pi}')
                dy = self.rng.normal(0, 0.12)
                placed.append([s + [cx, dy] for s in st])
                cx += w + (0.25 + self.rng.normal(0, 0.05)) * self.cap * (0.35 if pi < len(grp) - 1 else 0)
            cx += (0.85 + self.rng.normal(0, 0.1)) * self.cap
        keys = [f'{key}/{gi}.{pi}' for gi, grp in enumerate(groups) for pi, _ in enumerate(grp)]
        counts = [len(p) for p in placed]
        strokes = [s for p in placed for s in p]
        total = max(s[:, 0].max() for s in strokes)
        sx = min(1.0, max_w / total) if total > 0 else 1.0
        sy = 1.0 if sx > 0.85 else sx / 0.85
        ang = np.deg2rad(self.rng.normal(0, 0.5) - (0.3 if drift else 0))
        R = np.array([[np.cos(ang), np.sin(ang)], [-np.sin(ang), np.cos(ang)]])
        if align == 'right':
            x = x - total * sx
        x += self.rng.normal(0, 0.4); base += self.rng.normal(0, 0.2)
        out = [((s * [sx, sy]) @ R.T) + [x, base] for s in strokes]
        if self.registry is not None:
            i = 0
            for k, n in zip(keys, counts):
                pts = np.vstack(out[i:i + n]); i += n
                self.registry.append((k, *pts.min(0), *pts.max(0)))
        return out

    def cross(self, cx, cy, size, key=''):
        """hand-drawn cross for a checkbox: two slightly curved strokes, a bit larger than the box"""
        import zlib as _z
        r = np.random.default_rng(_z.crc32(f'{self.seed}|{key}|x'.encode()) + self.reroll.get(key, 0) * 7919)
        h = 0.62 * size * (1 + r.normal(0, 0.06))
        out = []
        for sgn in (1, -1):
            t = np.linspace(0, 1, 12)
            a = np.array([-h, -sgn * h]) + r.normal(0, 0.08 * size, 2)
            b = np.array([h, sgn * h]) + r.normal(0, 0.08 * size, 2)
            p = a[None] * (1 - t[:, None]) + b[None] * t[:, None]
            bow = r.normal(0, 0.06) * size * np.sin(np.pi * t)
            nrm = np.array([-(b - a)[1], (b - a)[0]]) / max(np.hypot(*(b - a)), 1e-6)
            out.append(p + bow[:, None] * nrm + [cx, cy] + r.normal(0, 0.15, 2))
        return out


# ---------------------------------------------------------------- ink rendering
def resample(s, step):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(s, axis=0).T))]
    if d[-1] < step:
        return s[:1].repeat(2, 0), d[-1]
    t = np.linspace(0, d[-1], int(d[-1] / step) + 2)
    return np.c_[np.interp(t, d, s[:, 0]), np.interp(t, d, s[:, 1])], d[-1]


def ink_alpha(strokes_mm, w_mm, h_mm, dpi=400, seed=0, pen_mm=0.40, ss=2):
    """alpha (0..1) of a ballpoint pen line for an area w_mm x h_mm"""
    rng = np.random.default_rng(seed)
    PX = dpi * ss / 25.4
    Wp, Hp = round(w_mm / 25.4 * dpi), round(h_mm / 25.4 * dpi)
    if cv2 is None:
        return _ink_alpha_pil(strokes_mm, w_mm, h_mm, dpi, rng, pen_mm)
    mask = np.zeros((Hp * ss, Wp * ss), np.uint8)
    S = 16
    for s in strokes_mm:
        p, L = resample(s * PX, 0.7 * ss / 2)
        n = len(p)
        u = np.linspace(0, 1, n)
        lf = np.interp(u, np.linspace(0, 1, 6), rng.normal(0, 1, 6))
        prof = 1 + 0.10 * lf
        tap = np.clip(np.minimum(u * L, (1 - u) * L) / (0.5 * PX), 0, 1)
        prof *= 0.6 + 0.4 * tap
        inten = np.clip(235 + 18 * lf + rng.normal(0, 4), 190, 255)
        r = pen_mm * PX / 2 * prof
        for (x, y), rr, ii in zip(p, r, inten):
            cv2.circle(mask, (int(x * S), int(y * S)), max(1, int(rr * S)), int(ii), -1, cv2.LINE_AA, 4)
    a = cv2.resize(mask, (Wp, Hp), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    grain = cv2.GaussianBlur(rng.normal(0, 1, (Hp, Wp)).astype(np.float32), (0, 0), 1.2 * dpi / 300)
    a *= np.clip(0.93 + 0.12 * grain, 0.7, 1.0)
    return np.clip(a, 0, 1)


def _ink_alpha_pil(strokes_mm, w_mm, h_mm, dpi, rng, pen_mm, ss=2):
    """same pen model without OpenCV (Pillow + numpy); a bit slower"""
    from PIL import Image, ImageDraw, ImageFilter
    PX = dpi * ss / 25.4
    Wp, Hp = round(w_mm / 25.4 * dpi), round(h_mm / 25.4 * dpi)
    img = Image.new('L', (Wp * ss, Hp * ss), 0)
    dr = ImageDraw.Draw(img)
    for s in strokes_mm:
        p, L = resample(s * PX, 0.7)
        n = len(p)
        u = np.linspace(0, 1, n)
        lf = np.interp(u, np.linspace(0, 1, 6), rng.normal(0, 1, 6))
        prof = (1 + 0.10 * lf) * (0.6 + 0.4 * np.clip(np.minimum(u * L, (1 - u) * L) / (0.5 * PX), 0, 1))
        inten = int(np.clip(235 + 18 * lf.mean() + rng.normal(0, 4), 190, 255))
        r = pen_mm * PX / 2 * prof
        for (x, y), rr in zip(p, r):
            dr.ellipse([x - rr, y - rr, x + rr, y + rr], fill=inten)
    img = img.resize((Wp, Hp), Image.BOX)
    a = np.asarray(img, np.float32) / 255
    g = Image.fromarray(((rng.normal(0, 1, (Hp, Wp)) * 40) + 128).clip(0, 255).astype(np.uint8))
    grain = (np.asarray(g.filter(ImageFilter.GaussianBlur(1.2 * dpi / 300)), np.float32) - 128) / 40 * 2.2
    a *= np.clip(0.93 + 0.12 * grain, 0.7, 1.0)
    return np.clip(a, 0, 1)
