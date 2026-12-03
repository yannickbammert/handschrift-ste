"""Liest eine eTax-Steuererklärung (PDF) für die Falldatei aus.

    python tools/pdf_text.py declaration.pdf etax_seiten/ > etax.txt

- gibt den Text seitenweise mit Layout aus (stdout)
- speichert jede Seite als Bild (150 dpi) in den Ordner, falls pypdfium2 oder pdftoppm vorhanden ist

ACHTUNG: In eTax-PDFs sind die Beträge oft in einer Schrift ohne Zeichenzuordnung gesetzt und erscheinen im
Text nur als «(cid:6)(cid:5)…». Dann die Werte AUS DEN SEITENBILDERN ablesen und doppelt kontrollieren.
"""
import sys, os, shutil, subprocess

pdf = sys.argv[1]
outdir = sys.argv[2] if len(sys.argv) > 2 else None
text_pages = []
try:
    import pdfplumber
    with pdfplumber.open(pdf) as doc:
        text_pages = [p.extract_text(layout=True) or '' for p in doc.pages]
except ImportError:
    import pypdf
    text_pages = [p.extract_text(extraction_mode='layout') or '' for p in pypdf.PdfReader(pdf).pages]
cid = 0
for i, t in enumerate(text_pages):
    print(f'\n===== Seite {i + 1} =====')
    print(t)
    cid += t.count('(cid:')
if outdir:
    os.makedirs(outdir, exist_ok=True)
    try:
        import pypdfium2 as pdfium
        doc = pdfium.PdfDocument(pdf)
        for i in range(len(doc)):
            doc[i].render(scale=150 / 72).to_pil().convert('RGB').save(os.path.join(outdir, f'seite_{i + 1:02d}.png'))
    except ImportError:
        if shutil.which('pdftoppm'):
            subprocess.run(['pdftoppm', '-r', '150', '-png', pdf, os.path.join(outdir, 'seite')], check=True)
        else:
            print('\n[!] Kein PDF-Renderer: Seitenbilder nicht erzeugt – die PDF-Seiten direkt ansehen.', file=sys.stderr)
    print(f'\n[i] Seitenbilder: {outdir}', file=sys.stderr)
if cid:
    print(f'\n[!] {cid} nicht lesbare Zeichen «(cid:…)» gefunden: Beträge sind nicht als Text extrahierbar. '
          f'Werte aus den Seitenbildern ablesen und gegenprüfen.', file=sys.stderr)
