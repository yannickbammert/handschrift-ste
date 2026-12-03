"""Kontrollbilder mit Nummern (F = Feld, z.f = Kammfeld-Zeile.Feld, B = Checkbox, z = Ziffer) fuer die index-basierten
Operationen:  python tools/annot_idx.py forms/SO2027_VA [110/0 ...]  -> forms/<jahr>/idx/<id>_<seite>.png"""
import json, sys, cv2
D = sys.argv[1]
g = json.load(open(f'{D}/geom.json'))
import os; os.makedirs(f'{D}/idx', exist_ok=True)
for k in (sys.argv[2:] or sorted(g)):
    f, p = k.split('/')
    img = cv2.imread(f'{D}/check/{f}_p{p}.png')
    for ri, r in enumerate(sorted(g[k]['rows'], key=lambda r: r['cy'])):
        for fj, fl in enumerate(r['fields']):
            for c in fl:
                cv2.rectangle(img, tuple(c[:2]), tuple(c[2:]), (0, 0, 255), 2)
            cv2.putText(img, f'{ri}.{fj}', (int(fl[0][0]) + 2, int(fl[0][1]) - 4), 0, 1.0, (200, 0, 0), 3)
        if 'ziffer' in r:
            cv2.putText(img, 'z' + r['ziffer'], (int(r['fields'][-1][-1][2]) + 6, int(r['cy']) + 10), 0, 1.0, (0, 120, 0), 3)
    for i, fl in enumerate(g[k]['fields']):
        cv2.rectangle(img, tuple(fl[:2]), tuple(fl[2:]), (255, 0, 255), 3)
        cv2.putText(img, f'F{i}', (int(fl[0]) + 4, int(fl[3]) - 8), 0, 1.3, (160, 0, 160), 3)
    for i, b in enumerate(g[k]['boxes']):
        cv2.rectangle(img, (int(b['x0']), int(b['top'])), (int(b['x1']), int(b['bottom'])), (0, 140, 255), 3)
        cv2.putText(img, f'B{i}', (int(b['x0']) - 10, int(b['top']) - 4), 0, 0.9, (0, 100, 255), 3)
    cv2.imwrite(f'{D}/idx/{f}_{p}.png', cv2.resize(img, None, fx=0.42, fy=0.42, interpolation=cv2.INTER_AREA))
print('ok')
