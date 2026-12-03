# Datenschutz

Gilt für dieses Repository, die erzeugten PDFs und die Arbeit mit KI-Assistenten (Stand 03.12.2026).

## Grundsatz
Testdaten aus einer Testumgebung sind **nicht automatisch anonym**. Testumgebungen enthalten oft Kopien
produktiver Daten oder Testpersonen mit echten AHV-Nummern. Alle Fälle, deren Herkunft nicht sicher fiktiv ist,
werden deshalb wie **Personendaten** behandelt (kantonales Informations- und Datenschutzgesetz InfoDG; für Bundesorgane und Private das DSG).
AHV-Nummern dürfen ausserdem nur von berechtigten Stellen und nur für ihre Aufgaben verwendet werden (Art. 153b ff. AHVG).

## Regeln
1. **Im Repository nur fiktive Personen.** Die Beispielfälle (`cases/beispiel_*`) verwenden erfundene Namen,
   Musteradressen («Musterstrasse», «Musterweg») und Identifikatoren, die keiner realen Person gehören können:
   - PersID im Testbereich `99xxxxxx`
   - AHV-Nr. `756.0000.0xxx.xx` mit **absichtlich falscher Prüfziffer**
   - IBAN nur die offizielle Beispiel-IBAN `CH93 0076 2011 6238 5295 7`
   - Telefon `0xx 000 xx xx`, E-Mail `…@example.com`
   - Aussteller der Testbelege fiktiv («Musterbank», «Hilfswerk Muster» …)
2. **Echte Test-Identitäten nur lokal**: Name, Adresse, PersID, AHV-Nr., IBAN einer Person aus der Testumgebung und
   die **NEST-ABN** (enthält eTax-Code und Barcodes) gehören in `cases/local/` – dieser Ordner ist in `.gitignore`.
   `cases/local/<fall>.json` ersetzt beim Lauf die fiktiven Werte (Format: `hwste/local_data.py`):
   ```json
   {"ersetzen": [["Wyss Markus", "<Name Vorname>"], ["99000201", "<PersID>"], ["756.0000.0201.04", "<AHV-Nr.>"]],
    "overlay_pdf": {"110": "cases/local/<fall>_ABN.pdf"},
    "reroll": {}, "output_name": "STE2026_<Name>"}
   ```
   Spezifische Paare zuerst (z. B. Unterschrift «MWyss» vor «Wyss»).
3. **Prüfung vor jedem Commit**: `python tools/pii_check.py` meldet AHV-Nummern mit gültiger Prüfziffer, gültige
   IBAN (ausser Beispiel), echte E-Mail-Adressen, Telefonnummern, PersID ausserhalb 99xxxxxx sowie Dateien in
   `cases/local/` und ABN-PDFs. Der Hook `.githooks/pre-commit` ruft die Prüfung auf
   (einmalig aktivieren: `git config core.hooksPath .githooks`).
4. **Ausgaben** (`out/`, PDFs, Kontrollbilder, Soll-Werte mit echten Identitäten) werden nicht versioniert und nur
   intern für den Test verwendet; nach dem Test löschen.
5. **KI-Assistenten / externe Dienste**: Echte Test-Identitäten und ABN nur an Dienste geben, die für Personendaten
   des Amtes freigegeben sind. Sonst mit den fiktiven Beispieldaten arbeiten und die lokale Ersetzung erst intern
   anwenden. Das gilt auch für Uploads von eTax-PDFs echter oder unklarer Herkunft.
6. **Unterschriften** sind erfundene Schriftzüge; echte Unterschriften werden nie nachgebildet.

## Prüfung vom 03.12.2026
- Gefunden in der ersten Fassung des Repositorys: AHV-Nummern mit gültiger Prüfziffer (5), PersID (5), Namen und
  Adressen aus NEST-ABN bzw. einer eTax-Testerklärung, IBAN (2), Telefonnummern und E-Mail-Adressen.
- Bereinigt: alle Beispielfälle auf fiktive Personen umgestellt, echte Werte nach `cases/local/` verschoben
  (Abgleich: fiktiver Fall + lokale Ersetzungen ergibt exakt die bisherigen Falldateien), Prüfskript und Hook ergänzt.
- Git-Historie am 03.12.2026 neu geschrieben: ein einziger bereinigter Commit, Force-Push auf `main`; die früheren
  Commits mit den alten Daten sind nicht mehr Teil des Repositorys.
- Bereits verteilte ZIP-Pakete und Klone älteren Stands löschen und das Paket neu laden.
