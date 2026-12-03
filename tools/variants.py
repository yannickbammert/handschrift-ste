"""Zeigt Varianten eines Wortes/Zeichens zum Nachziehen ("reroll").

    python tools/variants.py cases/beispiel_2025_ledig.json out/varianten.png "Hofer|adr0/0.0|T" "a|wv4/bez/9|C"

Format je Eintrag: TEXT|SCHLÜSSEL|ART[|HAND]   ART: T = Text in Feldern/Zeilen, C = Zeichen in Kammfeld,
N = einzelne Ziffer in einer Textzeile (z. B. Datum «01.01.2026», Schlüssel <wort-schlüssel>:<stelle>);
HAND = Name der Hand bei Fällen mit mehreren Händen ("hands"), sonst weglassen
Den Schlüssel liefert keys_<seite>.png (rote Beschriftung). Gewählte Nummer n in die Falldatei:
    "reroll": {"adr0/0.0": n}
Optional: VON=0 ANZAHL=8 als Umgebungsvariablen.
"""
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from hwste.hand import Hand
from hwste.writer import Writer

case = json.load(open(sys.argv[1], encoding='utf-8'))
hands = case.get('hands') or {'_': case.get('hand', {})}
default = case.get('default_hand', next(iter(hands)))
hand = Hand(os.path.join(ROOT, case.get('model_dir', 'model')))
items = [a.split('|') for a in sys.argv[3:]]
N0, N = int(os.environ.get('VON', 0)), int(os.environ.get('ANZAHL', 8))
S = 16                                    # px per mm in the preview
img = Image.new('L', (2200, 80 * len(items) + 20), 255)
d = ImageDraw.Draw(img)
writers = {}
for r, it in enumerate(items):
    text, key, kind = it[:3]
    hn = it[3] if len(it) > 3 else default
    h = hands[hn]
    style, seeds = h.get('style', 0), h.get('seeds', (21, 22, 23))
    d.text((4, 40 + 80 * r), key[:22], fill=110)
    x0 = 190
    if (hn, kind) not in writers:
        writers[(hn, kind)] = (Writer(hand, style=style, bias=1.0, cap_mm=h.get('text_cap_mm', 2.75), seed=seeds[0], reroll={})
                               if kind in ('T', 'N') else
                               Writer(hand, style=style, bias=1.8, cap_mm=h.get('comb_cap_mm', 3.1), seed=seeds[1], reroll={}))
    wr = writers[(hn, kind)]
    for j in range(N0, N0 + N):
        wr.reroll[key] = j
        if kind == 'T':
            st, w = wr.token(text, key=key)
        elif kind == 'N':
            st, w = wr.glyph(text, key)
        else:
            st, w = wr.glyph(text, key)
        for s in st:
            d.line([tuple(p) for p in (s * S + [x0, 58 + 80 * r])], fill=0, width=2, joint='curve')
        d.text((x0, 8 + 80 * r), str(j), fill=150)
        x0 = int(x0 + max(w * S, 40) + 45)
img.save(sys.argv[2])
print('gespeichert:', sys.argv[2])
