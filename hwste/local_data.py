"""Lokale Falldaten, die nie ins Repository gehören (siehe DATENSCHUTZ.md).

cases/local/<fall>.json  (Ordner ist in .gitignore)
{
  "ersetzen": [["Wyss Markus", "Muster Hans"], ["99000201", "12345678"], ...],   # Text-Ersetzungen, der Reihe nach
  "reroll": {"131/0#0F1/0.0": 1},                                                # Nachzieh-Werte für die echten Wörter
  "overlay_pdf": {"110": "cases/local/<fall>_ABN.pdf"},                          # z. B. NEST-ABN (A3 quer)
  "output_name": "STE2026_Muster"                                               # optional
}
Die Beispielfälle im Repository enthalten nur fiktive Personen. Für einen Test mit einer Person aus der
Testumgebung (Name, Adresse, PersID, AHV-Nr. aus der ABN) werden die fiktiven Werte beim Lauf lokal ersetzt.
"""
import json, os


def local_path(root, stem):
    return os.path.join(root, 'cases', 'local', stem + '.json')


def load(root, stem):
    p = local_path(root, stem)
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}


def replace_all(obj, pairs):
    """Text-Ersetzungen rekursiv auf alle Zeichenketten (Schlüssel 'key' und Operationsnamen bleiben unberührt)."""
    if not pairs:
        return obj
    if isinstance(obj, str):
        for a, b in pairs:
            obj = obj.replace(a, b)
        return obj
    if isinstance(obj, list):
        return [replace_all(x, pairs) for x in obj]
    if isinstance(obj, tuple):
        return tuple(replace_all(x, pairs) for x in obj)
    if isinstance(obj, dict):
        return {k: (v if k in ('key', 'op') else replace_all(v, pairs)) for k, v in obj.items()}
    return obj


def apply_to_case(case, loc):
    """Lokale Daten auf eine Falldatei anwenden (fill_case.py)."""
    if not loc:
        return case
    case['pages'] = replace_all(case['pages'], loc.get('ersetzen', []))
    case['reroll'] = {**case.get('reroll', {}), **loc.get('reroll', {})}
    for f in case.get('forms', []):
        if f['id'] in loc.get('overlay_pdf', {}):
            f['overlay_pdf'] = loc['overlay_pdf'][f['id']]
    if loc.get('output_name'):
        case['output_name'] = loc['output_name']
    return case
