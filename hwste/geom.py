"""Detect comb cells, input fields and checkboxes on rendered forms; map rows to Ziffer labels."""
import re, json, sys
import numpy as np, cv2, pdfplumber   # only needed for NEW forms (see analyse_forms.py)

DPI = 300
PT = DPI / 72.0


def cells_on(img):
    """white cell interiors enclosed by green; (x0,y0,x1,y1) px"""
    b, g, r = [img[..., i].astype(int) for i in range(3)]
    white = (b > 238) & (g > 238) & (r > 238)
    n, lab, st, cen = cv2.connectedComponentsWithStats(white.astype(np.uint8), 4)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if 22 <= w <= 75 and 34 <= h <= 75 and a > 0.55 * w * h:
            ring = img[max(0, y - 4):y + h + 4, max(0, x - 4):x + w + 4]
            rb, rg, rr = [ring[..., k].astype(int) for k in range(3)]
            greenish = ((rg - rr) > 20) & (rg > 180)
            if greenish.mean() > 0.12:
                out.append((int(x), int(y), int(x + w), int(y + h)))
    return out


def fields_on(img):
    """light green filled input fields; rects px"""
    b, g, r = [img[..., i].astype(int) for i in range(3)]
    lg = (np.abs(r - 223) < 12) & (np.abs(g - 240) < 10) & (np.abs(b - 232) < 12)
    lg = cv2.morphologyEx(lg.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(lg, 4)
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if w > 100 and 35 <= h <= 110 and a > 0.75 * w * h:
            out.append((int(x), int(y), int(x + w), int(y + h)))
    return sorted(out, key=lambda t: (t[1], t[0]))


def group_rows(cells, tol=18, gap=30):
    cells = sorted(cells, key=lambda c: (c[1] + c[3]) / 2)
    rows = []
    for c in cells:
        cy = (c[1] + c[3]) / 2
        if rows and abs(rows[-1]['cy'] - cy) < tol:
            rows[-1]['cells'].append(c)
            rows[-1]['cy'] = float(np.mean([(k[1] + k[3]) / 2 for k in rows[-1]['cells']]))
        else:
            rows.append({'cy': float(cy), 'cells': [c]})
    for r in rows:
        r['cells'].sort()
        fields, cur = [], [r['cells'][0]]
        for a, b in zip(r['cells'], r['cells'][1:]):
            if b[0] - a[2] > gap:
                fields.append(cur); cur = []
            cur.append(b)
        fields.append(cur)
        r['fields'] = fields
    return rows


def words_of(pdf_path, page_no):
    p = pdfplumber.open(pdf_path).pages[page_no]
    ws = p.extract_words(keep_blank_chars=False, use_text_flow=True)
    boxes = [dict(x0=r['x0'] * PT, x1=r['x1'] * PT, top=r['top'] * PT, bottom=r['bottom'] * PT)
             for r in p.rects if 5 < r['width'] < 12 and 5 < r['height'] < 12]
    return [dict(text=w['text'], x0=w['x0'] * PT, x1=w['x1'] * PT, top=w['top'] * PT, bottom=w['bottom'] * PT) for w in ws], boxes


def analyse(pdf_path, img_path, page_no, vis_path=None):
    img = cv2.imread(img_path)
    rows = group_rows(cells_on(img))
    words, boxes = words_of(pdf_path, page_no)
    zif = [w for w in words if re.fullmatch(r'\d{3,4}', w['text'])]
    for r in rows:
        spans = [(f[0][0] - 5, f[-1][2] + 5) for f in r['fields']]
        cand = [w for w in zif if abs((w['top'] + w['bottom']) / 2 - r['cy']) < 30
                and not any(a <= (w['x0'] + w['x1']) / 2 <= b for a, b in spans)      # glyphs inside the cells
                and w['x1'] < r['fields'][-1][0][0]]                                      # label sits left of the last field
        if cand:
            r['ziffer'] = max(cand, key=lambda w: w['x0'])['text']                       # sidebar notes are further left
            r['labels'] = sorted((w['text'], w['x0']) for w in cand)
    res = dict(rows=rows, fields=fields_on(img), words=words, boxes=boxes)
    if vis_path:
        vis = img.copy()
        for r in rows:
            for f in r['fields']:
                for c in f:
                    cv2.rectangle(vis, c[:2], c[2:], (0, 0, 255), 2)
            if 'ziffer' in r:
                cv2.putText(vis, r['ziffer'], (int(r['fields'][-1][-1][2]) + 8, int(r['cy']) + 10), 0, 1.1, (255, 0, 0), 3)
        for f in res['fields']:
            cv2.rectangle(vis, f[:2], f[2:], (255, 0, 255), 3)
        for b in boxes:
            cv2.rectangle(vis, (int(b['x0']), int(b['top'])), (int(b['x1']), int(b['bottom'])), (0, 160, 255), 3)
        cv2.imwrite(vis_path, cv2.resize(vis, None, fx=0.4, fy=0.4))
    return res


if __name__ == '__main__':
    d, out_json = sys.argv[1:3]
    pages = {'110': 4, '160': 4, '130': 2, '137': 1, '190': 2}
    res = {}
    for f, n in pages.items():
        for pg in range(n):
            k = f'{f}/{pg}'
            res[k] = analyse(f'{d}/{f}.pdf', f'{d}/{f}_p{pg}.png', pg, f'{d}/geom_{f}_{pg}.png')
            R = res[k]
            print(k, 'rows', len(R['rows']), 'cells', sum(len(c) for r in R['rows'] for c in r['fields']),
                  'fields', len(R['fields']), 'boxes', len(R['boxes']), 'ziffern', [r['ziffer'] for r in R['rows'] if 'ziffer' in r])
    json.dump(res, open(out_json, 'w'), default=int)
