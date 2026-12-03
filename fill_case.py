"""Füllt einen Fall aus und erzeugt Direktdruck-PDF, Überdruck-PDF (nur Schrift) und Kontrollbilder.

    python fill_case.py cases/beispiel_2025_ledig.json --out out/beispiel_2025_ledig
    python fill_case.py cases/beispiel_2025_ledig.json --out out/test --only 110/0,110/1     # schneller Teil-Lauf

Liegt cases/local/<fall>.json vor (nicht versioniert), werden die fiktiven Personendaten beim Lauf ersetzt.

Pfade in der Falldatei sind relativ zum Paketordner (dort, wo diese Datei liegt).
"""
import sys, os, json, time, argparse

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from hwste.hand import Hand
from hwste.ops import FormFiller
from hwste.render import write_outputs, build_sheets
from hwste.local_data import load as load_local, apply_to_case as apply_local


def rel(p):
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('case')
    ap.add_argument('--out', default=None)
    ap.add_argument('--only', default='', help='Seiten, z. B. 110/0,137/0 (nur diese rendern)')
    ap.add_argument('--no-review', action='store_true')
    a = ap.parse_args()
    case = json.load(open(a.case, encoding='utf-8'))
    stem = os.path.splitext(os.path.basename(a.case))[0]
    loc = load_local(ROOT, stem)
    if loc:                                                 # echte Test-Identitäten nur lokal (DATENSCHUTZ.md)
        print(f'lokale Falldaten: cases/local/{stem}.json ({len(loc.get("ersetzen", []))} Ersetzungen)')
        apply_local(case, loc)
    out = a.out or os.path.join(ROOT, 'out', os.path.splitext(os.path.basename(a.case))[0])
    only = [p for p in a.only.split(',') if p]
    t0 = time.time()
    geom = json.load(open(rel(case['geometry']), encoding='utf-8'))
    hand = Hand(rel(case.get('model_dir', 'model')))
    os.makedirs(out, exist_ok=True)
    hand.load_memo(os.path.join(out, '.handcache.pkl'))      # re-runs (e.g. after reroll) only generate new words
    # one or more hands: "hand": {...} (single writer) or "hands": {"S": {...}, "A": {...}} + "page_hand" / op "hand"
    hands = case.get('hands') or {'_': case.get('hand', {})}
    default = case.get('default_hand', next(iter(hands)))
    strokes, keys = {}, {}
    fillers = {}
    for name, h in hands.items():
        ff = FormFiller(hand, geom, reroll=case.get('reroll', {}), style=h.get('style', 0),
                        seeds=tuple(h.get('seeds', (21, 22, 23))), text_cap=h.get('text_cap_mm', 2.75),
                        comb_cap=h.get('comb_cap_mm', 3.1), small_cap=h.get('small_cap_mm', 2.6))
        ff.strokes, ff.keys = strokes, keys          # all hands write into the same pages
        fillers[name] = ff
    page_hand = case.get('page_hand', {})
    pages = [(f"{f['id']}/{pg}", rel(f['pdf']), pg) for f in case['forms'] for pg in range(f['pages'])]
    try:
        for k, ops in case['pages'].items():
            if only and k not in only:
                continue
            print('schreibe', k)
            for i, op in enumerate(ops):
                ff = fillers[op.get('hand', page_hand.get(k, page_hand.get(k.split('/')[0], default)))]
                o = dict(op)
                o.setdefault('key', f'{k}#{i}')
                ff.run(k, [o])
    finally:
        hand.save_memo()                                    # keep generated words even if a later page fails
    if only:
        pages = [p for p in pages if p[0] in only]
    name = case.get('output_name', 'STE') + ('_TEIL' if only else '')
    forms = [f for f in case['forms'] if not only or any(p.startswith(f['id'] + '/') for p in only)]
    sheets = None if only else build_sheets(forms, rel, duplex=case.get('duplex', True))
    files = write_outputs(pages, strokes, keys, out, name, ink=tuple(case.get('ink_rgb', (28, 48, 128))),
                          review=not a.no_review, sheets=sheets)
    print(f'fertig in {time.time() - t0:.0f} s')
    for f in files:
        print('  ', f)
    print(f'   Kontrollbilder: {out}/review_*.png, keys_*.png')


if __name__ == '__main__':
    main()
