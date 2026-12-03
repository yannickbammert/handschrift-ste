# Handschrift-STE – handausgefüllte Test-Steuererklärungen

Werkzeug, um Papier-Steuererklärungen (Kanton Solothurn, natürliche Personen) **realistisch von Hand ausgefüllt** zu
erzeugen – für Tests von Scanning, Erfassung und Archivzuordnung. Die Schrift ist **kein Font**: Ein neuronales
Handschriftmodell (Graves-RNN, trainiert auf echten Stift-Aufzeichnungen) erzeugt Federstriche Punkt für Punkt, darüber
liegt eine Kugelschreiber-Simulation.

Ergebnis pro Fall (je Papierformat eine Datei):
1. **Direktdruck** `…_Direktdruck_A3.pdf` / `…_A4.pdf`: Formular + Handschrift (bei Bedarf mit NEST-ABN).
2. **Überdruck** `…_Ueberdruck_nur-Schrift_A3.pdf` / `…_A4.pdf`: nur die Handschrift, passgenau für vorgedruckte Formulare.
3. **Kontrollbilder** pro A4-Seite: `review_<seite>.png` und `keys_<seite>.png` (mit Schlüsseln zum Nachziehen).
4. Optional **Testbelege** (eine A4-Seite pro Beleg, fiktive Aussteller) und eine **Soll-Werte-Liste**.

Das Werkzeug ist unabhängig von einem bestimmten KI-Assistenten nutzbar: von Hand, mit Claude, Grok oder einem anderen
Assistenten mit Python-Umgebung. Anleitung für Assistenten: [`ANLEITUNG_KI.md`](ANLEITUNG_KI.md), als Skill:
[`skill/test-ste-handausgefuellt/SKILL.md`](skill/test-ste-handausgefuellt/SKILL.md).
**Datenschutz:** nur fiktive Personen im Repository – siehe [`DATENSCHUTZ.md`](DATENSCHUTZ.md).

---

## 1. Inhalt

```
README.md                 dieses Protokoll
ANLEITUNG_KI.md           Auftragstext für KI-Assistenten (zum Einfügen)
DATENSCHUTZ.md            Regeln für Personendaten, lokale Falldaten, Prüfung
skill/                    Skill «test-ste-handausgefuellt» (Agent-Skills-Format, z. B. Claude, Grok)
check_env.py              prüft die Python-Umgebung
fill_case.py              füllt einen Fall aus (Hauptprogramm)
analyse_forms.py          vermisst neue Formulare -> geom.json
hwste/                    Engine (hand, writer, digitcheck, ops, render, geom, local_data)
model/                    Modellgewichte, Stilproben, Ziffern-Referenzen (Stil 0 und 5)
forms/SO2025/             110, 160, 130, 137, 190 (+ A3-Bogen 110/160)
forms/SO2026/             alle Formulare 2026 (ordentlich) + A3-Bogen 110, 160, 163, 140, 141 + idx/
forms/SO2027_VA/          Formulare 2027 unterjährig (VA) + A3-Bogen 110, 160, 163 + idx/
cases/beispiel_2025_ledig.json             Beispiel 1: ledig, eine Hand, label-basierte Operationen
cases/beispiel_2026_ehepaar_*              Beispiel 2: Ehepaar «maximal», alle Beilagen, zwei Hände (Rechenblatt, Belege)
cases/beispiel_2027_unterjaehrig_*         Beispiel 3: Wegzug ins Ausland per 30.09., VA-Formulare, pro rata
cases/local/              NICHT versioniert: echte Test-Identitäten und ABN (DATENSCHUTZ.md)
tools/                    variants (Nachziehen), make_a3 (A3-Bogen), annot_idx (Nummernbilder), pdf_text,
                          belege_lib (Testbelege), pii_check (Datenschutz-Prüfung)
.githooks/pre-commit      blockiert Commits mit Personendaten
```

## 2. Schnellstart

```bash
python check_env.py
python fill_case.py cases/beispiel_2025_ledig.json --out out/beispiel_2025_ledig
git config core.hooksPath .githooks        # einmalig: Datenschutz-Prüfung vor jedem Commit
```
Laufzeit ca. 3–5 Minuten für 13 Seiten, ca. 15–20 Minuten für 36 Seiten (CPU). Wiederholungsläufe nach einem
`reroll` dank Zwischenspeicher in 1–2 Minuten. Pflicht sind nur `numpy` und `Pillow` (Ersatzwege: Abschnitt 9).

---

## 3. Vorgehen für einen neuen Fall

### Schritt 1 – Grundlage klären
Jede Grundlage ist möglich; entscheidend ist eine vollständige Wertetabelle (Formular, Ziffer, Staat/Bund):

| Grundlage | Vorgehen |
|---|---|
| eTax- oder andere Steuer-PDF | Werte übernehmen. **Achtung:** In eTax-PDFs sind Beträge nicht als Text lesbar (`(cid:…)`): `tools/pdf_text.py <pdf> seiten/` erzeugt Seitenbilder, Beträge daraus ablesen und Totale nachrechnen. |
| NEST-ABN + eigene Eckdaten | ABN liefert Personalisierung (PersID, AHV-Nr., Adresse); Werte konstruieren. |
| frei konstruiert («maximal», Sonderfall) | Werte nach Wegleitung des Steuerjahres konstruieren. |
| Excel-/Wertetabelle, Vorjahres-STE, NEST-Fachdatenexport | Werte übernehmen, fehlende Totale berechnen. |

Ausserdem klären: Steuerjahr und Formularart (ordentlich / unterjährig), Umfang der Beilagen, eine oder zwei Hände,
Belege ja/nein. Personendaten: siehe DATENSCHUTZ.md.

### Schritt 2 – Rechenblatt (Pflicht bei konstruierten Werten)
Python-Skript nach Muster `cases/beispiel_2026_ehepaar_rechenblatt.py`: alle Werte, Begrenzungen und Überträge
(Beilage → Hauptformular) im Code rechnen, nie von Hand. Das Skript schreibt die Falldatei und die Soll-Werte-Liste.
**Soll-Werte zeigen und freigeben lassen, bevor gerendert wird.** Bei übernommenen Werten genügt eine geprüfte Wertetabelle.

### Schritt 3 – Formulare bestimmen
- Vermessen im Repository: SO2025 (Auswahl), SO2026 ordentlich (alle gängigen), SO2027 unterjährig (VA).
- **A3-Bogen** (gefalzt, aussen `[S. 4 | S. 1]`, innen `[S. 2 | S. 3]`): 110, 160, 163 DA-1, 140, 141.
  Abraxas-Dateien aus dem Formular-ZIP gibt es nur für 110 und 160; die übrigen mit `tools/make_a3.py` aus den
  A4-Print-Seiten erzeugen (an 160 geprüft: identisch mit Abraxas). Alle anderen Beilagen sind A4.
- Neues Formular oder Steuerjahr: Abschnitt 7. **Immer alle Seiten eines Formulars aufnehmen**, auch leere Rückseiten.

### Schritt 4 – Falldatei
- Nur **A4-Seitenschlüssel** (`110/0` … `110/3`); A3-Bogen setzt das Programm aus `a3_pdf` + `imposition` zusammen.
  Nie auf A3-Koordinaten schreiben.
- Felder, Kammzeilen und Checkboxen über die Nummern in `forms/<jahr>/idx/<formular>_<seite>.png` (Operationen
  `f`/`fs`/`cb`/`cs`) oder über Labels (`field`, `check`, `amounts`). Abschnitt 5.

### Schritt 5 – Lauf
`python fill_case.py cases/<fall>.json --out out/<fall>` (Teil-Lauf: `--only 110/0,137/0`; `160/2` braucht `160/1`).
Liegt `cases/local/<fall>.json` vor, werden die fiktiven Personendaten beim Lauf durch die lokalen ersetzt.

### Schritt 6 – Qualitätskontrolle (jede Seite)
Alle `review_*.png` ansehen, Ausschnitte vergrössern (300 dpi, Ziffern ca. 40 px).
- [ ] Jeder Betrag stimmt mit den Soll-Werten, richtige Ziffer, richtige Spalte (Staat links, Bund rechts).
- [ ] Totale und Überträge stimmen (z. B. 599, 609 = 600 − 605, 799, 990; Beilagen-Totale = Ziffer auf 110).
- [ ] Keine Seite leer, die Werte hat; keine Werte, wo nichts hingehört.
- [ ] Lesbarkeit: 5 nicht wie 3, 8 nicht wie «e», 1 nicht wie 7; E/G nicht wie C, A nicht wie «t», U nicht wie «(J».
- [ ] Nichts ragt über Kästchen oder überdeckt Vordruck-Text (auch nicht die ABN).

### Schritt 7 – Nachziehen (reroll)
1. In `keys_<seite>.png` den Schlüssel ablesen, z. B. `adr0/0.0`, `140/0#0F7/0.0` (Feld), `163/1#0R3.3/5` (Kammfeld).
2. Varianten: `python tools/variants.py cases/<fall>.json out/var.png "Hofer|adr0/0.0|T" "a|wv4/bez/9|C"`
   (T = Text, C = Zeichen im Kammfeld, N = Ziffer in Textzeile mit Schlüssel `<wort>:<stelle>`; 4. Teil = Hand).
3. Beste Variante n in `reroll` eintragen (`{"adr0/0.0": n}`) – bei echten Test-Identitäten in `cases/local/<fall>.json`.
4. Neu laufen lassen; alles andere bleibt identisch (fester Zufallsstart pro Wort).

### Schritt 8 – Belege (optional)
Nach Muster `cases/beispiel_2026_ehepaar_belege.py` mit `tools/belege_lib.py`: ein Beleg pro Ziffer/Position, Beträge
aus dem Rechenblatt, fiktive Aussteller, jede Seite «TESTBELEG». Die Belegliste (Zuordnung) separat, nicht auf die Belege.

### Schritt 9 – Druck
- **A3**: Papier A3, «Auto-Rotate Page on Paper» an, Skalierung keine (100 %), Duplex «Flip on short edge». Vorschau
  hochkant gedreht ist richtig.
- **A4**: Duplex «Flip on long edge». Einseitige Formulare erhalten eine leere Rückseite (`"duplex": false` schaltet ab).
- **Überdruck**: immer 100 %. Zuerst einen Probebogen auf Leerpapier gegen ein vorgedrucktes Formular halten.
- Belege einseitig.

---

## 4. Fachliche Regeln

1. Übernommene Werte **1:1**, auch leere Ziffern und Nullen. Konstruierte Werte nur aus dem Rechenblatt.
2. **Kammfelder**: Beträge ohne Tausendertrennzeichen, rechtsbündig; Text linksbündig; CHF ohne Rappen (ausser 3010).
3. **Linienfelder** (hellgrün ohne Kästchen): Beträge mit Apostroph, z. B. `9'000`.
4. Felder, die es nur elektronisch gibt (z. B. «Konf.» in eTax, Spalte «Art» im WV), werden weggelassen.
5. **WV-Bezeichnung**: nur 26 Kästchen, Namen kürzen.
6. **Adresse**: ohne ABN von Hand ins Adressfeld (110 S. 1, WV S. 1); mit ABN nur im WV.
7. **Ort und Datum** auf allen Formularen mit Unterschriftszeile; **Unterschrift** = erfundener Schriftzug (Initiale +
   Nachname), nie eine echte Unterschrift nachbilden.
8. **Ehepaar**: jede Person schreibt ihre eigenen Beilagen (zweite Hand), beide unterschreiben 110 S. 4 und WV S. 4.
9. **Unterjährig**: Pauschal- und Maximalabzüge auf die Dauer kürzen, Sozialabzüge voll (Umrechnung durch die
   Veranlagung), Vermögen per Ende Steuerpflicht, Kapitalisierungssatz Ertragswert = Satz der Vorperiode.
10. Steuerliche Parameter immer aus der Wegleitung des Steuerjahres (bzw. Kurzwegleitung VA); die Prüfliste im Skill
    enthält die Werte 2026/2027.

---

## 5. Falldatei (JSON)

```json
{
  "name": "Beschreibung",
  "output_name": "STE2026_Beispiel",
  "geometry": "forms/SO2026/geom.json",
  "hand": {"style": 0, "seeds": [21, 22, 23], "text_cap_mm": 2.75, "comb_cap_mm": 3.1, "small_cap_mm": 2.6},
  "ink_rgb": [28, 48, 128],
  "duplex": true,
  "forms": [{"id": "110", "pdf": "forms/SO2026/110.pdf", "pages": 4,
             "a3_pdf": "forms/SO2026/110_a3.pdf", "imposition": [[3, 0], [1, 2]]},
            {"id": "130", "pdf": "forms/SO2026/130.pdf", "pages": 2}],
  "reroll": {},
  "pages": {"110/0": [ {Operation}, ... ], "110/1": [...]}
}
```
- Seitenschlüssel `<formular>/<seitenindex ab 0>`; ausgefüllt wird immer pro A4-Seite.
- `a3_pdf` + `imposition`: Ausgabe als A3-Bogen (Standard aussen 4|1, innen 2|3).
- `overlay_pdf` (A3 quer, z. B. NEST-ABN): wird im Direktdruck auf die Aussenseite gelegt, nicht im Überdruck.
  Echte ABN nur über `cases/local/` (DATENSCHUTZ.md).
- **Zwei Hände**: `hands` (`{"S": {"style": 0, …}, "A": {"style": 5, …}}`), `default_hand`, `page_hand`
  (`{"131": "A"}`); einzelne Operationen mit `"hand": "A"`. Geprüfte Ziffern-Referenzen: Stil 0 und 5.
- Koordinaten `x_px`, `y_px` = Pixel bei 300 dpi, Ursprung oben links; bei Textzeilen ist `y_px` die Grundlinie.

### Operationen

| op | Parameter | Wirkung |
|---|---|---|
| `amounts` | `values: {"100": 74486}` (+ `col`) oder `{"500": [staat, bund]}` | Beträge in die Kästchen der Ziffer; negativ mit «-» im *-Kästchen |
| `amount` | `z`, `value`, `col` = `main` \| `staat` \| `bund` \| `eff` | ein Betrag |
| `field` | `label`, `text`, `occ`, `max_width_px` | Text ins Feld rechts vom Label |
| `field_left_of_z` | `z`, `text` | Text ins Feld links vom Ziffern-Label |
| `check` | `label`, `occ` | Kreuz links vom Wort |
| `comb_row` | `row` oder `y_px`; `field`, `text`, `align`, `strip_spaces`, `size` | Kammfeld ohne Ziffer |
| `lines` / `text_at` / `at` | Koordinaten, Text(e), `align`, `max_w_mm` | freie Zeilen (Adressblock) |
| `after_word` | `word`, `text`, `dx_px`, `dy_px`, `occ` | Text hinter einem Vordruck-Wort |
| `ort_datum` | `text`, `occ` | über die Linie «Ort und Datum» |
| `signature` | `text`, `person: 1 \| 2`, `seed`, `style` | Unterschrift über «Unterschriften … Person n» |
| `sig_at` | `x_px`, `y_px`, `text`, `seed`, `style` | Unterschrift frei platziert |
| `wv_rows` | `right_page`, `rows: [{code, nennwert, valor, bezeichnung, eroeffnung, verfall, steuerwert, A, B, vvk}]` | Zeilen WV S. 2 + 3 |
| `wv_total` / `wv_line` | `z` bzw. `row`, `column` = `steuerwert` \| `A` \| `B` \| `vvk`, `value` | Totale und Überträge WV S. 3 (25 = DA-1, 28 = VVK) |
| `f` / `fs` | `i` bzw. `items: [[i, text], [i, text, "r"]]` | Eingabefeld nach Nummer F*i* (idx-Bild) |
| `cb` / `xat` | `i` (Nummer B*i*) bzw. `at: [[x, y]]` | Kreuze nach Nummer bzw. Koordinate |
| `cs` | `items: [[zeile, feld, text], [z, f, betrag, "amt"], [z, f, text, "r"], [z, f, w, "amt", [a, b]]]`, `size` | Kammfelder nach Zeile/Feld (idx-Bild `z.f`) |
| `chf_rp` | `z`, `value: "4953.55"` | Betrag mit Rappen (z. B. 3010) |

idx-Bilder: magenta F*n* = Feld, blau *z.f* = Kammfeld, orange B*n* = Checkbox, grün z*nnnn* = erkannte Ziffer.

---

## 6. Technik

- **Modell**: `sjvasquez/handwriting-synthesis`, Gewichte nach numpy exportiert, Inferenz in `hwste/hand.py` (kein TensorFlow).
- **Stil** über Stilprobe; `bias` 1.0 für Text, 1.8 für Ziffern, 0.35 für Unterschriften. Zweite Hand: Stil 5.
- **Ziffern** einzeln erzeugt und gegen Referenzformen geprüft (Chamfer-Distanz, strengere Abstände für 5/3, 1/7, 8/3,
  8/6, 4/9, 0/6); die 8 im Kontext «185»; die 5 braucht einen Deckstrich bzw. bei Stil 5 ein eigenes Fähnchen.
- **Zeichen**: Q/X/Z aus o/x/z abgeleitet, Umlaut-Punkte, `/` und `@` vom Code gezeichnet; nicht unterstützt: `& + % ß € [ ] _`.
- **Checkbox-Kreuze** vom Code gezeichnet. **Zwischenspeicher** `.handcache.pkl` im Ausgabeordner (bleibt auch bei Abbruch).
- **PDF** ohne `compress_identical_objects()` (bricht bei A3 ab und hinterlässt fehlende Schriften).
- **Reproduzierbar**: fester Zufallsstart pro Schlüssel; `reroll` ändert nur das betroffene Wort.

## 7. Neue Formulare / neues Steuerjahr

```bash
python analyse_forms.py --form 110=forms/SO2028/110.pdf --form 160=forms/SO2028/160.pdf --geom forms/SO2028/geom.json
python tools/annot_idx.py forms/SO2028                 # Nummernbilder idx/*.png
python tools/make_a3.py forms/SO2028/163.pdf forms/SO2028/163_a3.pdf
```
- Quelle: Formular-ZIP «Steuerjahr_JJJJ.zip», `NP/ordentlich/Print/` bzw. `NP/unterjährig/Print/` (A4) und `Abraxas/` (A3 110, 160).
- Kontrollbilder `forms/<jahr>/check/` prüfen (nicht versioniert). Braucht OpenCV und pdfplumber.
- Wegleitung des Jahres für die Parameter verwenden; Änderungen gegenüber dem Vorjahr im Rechenblatt kommentieren.

## 8. Formular-Hinweise
- Kapitalisierungssatz Ertragswert (WV 7001): ordentlich = Satz des Steuerjahres, unterjährig = Satz der Vorperiode
  (2025/VA 2026: 0,52; 2026/VA 2027: 0,09).
- ABN 2027 auf dem VA-Formular 110: Datum «Frist» liegt im Feld «Dauer der Steuerpflicht» (Layout der ABN passt zum
  ordentlichen Formular).
- 161 Beiblatt ist 2027 bereits im Print ein A3-Bogen (nicht vermessen).

## 9. Umgebung und Ersatzwege

| fehlt | Folge |
|---|---|
| scipy | numpy-Ersatz für die Glättung, identisches Ergebnis |
| opencv (cv2) | Tinte mit Pillow gerendert (sehr ähnlich); neue Formulare vermessen geht nicht |
| pypdf / reportlab | PDFs als Rasterbilder (300 dpi) |
| pypdfium2 und pdftoppm | keine Formularbilder: kein Direktdruck; Ersatz: Formular drucken, Überdruck darüber |
| pdfplumber | `tools/pdf_text.py` nutzt pypdf; Vermessen geht nicht |

Kein Internet nötig.

## 10. Herkunft und Nutzung
Modellgewichte aus dem öffentlichen GitHub-Projekt `sjvasquez/handwriting-synthesis` (keine ausdrückliche Lizenz).
Nur intern für Testzwecke verwenden. Formulare: Steueramt des Kantons Solothurn.
