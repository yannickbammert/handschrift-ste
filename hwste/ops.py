"""Form-filling operations. All page coordinates: pixels of the form page rendered at 300 dpi
(origin top-left) -> converted to mm for the writer. One FormFiller per case."""
import numpy as np
from .writer import Writer

P300 = 300 / 25.4
mm = lambda px: px / P300


class FormFiller:
    def __init__(self, hand, geom, reroll=None, style=0, seeds=(21, 22, 23), text_cap=2.75, comb_cap=3.1, small_cap=2.6):
        self.H, self.G, self.reroll = hand, geom, reroll or {}
        self.style = style
        self.WT = Writer(hand, style=style, bias=1.0, cap_mm=text_cap, seed=seeds[0], reroll=self.reroll)   # text in fields
        self.WD = Writer(hand, style=style, bias=1.8, cap_mm=comb_cap, seed=seeds[1], reroll=self.reroll)   # comb cells
        self.WS = Writer(hand, style=style, bias=1.8, cap_mm=small_cap, seed=seeds[2], reroll=self.reroll)  # small combs
        self.rng = np.random.default_rng(4)
        self.strokes = {}            # page -> list of Nx2 arrays (mm)
        self.keys = {}               # page -> list of (key, x0, y0, x1, y1) mm
        self.page = None

    # ------------------------------------------------------------ bookkeeping
    def set_page(self, k):
        self.page = k
        self.strokes.setdefault(k, [])
        self.keys.setdefault(k, [])
        for w in (self.WT, self.WD, self.WS):
            w.registry = self.keys[k]

    def add(self, strokes, page=None):
        self.strokes.setdefault(page or self.page, []).extend(strokes)

    # ------------------------------------------------------------ geometry
    def words(self, k, text):
        return sorted([w for w in self.G[k]['words'] if w['text'] == text], key=lambda w: (round(w['top'] / 20), w['x0']))

    def word(self, k, text, occ=0):
        ws = self.words(k, text)
        if len(ws) <= occ:
            raise KeyError(f'{k}: Wort «{text}» (occ {occ}) nicht gefunden')
        return ws[occ]

    def label(self, k, z):
        """Ziffer label: the occurrence furthest right (sidebar notes repeat numbers on the left)"""
        ws = [w for w in self.G[k]['words'] if w['text'] == z]
        if not ws:
            raise KeyError(f'{k}: Ziffer {z} nicht gefunden')
        return max(ws, key=lambda w: w['x0'])

    def zfields(self, k, z):
        w = self.label(k, z)
        wy = (w['top'] + w['bottom']) / 2
        rows = [r for r in self.G[k]['rows'] if abs(r['cy'] - wy) < 35]
        if not rows:
            raise KeyError(f'{k}: keine Kästchen auf der Zeile von Ziffer {z}')
        r = min(rows, key=lambda r: abs(r['cy'] - wy))
        left = [f for f in r['fields'] if f[-1][2] < w['x0']]
        right = [f for f in r['fields'] if f[0][0] > w['x1']]
        return left, right

    def zcells(self, k, z, col='main'):
        """col: main (last field right of label) | staat (1st right) | bund (2nd right) | eff (last field left of label)"""
        left, right = self.zfields(k, z)
        if col in ('staat', 'bund') and len(right) == 1:     # columns bridged by '*' cells: split at the widest gap
            cs = sorted(right[0])
            gaps = [b[0] - a[2] for a, b in zip(cs, cs[1:])]
            i = int(np.argmax(gaps)) + 1
            right = [cs[:i], cs[i:]]
        return {'main': lambda: right[-1], 'staat': lambda: right[0], 'bund': lambda: right[1], 'eff': lambda: left[-1]}[col]()

    def field_right_of(self, k, lab, occ=0):
        w = self.word(k, lab, occ); wy = (w['top'] + w['bottom']) / 2
        cand = [f for f in self.G[k]['fields'] if abs((f[1] + f[3]) / 2 - wy) < 25 and f[0] > w['x1'] - 8]
        if not cand:
            raise KeyError(f'{k}: kein Eingabefeld rechts von «{lab}»')
        return min(cand, key=lambda f: f[0] - w['x1'])

    def box_left_of(self, k, word, occ=0):
        w = self.word(k, word, occ); wy = (w['top'] + w['bottom']) / 2
        bs = [b for b in self.G[k]['boxes'] if b['x1'] <= w['x0'] + 2 and abs((b['top'] + b['bottom']) / 2 - wy) < 25]
        if not bs:
            raise KeyError(f'{k}: keine Checkbox links von «{word}»')
        return max(bs, key=lambda b: b['x1'])

    # ------------------------------------------------------------ primitives
    def _punct(self, wr, ch):
        cap = wr.cap
        if ch == '.':
            return [np.array([[0, 0], [0.08, 0.04], [0.15, -0.01]])]
        if ch == ',':
            return [np.array([[0.12, -0.08], [0.10, 0.25], [0.02, 0.55], [-0.12, 0.85]])]
        if ch == '-':
            y = -0.42 * cap
            return [np.array([[0, y], [0.3 * cap, y - 0.02], [0.6 * cap, y + 0.01]])]
        return None

    def glyphs(self, wr, text, key):
        out = []
        for i, ch in enumerate(text):
            if ch == ' ':
                out.append(None); continue
            p = self._punct(wr, ch)
            out.append(p if p is not None else wr.glyph(ch, f'{key}/{i}')[0])
        return out

    def put_in_cells(self, groups, cells, key=None, text=None):
        out = []
        for i, (g, c) in enumerate(zip(groups, cells)):
            if not g:
                continue
            pts = np.vstack(g)
            gx = (pts[:, 0].min() + pts[:, 0].max()) / 2
            cw, ch_ = mm(c[2] - c[0]), mm(c[3] - c[1])
            sc = min(1.0, 0.80 * cw / max(np.ptp(pts[:, 0]), 1e-3), 0.78 * ch_ / max(np.ptp(pts[:, 1]), 1e-3))
            cx = mm((c[0] + c[2]) / 2) + self.rng.normal(0, 0.15)
            base = mm(c[3]) - 0.95 + self.rng.normal(0, 0.12)
            over = -pts[:, 1].min() * sc - (ch_ - 1.25)          # keep tall glyphs inside the cell
            if over > 0:
                base += over
            out += [(s - [gx, 0]) * sc + [cx, base] for s in g]
            if key and text and not text[i].isdigit():         # letters in combs get a reroll key in the review sheet
                self.keys[self.page].append((f'{key}/{i}', mm(c[0]), mm(c[1]), mm(c[2]), mm(c[3])))
        return out

    def comb(self, cells, text, key, align='left', wr=None):
        wr = wr or self.WD
        if len(text) > len(cells):
            raise ValueError(f'{key}: «{text}» hat {len(text)} Zeichen, aber nur {len(cells)} Kästchen')
        tgt = cells[:len(text)] if align == 'left' else cells[-len(text):]
        # keep index alignment between text and target cells
        return self.put_in_cells(self.glyphs(wr, text, key), tgt, key, text)

    def text_line(self, x_px, base_px, text, key, max_w_mm=150, wr=None):
        return (wr or self.WT).line(text, mm(x_px), mm(base_px), max_w_mm, key=key)

    def text_in_field(self, f, text, key, dx_mm=1.6, wr=None):
        return (wr or self.WT).line(text, mm(f[0]) + dx_mm, mm(f[3]) - 0.8, mm(f[2] - f[0]) - dx_mm - 1.0, key=key)

    def signature(self, text, x_mm, base_mm, seed, style=9, cap=5.4, ang=-5):
        w = Writer(self.H, style=style, bias=0.35, cap_mm=cap, seed=seed, reroll=self.reroll)
        st, sw = w.token(text, bias=0.35, key=f'sig{seed}')
        st = [s * [1.2, 1.0] for s in st]; sw *= 1.2
        t = np.linspace(0, 1, 40)
        fl = np.c_[sw * (1.03 - 1.0 * t), 1.4 + 0.55 * np.sin(np.pi * t) + 0.35 * t]
        st.append(fl + np.random.default_rng(seed).normal(0, 0.03, fl.shape))
        a = np.deg2rad(ang)
        R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        out = [(s @ R.T) + [x_mm, base_mm] for s in st]
        pts = np.vstack(out)
        self.keys[self.page].append((f'sig{seed}/0.0', *pts.min(0), *pts.max(0)))
        return out

    # ------------------------------------------------------------ operations (see README, «Operationen»)
    def run(self, k, ops):
        self.set_page(k)
        for i, op in enumerate(ops):
            fn = getattr(self, 'op_' + op['op'], None)
            if fn is None:
                raise ValueError(f'{k}: unbekannte Operation {op["op"]}')
            try:
                fn(k, op, op.get('key', f'{k}#{i}'))
            except Exception as e:
                raise RuntimeError(f'{k} Operation #{i} {op}: {e}') from e

    @staticmethod
    def split_star(cs):
        """amount fields may start with a narrower '*' cell (minus sign only)"""
        if len(cs) > 1 and (cs[0][2] - cs[0][0]) < 43 and (cs[1][2] - cs[1][0]) >= 43:
            return cs[0], cs[1:]
        return None, cs

    def amount_in(self, cs, value, key):
        """integer amount right-aligned in comb cells; negative: '-' in the '*' cell"""
        v = int(value)
        star, cs = self.split_star(cs)
        t = str(abs(v))
        if len(t) > len(cs):
            raise ValueError(f'{t} passt nicht in {len(cs)} Kästchen')
        out = self.put_in_cells(self.glyphs(self.WD, t, key), cs[-len(t):])
        if v < 0:
            if star is None:
                raise ValueError(f'{key}: negativer Betrag, aber kein *-Kästchen')
            out += self.put_in_cells(self.glyphs(self.WD, '-', key + '/neg'), [star])
        return out

    def op_amount(self, k, op, key):
        cs = self.zcells(k, str(op['z']), op.get('col', 'main'))
        self.add(self.amount_in(cs, op['value'], op.get('key', f"{k}/{op['z']}/{op.get('col', 'main')}")))

    def op_amounts(self, k, op, key):
        """{"op":"amounts","col":"main","values":{"100":74486,...}}  or values {"500":[8530,7135]} for staat/bund"""
        for z, v in op['values'].items():
            if isinstance(v, (list, tuple)):
                self.op_amount(k, {'z': z, 'col': 'staat', 'value': v[0]}, None)
                self.op_amount(k, {'z': z, 'col': 'bund', 'value': v[1]}, None)
            else:
                self.op_amount(k, {'z': z, 'col': op.get('col', 'main'), 'value': v}, None)

    def op_field(self, k, op, key):
        f = self.field_right_of(k, op['label'], op.get('occ', 0))
        if 'max_width_px' in op:
            f = [f[0], f[1], f[0] + op['max_width_px'], f[3]]
        self.add(self.text_in_field(f, op['text'], key))

    def op_field_left_of_z(self, k, op, key):
        w = self.label(k, str(op['z'])); wy = (w['top'] + w['bottom']) / 2
        cand = [f for f in self.G[k]['fields'] if f[2] < w['x0']]
        f = min(cand, key=lambda f: abs((f[1] + f[3]) / 2 - wy))
        self.add(self.text_in_field(f, op['text'], key))

    def op_check(self, k, op, key):
        b = self.box_left_of(k, op['label'], op.get('occ', 0))
        s = mm(b['x1'] - b['x0'])
        self.add(self.WT.cross(mm((b['x0'] + b['x1']) / 2), mm((b['top'] + b['bottom']) / 2), s, key=key))

    def op_comb_row(self, k, op, key):
        """all cells of detected cell-row #row (top to bottom) as one comb, e.g. the IBAN on 110 p.1"""
        rows = sorted(self.G[k]['rows'], key=lambda r: r['cy'])
        if 'row' in op:
            r = rows[op['row']]
        else:
            r = min(rows, key=lambda r: abs(r['cy'] - op['y_px']))
        fields = r['fields'] if 'field' not in op else [r['fields'][op['field']]]
        cells = [c for f in fields for c in f]
        wr = self.WS if op.get('size') == 'small' else self.WD
        self.add(self.comb(cells, op['text'].replace(' ', '') if op.get('strip_spaces') else op['text'], key, op.get('align', 'left'), wr))

    def op_text_at(self, k, op, key):
        self.add(self.text_line(op['x_px'], op['y_px'], op['text'], key, op.get('max_w_mm', 150)))

    def op_lines(self, k, op, key):
        for i, t in enumerate(op['texts']):
            self.add(self.text_line(op['x_px'], op['y_px'] + op.get('dy_px', 56) * i, t, f'{key}{i}'))

    def op_after_word(self, k, op, key):
        w = self.word(k, op['word'], op.get('occ', 0))
        self.add(self.text_line(w['x1'] + op.get('dx_px', 45), w['bottom'] + op.get('dy_px', -7), op['text'], key))

    def op_ort_datum(self, k, op, key):
        o = self.word(k, op.get('word', 'Ort'), op.get('occ', 0))
        self.add(self.text_line(o['x0'] + 25, o['top'] - 8 - 0.9 * P300, op['text'], key))

    def op_signature(self, k, op, key):
        """signature above 'Unterschriften … Person 1 / Person 2': {"person": 1|2} (or legacy person_occ)"""
        u = self.word(k, 'Unterschriften')
        if 'person' in op:
            ps = sorted([w for w in self.G[k]['words'] if w['text'] == 'Person' and abs(w['top'] - u['top']) < 30],
                        key=lambda w: w['x0'])
            p = ps[op['person'] - 1]
        else:
            p = self.word(k, 'Person', op.get('person_occ', 0))
        self.add(self.signature(op['text'], mm(p['x0'] + 30), mm(u['top'] - 8) - 1.6, seed=op.get('seed', 41),
                                style=op.get('style', 9)))

    def op_wv_rows(self, k, op, key):
        """Wertschriftenverzeichnis: left half on page `k` (code, nennwert, valoren, bezeichnung),
        right half on op['right_page'] (datum, datum, steuerwert, A, B, VVK). Row i of both pages = same asset."""
        kr = op['right_page']
        r1 = sorted(self.G[k]['rows'], key=lambda r: r['cy'])
        r2 = sorted(self.G[kr]['rows'], key=lambda r: r['cy'])
        start = op.get('first_row', 0)
        for n, row in enumerate(op['rows']):
            i = start + n
            f1 = sorted(r1[i]['fields'], key=lambda f: f[0][0])
            f2 = sorted(r2[i]['fields'], key=lambda f: f[0][0])
            kk = f"{op.get('key', 'wv')}{i}"
            if row.get('code'):
                self.add(self.comb(f1[0], row['code'], f'{kk}/code'))
            if row.get('nennwert'):
                self.add(self.comb(f1[1], str(row['nennwert']), f'{kk}/nenn', align='right'))
            if row.get('valor'):
                self.add(self.comb(f1[2], str(row['valor']), f'{kk}/valor', align='right'))
            self.add(self.comb(f1[3], row['bezeichnung'], f'{kk}/bez'))
            self.set_page(kr)
            for j, name in ((0, 'eroeffnung'), (1, 'verfall')):
                if row.get(name):
                    self.add(self.comb(f2[j], row[name], f'{kk}/{name}'))
            for j, name, short in ((2, 'steuerwert', 'sw'), (3, 'A', 'a'), (4, 'B', 'b'), (5, 'vvk', 'vvk')):
                if row.get(name) is not None:
                    self.add(self.comb(f2[j], str(row[name]), f'{kk}/{short}', align='right'))
            self.set_page(k)

    def op_wv_total(self, k, op, key):
        """total line of the WV (page 3): {"z":"7020","column":"steuerwert","value":...}; column in steuerwert|A|B|vvk"""
        rows = sorted(self.G[k]['rows'], key=lambda r: r['cy'])
        head = sorted(rows[0]['fields'], key=lambda f: f[0][0])
        xs = {'steuerwert': head[2][0][0], 'A': head[3][0][0], 'B': head[4][0][0], 'vvk': head[5][0][0]}
        w = self.label(k, str(op['z'])); wy = (w['top'] + w['bottom']) / 2
        r = min(rows, key=lambda r: abs(r['cy'] - wy))
        f = [f for f in r['fields'] if abs(f[0][0] - xs[op['column']]) < 15][0]
        self.add(self.comb(f, str(op['value']), key, align='right'))

    # ------------------------------------------------------------ index-based operations (see forms/<jahr>/idx/*.png)
    def rows_sorted(self, k):
        return sorted(self.G[k]['rows'], key=lambda r: r['cy'])

    def row_field(self, k, r, f):
        rows = self.rows_sorted(k)
        if r >= len(rows) or f >= len(rows[r]['fields']):
            raise KeyError(f'{k}: Kästchenzeile {r}.{f} gibt es nicht')
        return rows[r]['fields'][f]

    def op_f(self, k, op, key):
        """text in input field #i (light-green field, numbering as on idx image); align left|right"""
        self._f(k, op['i'], str(op['text']), op.get('align', 'left'), key, op.get('max_width_px'))

    def _f(self, k, i, text, align, key, max_w_px=None):
        f = self.G[k]['fields'][i]
        if max_w_px:
            f = [f[0], f[1], f[0] + max_w_px, f[3]]
        if align in ('r', 'right'):
            x1 = mm(f[2]) - 1.6
            self.add(self.WT.line(text, x1, mm(f[3]) - 0.8, mm(f[2] - f[0]) - 2.6, key=key, align='right'))
        else:
            self.add(self.text_in_field(f, text, key))

    def op_fs(self, k, op, key):
        """several fields: items [[i, text], [i, text, "r"], ...]"""
        for it in op['items']:
            self._f(k, it[0], str(it[1]), it[2] if len(it) > 2 else 'left', f'{key}F{it[0]}')

    def op_cb(self, k, op, key):
        """cross checkbox(es) #i (orange B-numbers on the idx image)"""
        for i in (op['i'] if isinstance(op['i'], list) else [op['i']]):
            b = self.G[k]['boxes'][i]
            sz = mm(b['x1'] - b['x0'])
            self.add(self.WT.cross(mm((b['x0'] + b['x1']) / 2), mm((b['top'] + b['bottom']) / 2), sz, key=f'{key}B{i}'))

    def op_xat(self, k, op, key):
        """cross at x_px, y_px (centre, 300 dpi) for boxes the analysis did not find"""
        for x, y in op['at']:
            self.add(self.WT.cross(mm(x), mm(y), op.get('size_mm', 2.6), key=f'{key}@{x}'))

    def op_cs(self, k, op, key):
        """comb cells by row/field index: items [[r, f, text], [r, f, text, "r"|"amt"], ...]
        "r" = right-aligned text, "amt" = amount (right-aligned, '*' cell for minus)"""
        for it in op['items']:
            r, f, text = it[0], it[1], str(it[2])
            mode = it[3] if len(it) > 3 else 'l'
            cells = self.row_field(k, r, f)
            if len(it) > 4:                                  # optional cell slice [a, b] of a merged field
                cells = cells[it[4][0]:it[4][1]]
            kk = f'{key}R{r}.{f}' + (f':{it[4][0]}' if len(it) > 4 else '')
            if mode == 'amt':
                if op.get('size') == 'small':
                    self.add(self.put_in_cells(self.glyphs(self.WS, text, kk), cells[-len(text):]))
                else:
                    self.add(self.amount_in(cells, int(text), kk))
            else:
                wr = self.WS if op.get('size') == 'small' else self.WD
                self.add(self.comb(cells, text, kk, 'right' if mode == 'r' else 'left', wr))

    def op_chf_rp(self, k, op, key):
        """amount with Rappen in a comb whose last 2 cells are Rp (e.g. 3010): value "4953.55" """
        cs = self.zcells(k, str(op['z']), op.get('col', 'main'))
        chf, rp = str(op['value']).split('.')
        star, cs = self.split_star(cs)
        self.add(self.put_in_cells(self.glyphs(self.WD, chf, key + '/chf'), cs[:-2][-len(chf):]))
        self.add(self.put_in_cells(self.glyphs(self.WD, rp, key + '/rp'), cs[-2:]))

    def op_at(self, k, op, key):
        """text with baseline at (x_px, y_px); align left|right (x = right end)"""
        self.add(self.WT.line(str(op['text']), mm(op['x_px']), mm(op['y_px']), op.get('max_w_mm', 150), key=key,
                              align=op.get('align', 'left')))

    def op_sig_at(self, k, op, key):
        """signature with baseline start at (x_px, y_px)"""
        self.add(self.signature(op['text'], mm(op['x_px']), mm(op['y_px']), seed=op.get('seed', 41),
                                style=op.get('style', 9)))

    def op_wv_line(self, k, op, key):
        """WV right page: value in sorted cell-row #row (e.g. 'Übertrag ab Formular DA-1'), column steuerwert|A|B|vvk"""
        rows = self.rows_sorted(k)
        head = sorted(rows[0]['fields'], key=lambda f: f[0][0])
        xs = {'steuerwert': head[2][0][0], 'A': head[3][0][0], 'B': head[4][0][0], 'vvk': head[5][0][0]}
        f = [f for f in rows[op['row']]['fields'] if abs(f[0][0] - xs[op['column']]) < 15][0]
        self.add(self.amount_in(f, op['value'], key))
