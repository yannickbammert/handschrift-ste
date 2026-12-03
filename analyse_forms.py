"""Vermisst Formulare (Kammfelder, Eingabefelder, Checkboxen, Ziffern-Labels) -> geom.json + Kontrollbilder.
Nur nötig für NEUE Formulare. Braucht opencv-python, pdfplumber, pypdfium2.

    python analyse_forms.py --form 140=forms/SO2025/140.pdf --form 110=forms/SO2025/110.pdf \
                            --geom forms/SO2025/geom.json

Bestehende Einträge in geom.json bleiben erhalten (werden pro Formular ersetzt).
Kontrollbilder: <geom-ordner>/check/geom_<id>_<seite>.png  (rot = Kästchen, blau = erkannte Ziffer,
magenta = Eingabefeld, orange = Checkbox). Unbedingt ansehen!
"""
import sys, os, json, argparse

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--form', action='append', required=True, help='id=pfad.pdf')
    ap.add_argument('--geom', required=True)
    a = ap.parse_args()
    import pypdfium2 as pdfium
    from hwste.geom import analyse
    geom = json.load(open(a.geom)) if os.path.exists(a.geom) else {}
    chk = os.path.join(os.path.dirname(os.path.abspath(a.geom)), 'check')
    os.makedirs(chk, exist_ok=True)
    for spec in a.form:
        fid, pdf = spec.split('=', 1)
        doc = pdfium.PdfDocument(pdf)
        for pg in range(len(doc)):
            png = os.path.join(chk, f'{fid}_p{pg}.png')
            doc[pg].render(scale=300 / 72).to_pil().convert('RGB').save(png)
            k = f'{fid}/{pg}'
            geom[k] = analyse(pdf, png, pg, os.path.join(chk, f'geom_{fid}_{pg}.png'))
            R = geom[k]
            print(k, 'Kästchen-Zeilen', len(R['rows']), 'Felder', len(R['fields']), 'Checkboxen', len(R['boxes']),
                  'Ziffern', [r['ziffer'] for r in R['rows'] if 'ziffer' in r])
    json.dump(geom, open(a.geom, 'w'), default=int)
    print('gespeichert:', a.geom)


if __name__ == '__main__':
    main()
