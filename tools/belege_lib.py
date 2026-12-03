"""Gemeinsame Ausgabe für Testbelege: eine A4-Seite pro Beleg, Wasserzeichen TESTBELEG, Belegliste (Markdown).
    from belege_lib import beleg, render;  beleg(...);  render(B, 'out.pdf', 'liste.md', 'Testfall X')"""
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm


def beleg(B, titel, von, adr, datum, an, zeilen, total=None, text='', ziel='', font='Helvetica'):
    B.append(dict(titel=titel, von=von, adr=adr, datum=datum, an=an, zeilen=zeilen, total=total, text=text, ziel=ziel,
                  font=font))


def draw(c, b, n, fall=''):
    W, H = A4
    fb = {'Helvetica': 'Helvetica-Bold', 'Times-Roman': 'Times-Bold', 'Courier': 'Courier-Bold'}[b['font']]
    c.setFillColorRGB(0.94, 0.94, 0.94)
    c.saveState(); c.translate(W / 2, H / 2); c.rotate(35); c.setFont('Helvetica-Bold', 64)
    c.drawCentredString(0, 0, 'TESTBELEG'); c.restoreState()
    c.setFillColorRGB(0, 0, 0)
    c.setFont(fb, 13); c.drawString(22 * mm, H - 25 * mm, b['von'])
    c.setFont(b['font'], 9); c.drawString(22 * mm, H - 30 * mm, b['adr'])
    c.setLineWidth(0.6); c.line(22 * mm, H - 33 * mm, W - 22 * mm, H - 33 * mm)
    c.setFont(b['font'], 10.5)
    for i, t in enumerate(b['an']):
        c.drawString(115 * mm, H - 52 * mm - i * 5 * mm, t)
    c.drawString(22 * mm, H - 80 * mm, f"Olten / {b['datum']}" if False else b['datum'])
    c.setFont(fb, 14); c.drawString(22 * mm, H - 92 * mm, b['titel'])
    y = H - 106 * mm
    c.setFont(b['font'], 10)
    for t, v in b['zeilen']:
        if t.isupper() and not v:
            c.setFont(fb, 10); c.drawString(22 * mm, y, t); c.setFont(b['font'], 10)
        else:
            fs = 10
            while fs > 6.5 and c.stringWidth(t, b['font'], fs) + c.stringWidth(str(v), b['font'], fs) > W - 50 * mm:
                fs -= 0.5
            c.setFont(b['font'], fs)
            c.drawString(22 * mm, y, t); c.drawRightString(W - 22 * mm, y, str(v)); c.setFont(b['font'], 10)
        y -= 6.2 * mm
    if b['total']:
        c.line(110 * mm, y + 3.5 * mm, W - 22 * mm, y + 3.5 * mm)
        c.setFont(fb, 10.5); c.drawString(22 * mm, y - 1.5 * mm, b['total'][0]); c.drawRightString(W - 22 * mm, y - 1.5 * mm, 'CHF ' + b['total'][1])
    c.setFont('Helvetica', 7); c.setFillColorRGB(0.45, 0.45, 0.45)
    c.drawString(22 * mm, 12 * mm, f'TESTBELEG – fiktive Daten, kein Originaldokument. {fall}.')
    c.showPage()




def render(B, out_pdf, out_md, fall, stem=None):
    if stem:                                    # lokale Ersetzungen (cases/local/<stem>.json), siehe DATENSCHUTZ.md
        import os, sys
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        sys.path.insert(0, root)
        from hwste.local_data import load, replace_all
        pairs = load(root, stem).get('ersetzen', [])
        B[:] = [replace_all(b, pairs) for b in B]
    c = canvas.Canvas(out_pdf, pagesize=A4)
    c.setTitle('Testbelege ' + fall)
    for i, b in enumerate(B, 1):
        draw(c, b, i, fall)
    c.save()
    rows = ['| Nr. | Beleg | Aussteller | Person | Betrag | gehört zu |', '|---:|---|---|---|---:|---|']
    for i, b in enumerate(B, 1):
        rows.append(f"| {i} | {b['titel']} | {b['von']} | {b['an'][0]} | {b['total'][1] if b['total'] else ''} | {b['ziel']} |")
    open(out_md, 'w').write('\n'.join(rows) + '\n')
    return len(B)
