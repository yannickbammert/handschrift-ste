"""Prüft die Python-Umgebung und sagt, welcher Weg genutzt wird.   python check_env.py"""
import sys, importlib, shutil

need = {'numpy': 'Pflicht', 'PIL': 'Pflicht (Pillow)'}
opt = {
    'scipy': 'Glättung (sonst numpy-Ersatz, identisches Ergebnis)',
    'cv2': 'schneller Tinten-Renderer + Formular-Vermessung (sonst Pillow-Renderer, langsamer)',
    'pypdf': 'Direktdruck als Vektor-PDF (zusammen mit reportlab)',
    'reportlab': 'Direktdruck als Vektor-PDF (zusammen mit pypdf)',
    'pypdfium2': 'Formularseiten rendern (Kontrollbilder, Raster-Direktdruck, neue Formulare vermessen)',
    'pdfplumber': 'neue Formulare vermessen; eTax-Text auslesen',
}
ok = True
print('Python', sys.version.split()[0])
for m, why in {**need, **opt}.items():
    try:
        importlib.import_module(m); st = 'OK'
    except ImportError:
        st = 'FEHLT'
        ok = ok and m not in need
    print(f'  {m:11s} {st:6s} {why}')
print('  pdftoppm   ', 'OK' if shutil.which('pdftoppm') else 'FEHLT', ' (Ersatz für pypdfium2 beim Rendern)')
print('\nGrundfunktion (Handschrift + Überdruck-PDF):', 'möglich' if ok else 'NICHT möglich – numpy/Pillow fehlen')
print('Installieren, falls erlaubt: pip install -r requirements.txt')
