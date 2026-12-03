"""A4-Print-Formular (4 Seiten) -> A3-Bogen wie Abraxas: Blatt 1 = [S.4 | S.1], Blatt 2 = [S.2 | S.3]."""
import sys, pypdf
from pypdf import Transformation
src, dst = sys.argv[1], sys.argv[2]
r = pypdf.PdfReader(src)
w = pypdf.PdfWriter()
W, H = 1190.55, 841.89
for pair in [(3, 0), (1, 2)]:
    page = w.add_blank_page(width=W, height=H)
    for j, p in enumerate(pair):
        page.merge_transformed_page(r.pages[p], Transformation().translate(tx=595.2755 * j, ty=0))
w.write(dst)
