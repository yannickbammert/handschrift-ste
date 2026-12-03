"""Testbelege zum Beispielfall 2027 unterjährig. Beträge aus beispiel_2027_unterjaehrig_rechenblatt.py, Aussteller fiktiv,
jede Seite TESTBELEG.   python cases/beispiel_2027_unterjaehrig_belege.py -> out/beispiel_2027_unterjaehrig/STE2027_Beispiel_unterjaehrig_Belege_A4.pdf"""
import os, sys, runpy, io, contextlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from belege_lib import beleg, render

with contextlib.redirect_stdout(io.StringIO()):
    M = runpy.run_path(os.path.join(ROOT, 'cases', 'beispiel_2027_unterjaehrig_rechenblatt.py'))
g = M.get
f = lambda v: f"{v:,}".replace(',', "'")
STR, ORT = g('STR'), g('ORT')
C_ = ('Frey Daniel', STR, ORT); A_ = ('Frey Nora', STR, ORT); CA = ('Frey Daniel und Nora', STR, ORT)
b1, b2, s3a, w, L, da1 = g('b1'), g('b2'), g('s3a'), g('w'), g('L'), g('da1')
B = []
for p, ag, adr, net, ziel in [(C_, 'Medizintechnik Muster AG', 'Laupenstrasse 20, 3008 Bern', b1['nettolohn'], '110 Ziff. 100'),
                              (A_, 'Physio Muster GmbH', 'Kirchstrasse 3, 2540 Grenchen', b2['nettolohn'], '110 Ziff. 101')]:
    br = round(net / 0.875)
    beleg(B, 'Lohnausweis 2027', ag, adr, '15.10.2027', p,
          [('Zeitraum', '01.01.2027 – 30.09.2027 (Austritt)'), ('8  Bruttolohn total', f(br)),
           ('9  Beiträge AHV/IV/EO/ALV/NBUV', '– ' + f(round(br * 0.064))), ('10.1 Berufliche Vorsorge', '– ' + f(br - net - round(br * 0.064))),
           ('15 Bemerkungen: Austritt per 30.09.2027, Wegzug ins Ausland', '')], ('11 Nettolohn', f(net)), ziel=ziel)
beleg(B, 'Lohnausweis 2027 (Nebenerwerb)', 'Volkshochschule Muster', 'Schulgasse 2, 4500 Solothurn', '20.10.2027', A_,
      [('Zeitraum', '01.01.2027 – 30.06.2027'), ('8  Bruttolohn total', "2'403"), ('9  Beiträge AHV/IV/EO/ALV', '– 153')],
      ('11 Nettolohn', "2'250"), ziel='110 Ziff. 111 / 131')
beleg(B, 'Rückerstattung Streckenabonnement', 'Transportunternehmen Muster', 'Bahnhof, 4500 Solothurn', '30.09.2027', C_,
      [('Streckenabo Solothurn – Bern, 2. Klasse, Kauf 28.12.2026', "3'580.00"), ('Rückerstattung ab 01.10.2027', '– 830.00')],
      ('Effektive Kosten 2027', "2'750.00"), ziel='130 Ziff. 5000', font='Courier')
beleg(B, 'Rechnung', 'Weiterbildungszentrum Muster', 'Schwanengasse 5, 3011 Bern', '16.01.2027', C_,
      [('Zertifikatskurs Cloud Architecture', "2'200.00")], ('Total', "2'200.00"), ziel='134')
beleg(B, 'Rechnung', 'Therapie-Akademie Muster', 'Seefeldstrasse 9, 8008 Zürich', '05.03.2027', A_,
      [('Weiterbildung Manuelle Therapie, Modul 1–3', "4'800.00")], ('Total', "4'800.00"), ziel='134')
for p, ek in [(C_, s3a['ek1']), (A_, 0)]:
    z = [('Ordentlicher Beitrag 2027', f(s3a['p1']) + '.00')] + ([('Einkauf Beitragslücke Jahr 2025', f(ek) + '.00')] if ek else [])
    beleg(B, 'Bescheinigung über Vorsorgebeiträge Säule 3a 2027', 'Vorsorgestiftung 3a Muster', 'Bundesplatz 4, 3011 Bern',
          '30.09.2027', p, z, ('Total einbezahlt 2027', f(s3a['p1'] + ek) + '.00'), ziel='137 S. 2 / 530–532')
beleg(B, 'Bestätigung Einkauf in die berufliche Vorsorge', 'Pensionskasse Muster', 'Vorsorgeplatz 3, 3000 Bern', '20.06.2027', C_,
      [('Freiwilliger Einkauf', "20'000.00"), ('Valuta', '15.06.2027')], ('Einkaufssumme', "20'000.00"), ziel='110 Ziff. 550')
beleg(B, 'Prämienbescheinigung 2027', 'Krankenkasse Muster AG', 'Gesundheitsplatz 1, 6002 Luzern', '05.10.2027', CA,
      [('Grundversicherung Familie (4 Personen), Jan.–Sep.', "11'340.00"), ('Zusatzversicherungen', "2'520.00"),
       ('Austritt per 30.09.2027 (Wegzug)', '')], ('Total Prämien', f(g('KK')) + '.00'), ziel='137 Ziff. 5401', font='Times-Roman')
beleg(B, 'Leistungsabrechnung 2027 (Kostenbeteiligung)', 'Krankenkasse Muster AG', 'Gesundheitsplatz 1, 6002 Luzern', '05.10.2027', CA,
      [('Franchisen', "1'800.00"), ('Selbstbehalte 10 %', "1'040.00")], ('Total Kostenbeteiligung', "2'840.00"),
      ziel='191 Ziff. 6202', font='Times-Roman')
for z, txt, betrag in g('KRANK'):
    if z != '6202':
        von, pat, leist = {'6200': ('Zahnarztpraxis Muster', A_, 'Zahnbehandlung'), '6201': ('Kieferorthopädie Muster', ('Mensah Lina', STR, ORT), 'Kieferorthopädische Behandlung'),
                           '6203': ('Optik Muster', C_, 'Brille (Gläser und Fassung)')}[z]
        beleg(B, 'Rechnung', von, 'Gesundheitsweg 8, 4500 Solothurn', '30.08.2027', pat, [(leist + ', nicht durch Krankenkasse gedeckt', f(betrag) + '.00')],
              ('Total', f(betrag) + '.00'), ziel='191 Ziff. ' + z)
beleg(B, 'Steuerauszug per 30.09.2027', 'Bank Muster AG', 'Hauptgasse 1, 4500 Solothurn', '01.10.2027', CA,
      [(r[3].replace('Valiant', 'Bank Muster'), f"Saldo {f(r[6])}   Zins {f(r[7] or r[8] or 0)}") for r in g('WV') if 'konto' in r[3].lower()] +
      [('Sparkonto Nora saldiert per 30.09.2027, VSt 35 % auf Zins 512', '179.20')],
      ('Total Saldi', f(sum(r[6] for r in g('WV') if 'konto' in r[3].lower()))), ziel='160 WV / 137 Ziff. 5404')
beleg(B, 'Kontoauszug per 30.09.2027', 'Banco Exemplo SA', 'Avenida da Liberdade 100, 1250 Lisboa', '01.10.2027', CA,
      [('Conta à ordem, eröffnet 01.09.2027', ''), ('Saldo in CHF (Kurs 30.09.2027)', "268'800")], ('Saldo', "268'800"),
      ziel='160 WV', font='Courier')
dz = [(f"{r[1]} {r[3]} (Valor {r[2]}, CH)", f"SW {f(r[6])}   Div. {f(r[7])}") for r in g('WV') if r[2]]
dz += [(f"{d['n']} {d['bez']} (Valor {d['val']}, {d['st']})", f"SW {f(d['sw'])}   Div. {f(d['br'])}") for d in da1]
beleg(B, 'Steuerverzeichnis Depot per 30.09.2027', 'Bank Muster AG', 'Hauptgasse 1, 4500 Solothurn', '01.10.2027', CA,
      dz + [('Depotgebühren 01.01.–30.09.2027', '285.00')], ('Total Steuerwert', f(sum(r[6] for r in g('WV') if r[2]) + sum(d['sw'] for d in da1))),
      ziel='160 WV / 163 DA-1 / 560', font='Courier')
beleg(B, 'Zinsausweis Hypothek 2027', 'Bank Muster AG', 'Hauptgasse 1, 4500 Solothurn', '30.09.2027', CA,
      [('Festhypothek Musterstrasse 12, Bellach', ''), ('Zins 01.01.–30.09.2027', "5'760.00"),
       ('Rückzahlung 30.09.2027 aus Verkaufserlös, Saldo', '0.00')], ('Total Zinsen', "5'760.00"), ziel='184 / 510')
beleg(B, 'Zinsbestätigung Darlehen', 'Frey Martin', 'Musterweg 8, 4500 Solothurn', '30.09.2027', C_,
      [('Privatdarlehen 25\'000, Zins 2 %', ''), ('Zins 01.01.–30.09.2027', '375.00')], ('Zins bezahlt', '375.00'),
      ziel='184 / 510 / 800', font='Courier')
beleg(B, 'Jahresrechnung Tagesschule 2027', 'Tagesschule Muster', 'Schulhausstrasse 4, 4512 Bellach', '30.09.2027', A_,
      [('Kind: Frey Noel, geb. 11.06.2019', ''), ('Betreuung Jan.–Sep., 114 Tage', "6'480.00"), ('davon Verpflegung 114 × 5.00', '570.00')],
      ('Total bezahlt', "6'480.00"), ziel='136 / 570')
beleg(B, 'Bestätigung Unterhaltszahlungen', 'Mensah Kofi', 'Musterweg 21, 2540 Grenchen', '30.09.2027', A_,
      [('Kinderunterhalt für Mensah Lina, Jan.–Sep. 2027, 9 × 650.00', "5'850.00")], ('Total', "5'850.00"), ziel='136 / 320')
beleg(B, 'Zahlungsbestätigung Unterstützung', 'Bank Muster AG', 'Hauptgasse 1, 4500 Solothurn', '01.10.2027', C_,
      [('Daueraufträge an Frey Heidi, Musterweg 44, 4500 Solothurn', ''), ('9 × 500.00', "4'500.00")],
      ('Total', "4'500.00"), ziel='136 / 635')
for d, n, b in g('SPENDEN') + g('PARTEIEN'):
    beleg(B, 'Spendenbestätigung', {'Ärzte': 'Hilfswerk Muster', 'Pro': 'Stiftung Kinder Muster', 'Schweizer': 'Berghilfe Muster',
                                  'GLP': 'Partei C Kanton Solothurn'}[n.split()[0]], 'Postfach, ' + n.split(', ')[-1],
          d[:6] + '20' + d[6:], CA, [(f'Zuwendung vom {d[:6]}20{d[6:]}', f(b) + '.00')], ('Total 2027', f(b) + '.00'),
          ziel='184 S. 2 / ' + ('585' if n.startswith('GLP') else '610'))
for d, firma, arbeit, betrag in g('KOSTEN'):
    beleg(B, 'Rechnung', firma.split(',')[0].replace('Studer', 'Muster').replace('Kunz', 'Muster').replace('Immo Verwaltung Muster AG', 'Verwaltung Muster AG'),
          'Gewerbestrasse 12, 4512 Bellach', d[:6] + '20' + d[6:], CA, [(f'{arbeit}, Eigentumswohnung Musterstrasse 12', f(betrag) + '.00')],
          ('Total', f(betrag) + '.00'), ziel='185 S. 2 Unterhaltskosten')
beleg(B, 'Prämienrechnung Gebäude- und Haftpflichtversicherung', 'Versicherung Muster AG', 'Postfach, 8022 Zürich', '05.01.2027', CA,
      [('Prämie Jan.–Sep. 2027 (Vertrag aufgelöst per Verkauf)', '420.00')], ('Total', '420.00'), ziel='185 Ziff. 4370')
beleg(B, 'Abrechnung Gebühren', 'Gemeinde Muster', 'Dorfstrasse 1, 4512 Bellach', '30.09.2027', CA,
      [('Abwasser, Kehricht-Grundgebühr Jan.–Sep. 2027', '510.00')], ('Total', '510.00'), ziel='185 Ziff. 4375')
beleg(B, 'Kaufvertrag (Auszug)', 'Notariat Muster', 'Amthausplatz 3, 4500 Solothurn', '28.06.2027', CA,
      [('Verkauf Stockwerkeigentum GB Bellach Nr. 2381, Musterstrasse 12', ''), ('Eigentumsübergang (Nutzen und Schaden)', '30.09.2027'),
       ('Kaufpreis', "720'000.00")], None, ziel='185 Veräusserung', font='Times-Roman')
beleg(B, 'Steuerausweis Lebensversicherung per 30.09.2027', 'Lebensversicherung Muster AG', 'Postfach, 9001 St. Gallen', '05.10.2027', C_,
      [('Gemischte Lebensversicherung Säule 3b, 2015–2040', ''), ("Versicherungssumme 80'000", '')], ('Rückkaufswert', "31'200.00"),
      ziel='110 S. 4 Ziff. 710')
beleg(B, 'Schenkungsbestätigung', 'Frey Martin und Ruth', 'Musterweg 8, 4500 Solothurn', '03.02.2027', C_,
      [('Wir bestätigen, unserem Sohn am 03.02.2027 geschenkt zu haben:', "20'000.00")], None, ziel='160 S. 4 Schenkungen',
      font='Times-Roman')
out = os.path.join(ROOT, 'out', 'beispiel_2027_unterjaehrig'); os.makedirs(out, exist_ok=True)
n = render(B, os.path.join(out, 'STE2027_Beispiel_unterjaehrig_Belege_A4.pdf'), os.path.join(out, 'belegliste.md'), 'Beispielfall 2027 unterjährig', stem='beispiel_2027_unterjaehrig')
print(n, 'Belege')
