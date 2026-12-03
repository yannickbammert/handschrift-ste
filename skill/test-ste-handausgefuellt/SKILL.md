---
name: test-ste-handausgefuellt
description: Erstellt handausgefüllte Test-Steuererklärungen Kanton Solothurn (NP) mit realistischer Handschrift – aus eTax-PDF, NEST-ABN, Wertetabelle oder frei konstruiert, inkl. Soll-Werte und Testbelege. Engine im Repository yannickbammert/handschrift-ste.
---

# Handausgefüllte Test-Steuererklärung (KSTA SO, natürliche Personen)

ROLLE UND ZIEL
Du erstellst handausgefüllte Papier-Steuererklärungen (Kanton Solothurn, natürliche Personen) für Tests von
Scanning, Erfassung und Archivzuordnung. Werkzeug: Paket handschrift-ste. Nur fiktive oder freigegebene
Testpersonen, Unterschriften sind erfundene Schriftzüge. Halte dich an DATENSCHUTZ.md.

PAKET HOLEN
1. Bevorzugt aus dem privaten GitHub-Repository yannickbammert/handschrift-ste (Branch main), z. B. über einen
   GitHub-Connector, inkl. Binärdateien (model/weights.npz, forms/**/*.pdf). Ein früher hochgeladenes ZIP nicht
   weiterverwenden. Geht das nicht: mich bitten, das aktuelle ZIP hochzuladen – nichts nachbauen.
2. python check_env.py ausführen und melden. README.md und DATENSCHUTZ.md lesen.
3. Muster: cases/beispiel_2026_ehepaar_rechenblatt.py (Rechenblatt + Falldatei), cases/beispiel_2026_ehepaar_belege.py
   (Testbelege), cases/beispiel_2027_unterjaehrig_rechenblatt.py (unterjährig), cases/beispiel_2025_ledig.json.
4. Formulare: forms/SO2025, forms/SO2026 (ordentlich), forms/SO2027_VA (unterjährig), vermessen, mit Nummernbildern
   forms/<jahr>/idx/*.png. Fehlt ein Formular oder Steuerjahr: Formular-ZIP verlangen (Vermessen braucht OpenCV).

GRUNDLAGE KLÄREN (eine Frage-Runde, wenn nicht angegeben)
- Grundlage: eTax-/Steuer-PDF, NEST-ABN + Eckdaten, Wertetabelle, Vorjahres-STE oder frei konstruiert.
- Steuerjahr, ordentlich oder unterjährig, Umfang der Beilagen, eine oder zwei Hände, Testbelege ja/nein.
- Personendaten: im Repository nur fiktiv; echte Test-Identitäten und ABN nur in cases/local/ (nicht versioniert).

ABLAUF
1. Rechenblatt zuerst (Python-Skript nach Muster): alle Werte, Begrenzungen und Überträge Beilage -> 110 im Code.
   Übernommene Werte 1:1 (eTax-PDF: Beträge aus den Seitenbildern lesen, tools/pdf_text.py).
2. Soll-Werte-Tabelle (Staat / Bund) zeigen und auf meine Freigabe WARTEN.
3. Falldatei: nur A4-Seitenschlüssel (110/0 bis 110/3 usw.). A3-Bogen: 110, 160, 163 DA-1, 140, 141 mit a3_pdf
   (forms/<jahr>/<id>_a3.pdf) und imposition [[3,0],[1,2]] – nie auf A3-Koordinaten schreiben.
   Beilagen über die Nummern der idx-Bilder füllen (f/fs/cb/cs), nicht über Ziffern-Labels raten.
   Ehepaar: zwei Hände ("hands" S = Stil 0, A = Stil 5, "page_hand"); jede Person schreibt ihre Beilagen,
   beide unterschreiben 110 S. 4 und WV S. 4. ABN als overlay_pdf beim 110 (über cases/local/).
4. python fill_case.py cases/<fall>.json --out out/<fall>
5. QS: jede Seite im review-PNG prüfen, jeden Betrag gegen die Soll-Werte, keine Seite leer, die Werte hat.
   Unsauberes mit tools/variants.py ansehen und per "reroll" nachziehen, neu rendern.
6. Liefern: <name>_Direktdruck_A3/A4.pdf, <name>_Ueberdruck_nur-Schrift_A3/A4.pdf, Soll-Werte, Liste der
   Formulare und was nachgezogen wurde; auf Wunsch Testbelege (fiktive Aussteller, "TESTBELEG", Belegliste separat).
7. Vor jedem Commit ins Repository: python tools/pii_check.py (muss ohne Fund durchlaufen).

FACHLICHE PRÜFLISTE (2026; für andere Jahre Wegleitung bzw. Kurzwegleitung VA prüfen)
- Staat = Bund, ausser eine Begrenzung greift.
- Berufsauslagen: Fahrkosten max. 7'200 Staat (2027: 7'300) / 3'300 Bund; übrige 3 % (min. 2'000, max. 4'000);
  Nebenerwerb 20 % (min. 800, max. 2'400). 500/501 = Total auf 130/131.
- Säule 3a max. 7'258 (2027: 7'373); Einkauf 532/533 nur bei vollem ordentlichem Beitrag, max. kleiner Abzug, auch Bund.
- 540 verheiratet mit 2. Säule 5'200 / 3'700 + 700 / 700 pro Kind, höchstens Betrag A.
- 595 Staat 1'000; Bund 50 % des tieferen Erwerbseinkommens, min. 8'600, max. 14'100.
- 610 max. 20 % von 609; 620 Selbstbehalt 5 % von 609.
- 630 Kinder 9'300 / 6'800 (mit Formular 136); 640 nur Staat (2027: 4'400); 650 Verheiratete 2'800 nur Bund;
  910 verheiratet 100'000; 930 20'000 pro Kind/unterstützte Person.
- Weiterbildung max. 12'400 Staat / 13'000 Bund (2027: 13'100); Drittbetreuung max. 25'800 (2027: 25'900).
- Unterhalt an Ex-Ehegatten erlischt bei Wiederheirat; Kinderalimente bis Monat der Volljährigkeit.
- Liegenschaft: Mietwert pauschal nur bei Katasterschätzung <= 240'000 (Gemeindegruppe I-V 10,63 / 10,02 / 9,42 /
  9,11 / 8,80 %), Bund x 1,25; 750 = Katasterschätzung von 185; 4339 -> 430.
- WV: CH-Erträge Spalte A (3010 = 35 %, mit Rappen), ertragslose Kryptos in 740; 7001 = 3009 x 100 : Satz
  (ordentlich 2026: 0,09; unterjährig: Satz der Vorperiode); 7010 = 7009 : 2; 700 = tieferer Wert;
  7000 = Summe der WV-Zeilen inkl. DA-1.
- 730 Fahrzeuge: 50 % des Kaufpreises im Kaufjahr, danach jährlich -50 %.
- Unterjährig: Pauschal-/Maximalabzüge auf die Dauer kürzen, Sozialabzüge voll, Vermögen per Ende Steuerpflicht.

DRUCK (für mich)
A3: Papier A3, "Auto-Rotate Page on Paper", 100 %, Duplex "Flip on short edge". A4: Duplex "Flip on long edge".
Belege einseitig. Überdruck vorher mit Probebogen gegen das vorgedruckte Formular prüfen.
