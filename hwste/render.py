"""Outputs, grouped by paper size (one file per size and kind):
  <name>_Direktdruck_A3.pdf / _A4.pdf          form + handwriting
  <name>_Ueberdruck_nur-Schrift_A3.pdf / _A4.pdf  handwriting only, positions = trimmed pre-printed sheet
A3 forms (110 main form, 160 WV) are folded sheets: outside [p4 | p1], inside [p2 | p3] (checked against the
Abraxas A3 files: identical to the A4 pages, offset 0). Duplex: A3 landscape = flip on SHORT edge,
A4 portrait = flip on LONG edge. Single-page A4 forms get a blank back so the next form starts on a new sheet.
Also review PNGs per A4 page (form + ink) and keys_*.png with reroll keys.
Degrades gracefully if libraries are missing (raster PDFs via Pillow)."""
import io, os, shutil, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from .writer import ink_alpha

SIZES_MM = {'A4': (210.0, 297.0), 'A3': (420.0, 297.0)}
PT = 72 / 25.4


def have(mod):
    try:
        __import__(mod)
        return True
    except ImportError:
        return False


def render_form_png(pdf, page, dpi=300):
    """form page as RGB PIL image, or None if no PDF renderer is available"""
    if have('pypdfium2'):
        import pypdfium2 as pdfium
        return pdfium.PdfDocument(pdf)[page].render(scale=dpi / 72).to_pil().convert('RGB')
    if shutil.which('pdftoppm'):
        out = subprocess.run(['pdftoppm', '-r', str(dpi), '-f', str(page + 1), '-l', str(page + 1), '-png', pdf],
                             capture_output=True, check=True).stdout
        return Image.open(io.BytesIO(out)).convert('RGB')
    return None


def ink_rgba(alpha, ink):
    rgba = np.zeros(alpha.shape + (4,), np.uint8)
    rgba[..., :3] = ink
    rgba[..., 3] = np.round(alpha * 255).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')


def build_sheets(forms, rel=lambda p: p, duplex=True):
    """forms: case['forms'] entries {id, pdf, pages, [a3_pdf, imposition]} ->
    list of sheets {size, base: (pdf, page) | None, slots: [(page_key, x_offset_mm)]}"""
    sheets = []
    for f in forms:
        if f.get('a3_pdf'):
            imp = f.get('imposition', [[3, 0], [1, 2]])           # outside: p4|p1, inside: p2|p3
            for si, pair in enumerate(imp):
                sheets.append(dict(size='A3', base=(rel(f['a3_pdf']), si),
                                   slots=[(f"{f['id']}/{p}", 210.0 * j) for j, p in enumerate(pair)]))
                if si == 0 and f.get('overlay_pdf'):      # e.g. NEST ABN personalisation (A3 outside sheet)
                    if os.path.exists(rel(f['overlay_pdf'])):
                        sheets[-1]['overlay'] = (rel(f['overlay_pdf']), 0)
                    else:
                        print(f"  HINWEIS: overlay_pdf {f['overlay_pdf']} fehlt -> Direktdruck ohne ABN")
        else:
            for pg in range(f['pages']):
                sheets.append(dict(size='A4', base=(rel(f['pdf']), pg), slots=[(f"{f['id']}/{pg}", 0.0)]))
            if duplex and f['pages'] % 2 == 1:
                sheets.append(dict(size='A4', base=None, slots=[]))                       # blank back side
    return sheets


def _review(pages, strokes, keys, out_dir, ink, dpi):
    for k, pdf, pg in pages:
        img = ink_rgba(ink_alpha(strokes.get(k, []), *SIZES_MM['A4'], dpi=dpi, seed=sum(map(ord, k))), ink)
        form = render_form_png(pdf, pg, 300)
        base_img = form if form is not None else Image.new('RGB', (2480, 3508), 'white')
        ov = img.resize(base_img.size, Image.LANCZOS)
        rev = base_img.copy(); rev.paste(ov, mask=ov.split()[3])
        rev.save(os.path.join(out_dir, f'review_{k.replace("/", "-")}.png'))
        if keys.get(k):
            kv = rev.copy(); d = ImageDraw.Draw(kv)
            try:
                font = ImageFont.load_default(size=24)
            except TypeError:
                font = ImageFont.load_default()
            s = 300 / 25.4
            for key, x0, y0, x1, y1 in keys[k]:
                d.rectangle([x0 * s, y0 * s, x1 * s, y1 * s], outline=(220, 0, 0), width=2)
                d.text((x0 * s, y0 * s - 26), key, fill=(220, 0, 0), font=font)
            kv.save(os.path.join(out_dir, f'keys_{k.replace("/", "-")}.png'))
        print(f'  {k}: {len(strokes.get(k, []))} Striche')


def write_outputs(pages, strokes, keys, out_dir, name, ink=(28, 48, 128), dpi=400, review=True, sheets=None):
    """pages: list of (page_key, form_pdf, page_index) for review images; sheets: from build_sheets()
    (if None: every page is its own A4 sheet). Returns list of written PDF paths."""
    os.makedirs(out_dir, exist_ok=True)
    if review:
        _review(pages, strokes, keys, out_dir, ink, dpi)
    if sheets is None:
        sheets = [dict(size='A4', base=(pdf, pg), slots=[(k, 0.0)]) for k, pdf, pg in pages]
    vector = have('pypdf') and have('reportlab')
    written = []
    for size in ('A3', 'A4'):
        group = [s for s in sheets if s['size'] == size]
        if not group:
            continue
        wmm, hmm = SIZES_MM[size]
        full_path = os.path.join(out_dir, f'{name}_Direktdruck_{size}.pdf')
        ink_path = os.path.join(out_dir, f'{name}_Ueberdruck_nur-Schrift_{size}.pdf')
        if vector:
            import pypdf
            from reportlab.pdfgen import canvas
            from reportlab.lib.utils import ImageReader
            full, ink_only, readers = pypdf.PdfWriter(), pypdf.PdfWriter(), {}
        else:
            full_imgs, ink_imgs, full_ok = [], [], True
        for sh in group:
            st = [s for k, _ in sh['slots'] for s in strokes.get(k, [])]
            a = np.zeros((round(hmm / 25.4 * dpi), round(wmm / 25.4 * dpi)), np.float32)
            for k, dx in sh['slots']:                       # each A4 half rendered on its own (less memory)
                if strokes.get(k):
                    sub = ink_alpha(strokes[k], *SIZES_MM['A4'], dpi=dpi, seed=sum(map(ord, k)))
                    x0 = round(dx / 25.4 * dpi)
                    w = min(sub.shape[1], a.shape[1] - x0)
                    a[:sub.shape[0], x0:x0 + w] = np.maximum(a[:sub.shape[0], x0:x0 + w], sub[:, :w])
            img = ink_rgba(a, ink)
            if vector:
                buf = io.BytesIO()
                c = canvas.Canvas(buf, pagesize=(wmm * PT, hmm * PT))
                if st:
                    c.drawImage(ImageReader(img), 0, 0, width=wmm * PT, height=hmm * PT, mask='auto')
                c.showPage(); c.save()
                ink_only.add_page(pypdf.PdfReader(io.BytesIO(buf.getvalue())).pages[0])
                if sh['base']:
                    pdf, pg = sh['base']
                    readers.setdefault(pdf, pypdf.PdfReader(pdf))
                    base = full.add_page(readers[pdf].pages[pg])
                    if sh.get('overlay'):                 # Direktdruck only; the Überdruck stays handwriting-only
                        opdf, opg = sh['overlay']
                        readers.setdefault(opdf, pypdf.PdfReader(opdf))
                        base.merge_page(readers[opdf].pages[opg])
                else:
                    base = full.add_blank_page(width=wmm * PT, height=hmm * PT)
                base.merge_page(pypdf.PdfReader(io.BytesIO(buf.getvalue())).pages[0])
            else:
                px = (round(wmm / 25.4 * 300), round(hmm / 25.4 * 300))
                im300 = img.resize(px, Image.LANCZOS)
                white = Image.new('RGB', px, 'white'); white.paste(im300, mask=im300.split()[3])
                ink_imgs.append(white)
                form = render_form_png(*sh['base'], 300) if sh['base'] else Image.new('RGB', px, 'white')
                if form is None:
                    full_ok = False
                else:
                    form = form.resize(px)
                    if sh.get('overlay'):
                        ov = render_form_png(*sh['overlay'], 300)
                        if ov is not None:
                            form = Image.fromarray(np.minimum(np.asarray(form), np.asarray(ov.resize(px).convert('RGB'))))
                    form.paste(im300, mask=im300.split()[3]); full_imgs.append(form)
        if vector:
            for w, p in ((full, full_path), (ink_only, ink_path)):
                # no compress_identical_objects(): if it fails half-way (LimitReachedError on A3 sheets) the PDF
                # is left with dangling references (missing fonts in viewers) -> write the plain file
                with open(p, 'wb') as fh:
                    w.write(fh)
            written += [full_path, ink_path]
        else:
            ink_imgs[0].save(ink_path, 'PDF', resolution=300, save_all=True, append_images=ink_imgs[1:])
            written.append(ink_path)
            if full_ok:
                full_imgs[0].save(full_path, 'PDF', resolution=300, save_all=True, append_images=full_imgs[1:])
                written.append(full_path)
            else:
                print(f'  HINWEIS ({size}): kein PDF-Renderer -> Direktdruck nicht erzeugt. Ersatz: leeres Formular '
                      'drucken, Blatt wieder einlegen und das Überdruck-PDF darüber drucken.')
        print(f'  {size}: {len(group)} Seiten')
    return written
