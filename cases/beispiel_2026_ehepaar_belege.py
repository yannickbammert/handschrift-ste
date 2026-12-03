"""Testbelege zum Beispielfall 2026 Ehepaar (für Tests der Archivzuordnung). Eine A4-Seite pro Beleg, Beträge aus
beispiel_2026_ehepaar_rechenblatt.py, Aussteller fiktiv, jede Seite TESTBELEG.
    python cases/beispiel_2026_ehepaar_belege.py -> out/beispiel_2026_ehepaar/STE2026_Beispiel_Ehepaar_Belege_A4.pdf"""
import os, sys, runpy, io, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'tools'))
from belege_lib import render
with contextlib.redirect_stdout(io.StringIO()):
    M = runpy.run_path(os.path.join(HERE, 'beispiel_2026_ehepaar_rechenblatt.py'))
g = lambda k: M[k]
P1, P2, STR, ORT = g('P1'), g('P2'), g('STR'), g('ORT')
f = lambda v: f"{v:,.2f}".replace(',', "'") if isinstance(v, float) else f"{v:,}".replace(',', "'")
R = lambda x: int(x + 0.5)
S = ('Wyss Markus', STR, ORT)
A = ('Wyss Claudia', STR, ORT)
SA = ('Wyss Markus und Claudia', STR, ORT)
B = []          # (titel, aussteller, adresse, datum, empfänger, text, zeilen, total, ziel, font)


def beleg(titel, von, adr, datum, an, zeilen, total=None, text='', ziel='', font='Helvetica'):
    B.append(dict(titel=titel, von=von, adr=adr, datum=datum, an=an, zeilen=zeilen, total=total, text=text, ziel=ziel,
                  font=font))


# ---------------------------------------------------------------- Einkommen
b1, b2, E = g('b1'), g('b2'), g('E')
for p, ag, ort, net, ziel, extra in [
        (S, 'Brunner Haustechnik AG', 'Hardstrasse 120, 8005 Zürich', E['100'], '110 Ziff. 100',
         [('G  Kantinenverpflegung / Lunch-Checks', 'X'), ('15 Bemerkungen: Unfall 09.03.–20.03.2026, Taggelder durch UVG-Versicherer', '')]),
        (A, 'Spitalgruppe Muster AG', 'Spitalweg 1, 4500 Solothurn', E['101'], '110 Ziff. 101',
         [('15 Bemerkungen: Pensum 80 %, Schichtdienst', '')])]:
    br = R(net / 0.875); ahv = R(br * 0.075)
    beleg('Lohnausweis 2026', ag, ort, '15.01.2027', p,
          [('Zeitraum', '01.01.2026 – 31.12.2026'), ('1  Lohn', f(br)), ('8  Bruttolohn total', f(br)),
           ('9  Beiträge AHV/IV/EO/ALV/NBUV', '– ' + f(ahv)), ('10.1 Berufliche Vorsorge ordentlich', '– ' + f(br - ahv - net))] + extra,
          ('11 Nettolohn', f(net)), ziel=ziel)
for p, ag, ort, net, ziel in [(S, 'Berufsfachschule Muster', 'Schulstrasse 10, 4600 Olten', b1['neben'], '110 Ziff. 110 / 130'),
                              (A, 'Spitex Muster', 'Baslerstrasse 44, 4600 Olten', b2['neben'], '110 Ziff. 111 / 131')]:
    br = R(net / 0.9365)
    beleg('Lohnausweis 2026 (Nebenerwerb)', ag, ort, '20.01.2027', p,
          [('Zeitraum', '01.01.2026 – 31.12.2026'), ('8  Bruttolohn total', f(br)),
           ('9  Beiträge AHV/IV/EO/ALV/NBUV', '– ' + f(br - net))], ('11 Nettolohn', f(net)), ziel=ziel)
beleg('Abrechnung Verwaltungsratshonorar 2026', 'Haustech Holding AG', 'Industriestrasse 7, 4614 Hägendorf', '18.12.2026', S,
      [('Honorar Verwaltungsrat 2026', '4\'865.00'), ('AHV/IV/EO-Beiträge Arbeitnehmer', '– 365.00')], ('Auszahlung', '4\'500.00'),
      ziel='110 Ziff. 130')
beleg('Taggeldabrechnung', 'Muster Unfallversicherung AG', 'Postfach, 8085 Zürich', '15.04.2026', S,
      [('Unfall vom 09.03.2026, Arbeitsunfähigkeit 100 %', ''), ('Taggeld 09.03.–20.03.2026, 12 Tage à 198.35', '2\'380.20')],
      ('Auszahlung an Versicherten', '2\'380.20'), ziel='110 Ziff. 240', font='Times-Roman')
beleg('Jahresabrechnung Einspeisevergütung 2026', 'Elektra Muster AG', 'Netzstrasse 2, 4600 Olten', '31.01.2027', SA,
      [('Anlage', 'PV-Anlage Musterstrasse 85'), ('Eingespeiste Energie', "9'500 kWh"), ('Vergütung 12.0 Rp./kWh', '1\'140.00')],
      ('Total Vergütung 2026', '1\'140.00'), ziel='110 Ziff. 350')
s1, s2, ab = g('s1'), g('s2'), g('ab')
beleg('Jahresrechnung 2026 (Bilanz und Erfolgsrechnung)', 'Wyss Engineering', STR + ', ' + ORT, '28.02.2027', S,
      [('ERFOLGSRECHNUNG 01.01.–31.12.2026', ''), ('Honorarertrag', "71'480.00"), ('Material und Fremdleistungen', "– 18'960.00"),
       ('Raumaufwand (Büro im Eigenheim)', "– 4'800.00"), ('Fahrzeug- und Reiseaufwand', "– 6'420.00"),
       ('Verwaltungs- und übriger Aufwand', "– 9'140.00"), ('AHV-Beiträge Selbständigerwerbende', "– 2'640.00"),
       ('Abschreibungen', "– 4'660.00"), ('BILANZ 31.12.2026', ''), ('Flüssige Mittel (inkl. Bankkonto)', f(s1['8.4']) + '.00'),
       ('Debitoren', "21'680.00"), ('Mobilien / EDV', "16'200.00"), ('Total Aktiven', f(s1['8.1']) + '.00'),
       ('Kreditoren / Darlehen', f(s1['9.1']) + '.00')], ('Reingewinn', f(s1['reingewinn']) + '.00'),
      ziel='140 Fragebogen SE P1', font='Times-Roman')
beleg('Einnahmen- und Ausgabenaufstellung 2026', 'Atelier Tonart Claudia Wyss', STR + ', ' + ORT, '20.02.2027', A,
      [('Bareinnahmen', f(s2['bar'])), ('Bankeinnahmen', f(s2['bank'])), ('Naturalbezüge', f(s2['natural'])),
       ('Wareneinkauf Ton / Glasuren', f(s2['2.2'])), ('Material und Kurskosten', f(s2['5.2'])), ('Raummiete Atelier', f(s2['5.4'])),
       ('Fahrzeugkosten (geschäftlich)', f(s2['5.7'])), ('Übriger Aufwand', f(s2['5.8'])), ('Abschreibung Brennofen 20 %', f(ab['abschr']))],
      ('Gewinn (vor Korrekturen)', f(s2['6'])), ziel='141 Fragebogen SE P2', font='Courier')
eg = g('eg')
beleg('Steuerausweis Erbengemeinschaft 2026', 'Erbengemeinschaft Wyss Elsa', 'c/o Wyss Markus, ' + STR + ', ' + ORT, '31.01.2027', S,
      [('Erblasserin: Wyss Elsa, Trimbach, gest. 14.02.2025', ''), ('Anteil Wyss Markus', '1/4'),
       ('Bargeld / Konten (Anteil)', f(eg['bargeld'][1])), ('Wertschriften (Anteil)', f(eg['ws'][1])),
       ('Schulden (Anteil)', '– ' + f(eg['schulden'][1])), ('Wertschriftenertrag (Anteil)', f(eg['ertr_ws'][1])),
       ('Andere Einnahmen (Anteil)', f(eg['andere'][1])), ('Vermögensverwaltungskosten (Anteil)', '– ' + f(eg['vvk'][1]))],
      ('Nettovermögen Anteil', f(eg['netto_v'][1])), ziel='156 / 160 Code E / 720')

# ---------------------------------------------------------------- Wertschriften
WV, da1, w = g('WV'), g('da1'), g('w')
kont = [r for r in WV if r[3].startswith(('Raiffeisen', 'Jugendsparkonto'))]
beleg('Steuerauszug per 31.12.2026', 'Musterbank Olten Genossenschaft', 'Bahnhofstrasse 1, 4600 Olten', '08.01.2027', SA,
      [(r[3].replace('Raiffeisen', 'Musterbank'), f"Saldo {f(r[6])}   Zins {f(r[7] or r[8] or 0)}") for r in kont] +
      [('Verrechnungssteuer 35 % auf Zinsen über CHF 200', f"{round((kont[0][7] or 0) * 0.35, 2):.2f}")],
      ('Total Saldi', f(sum(r[6] for r in kont))), ziel='160 WV', font='Helvetica')
beleg('Saldierungsbestätigung', 'Beispielbank AG', 'Kirchgasse 3, 4600 Olten', '30.06.2026', S,
      [('Sparkonto Nr. 0233-4471.M1', 'saldiert per 30.06.2026'), ('Zins 01.01.–30.06.2026', '12.00'), ('Saldo vor Saldierung', "18'412.00")],
      ('Saldo nach Saldierung', '0.00'), ziel='160 WV')
dz = [(f"{d['n']} {d['bez']} (Valor {d['val']}, {d['st']})", f"SW {f(d['sw'])}   Div. {f(d['br'])}   QSt {f(R(d['br'] * 0.15))}") for d in da1]
cz = [(f"{r[1]} {r[3]} (Valor {r[2]}, CH)", f"SW {f(r[6])}   Div. {f(r[7])}   VSt {f(round(r[7] * 0.35, 2))}") for r in WV if r[2]]
beleg('Steuerverzeichnis Depot 2026', 'Musterbank Olten Genossenschaft', 'Bahnhofstrasse 1, 4600 Olten', '08.01.2027', SA,
      cz + dz + [('Depotgebühren 2026', '420.00')], ('Total Steuerwert', f(sum(r[6] for r in WV if r[2]) + sum(d['sw'] for d in da1))),
      ziel='160 WV / 163 DA-1 / 560', font='Courier')
beleg('Dividendenbeleg', 'Haustech Holding AG', 'Industriestrasse 7, 4614 Hägendorf', '24.04.2026', S,
      [('Ordentliche Dividende Geschäftsjahr 2025', ''), ('120 Namenaktien à CHF 100.00 brutto', "12'000.00"),
       ('Verrechnungssteuer 35 %', "– 4'200.00"), ('Beteiligungsquote', '12 % (120 von 1\'000 Aktien)')],
      ('Nettogutschrift', "7'800.00"), ziel='160 Code B / 580')
beleg('Rechnung Schrankfach 2026', 'Musterbank Olten Genossenschaft', 'Bahnhofstrasse 1, 4600 Olten', '05.01.2026', SA,
      [('Miete Schrankfach Nr. 217, 01.01.–31.12.2026', '150.00')], ('Total', '150.00'), ziel='160 WV VVK / 560')

# ---------------------------------------------------------------- Berufsauslagen / Weiterbildung
beleg('Quittung Streckenabonnement', 'Transportunternehmen Muster', 'Bahnhof, 4600 Olten', '28.12.2025', S,
      [('Streckenabo Olten – Zürich HB, 2. Klasse', ''), ('Gültig 01.01.2026 – 31.12.2026', "3'640.00")], ('Bezahlt', "3'640.00"),
      ziel='130 Ziff. 5000', font='Courier')
for d, art, a1, a2 in g('WB'):
    von, adr = {'CAS': ('Fachhochschule Muster', 'Campusplatz 1, 4132 Muttenz'), 'Fac': ('Buchhandlung Muster', 'Hauptgasse 9, 4600 Olten'),
                'NDS': ('Bildungszentrum Pflege Muster', 'Weiterbildungsweg 2, 5000 Aarau'),
                'Fac2': ('Pflegeverband Muster', 'Marktgasse 5, 3011 Bern')}[art[:3] if not art.startswith('Fachtagung') else 'Fac2']
    p = S if a1 else A
    z = [(art.split(',')[0], f(a1 or a2) + '.00')]
    if art.startswith('NDS'):
        z.append(('Beteiligung Arbeitgeber (direkt an Bildungszentrum)', "– 3'000.00"))
    beleg('Rechnung', von, adr, d[:6] + '20' + d[6:], p, z, ('Total', f((a1 or a2) - (3000 if art.startswith('NDS') else 0)) + '.00'),
          ziel='134')

# ---------------------------------------------------------------- Vorsorge / Versicherungen
s3a = g('s3a')
for p, ord_, ek in [(S, s3a['p1'], s3a['ek1']), (A, s3a['p2'], s3a['ek2'])]:
    beleg('Bescheinigung über Vorsorgebeiträge Säule 3a 2026', 'Musterbank Vorsorgestiftung 3a', 'Bahnhofstrasse 1, 4600 Olten',
          '06.01.2027', p, [('Ordentlicher Beitrag 2026', f(ord_) + '.00'), (f'Einkauf Beitragslücke Jahr 2025', f(ek) + '.00')],
          ('Total einbezahlt 2026', f(ord_ + ek) + '.00'), ziel='137 S. 2 / 530–533')
for p, pk, betrag in [(S, 'Pensionskasse Muster Haustechnik', 15000), (A, 'Pensionskasse Spitalgruppe Muster', 5000)]:
    beleg('Bestätigung Einkauf in die berufliche Vorsorge', pk, 'Vorsorgeplatz 3, 8001 Zürich', '15.11.2026', p,
          [('Freiwilliger Einkauf in die Pensionskasse', f(betrag) + '.00'), ('Valuta', '31.10.2026'),
           ('Kein WEF-Vorbezug ausstehend', '')], ('Einkaufssumme', f(betrag) + '.00'), ziel='110 Ziff. 550 / 551')
beleg('Prämienbescheinigung 2026', 'Krankenkasse Muster AG', 'Gesundheitsplatz 1, 6002 Luzern', '10.01.2027', SA,
      [('Grundversicherung Familie Wyss (5 Personen)', "17'340.00"), ('Zusatzversicherungen', "4'500.00")],
      ('Total Prämien', f(g('KK')) + '.00'), ziel='137 Ziff. 5401', font='Times-Roman')
beleg('Leistungsabrechnung 2026 (Kostenbeteiligung)', 'Krankenkasse Muster AG', 'Gesundheitsplatz 1, 6002 Luzern', '10.01.2027', SA,
      [('Franchisen', "1'800.00"), ('Selbstbehalte 10 %', "1'450.00")], ('Total Kostenbeteiligung', "3'250.00"),
      ziel='191 Ziff. 6203', font='Times-Roman')
for (ges, beginn, ende, summe, wert), von in zip(g('LV'), ['Exempla Leben AG', 'Muster Versicherungen Genossenschaft']):
    beleg('Steuerausweis Lebensversicherung 2026', von, 'Versicherungsstrasse 4, 8022 Zürich', '15.01.2027', S,
          [('Gemischte Lebensversicherung, Säule 3b', ''), ('Vertragsdauer', f'{beginn} – {ende}'), ('Versicherungssumme', summe),
           ('Jahresprämie 2026', "1'200.00")], ('Rückkaufswert per 31.12.2026', f(wert) + '.00'), ziel='110 S. 4 Ziff. 710 / 137 Ziff. 5403')

# ---------------------------------------------------------------- Schulden, Unterhalt, Kinder
beleg('Zinsausweis Hypotheken 2026', 'Musterbank Olten Genossenschaft', 'Bahnhofstrasse 1, 4600 Olten', '08.01.2027', SA,
      [('Festhypothek 1. Rang, Musterstrasse 85', "Saldo 420'000   Zins 6'090.00"),
       ('SARON-Hypothek 2. Rang, Musterstrasse 85', "Saldo 55'000   Zins 1'340.00")], ('Total Schuldzinsen', "7'430.00"),
      ziel='184 / 510 / 800')
beleg('Zinsbestätigung Darlehen', 'Wyss Hans', 'Musterweg 3, 4632 Trimbach', '31.12.2026', S,
      [('Privatdarlehen vom 01.04.2024, 1.5 %', "Saldo 30'000.00"), ('Zins 2026', '450.00')], ('Zins bezahlt', '450.00'),
      ziel='184 / 510 / 800', font='Courier')
beleg('Zahlungsbestätigungen Unterhaltsbeiträge 2026', 'Musterbank Olten Genossenschaft', 'Bahnhofstrasse 1, 4600 Olten', '08.01.2027', S,
      [('Dauerauftrag an Studer Monika, Musterweg 14, 4600 Olten', ''), ('Unterhalt geschiedene Ehefrau 12 × 500.00', "6'000.00"),
       ('Kinderunterhalt Jan, Jan.–Aug. 8 × 800.00', "6'400.00"), ('Kinderunterhalt Jan, Sep.–Dez. 4 × 800.00 (volljährig)', "3'200.00")],
      ('Total Zahlungen', "15'600.00"), ziel='110 Ziff. 520 / 521, 136')
mb = g('mia_betreuung')
beleg('Jahresrechnung Tagesbetreuung 2026', 'Tagesbetreuung Muster', 'Schulhausstrasse 6, 4600 Olten', '15.01.2027', A,
      [('Kind: Wyss Mia, geb. 27.06.2015', ''), ('Betreuung Mittag und Nachmittag, 152 Tage', f(mb['bezahlt']) + '.00'),
       ('davon Verpflegung 152 × 5.00', f(mb['verpfl']) + '.00')], ('Total bezahlt', f(mb['bezahlt']) + '.00'), ziel='136 / 570')
beleg('Zahlungsbestätigung Unterstützung', 'Musterbank Olten Genossenschaft', 'Bahnhofstrasse 1, 4600 Olten', '08.01.2027', A,
      [('Dauerauftrag an Keller Thomas, Musterweg 9, 4702 Oensingen', ''), ('12 × 600.00', "7'200.00")],
      ('Total', "7'200.00"), ziel='136 / 635')
beleg('Ausbildungsbestätigung', 'Fachhochschule Muster', 'Campusplatz 1, 4600 Olten', '20.09.2026', ('Keller Noah', STR, ORT),
      [('Studiengang Bachelor Betriebsökonomie, Vollzeit', ''), ('Studienbeginn', '16.09.2024'), ('Voraussichtlicher Abschluss', '31.07.2027')],
      None, ziel='136 / 630')
beleg('Ärztliches Zeugnis', 'Hausarztpraxis Muster', 'Ärztehaus, 4600 Olten', '12.01.2026', ('Keller Rosa', STR, ORT),
      [('Frau Keller Rosa, geb. 30.01.1944, ist dauernd pflegebedürftig', ''), ('und auf Betreuung im Haushalt angewiesen.', '')],
      None, ziel='136 / 640', font='Times-Roman')

# ---------------------------------------------------------------- Zuwendungen
fake = {'Schweizerisches': 'Hilfswerk Muster', 'Krebsliga': 'Gesundheitsliga Muster', 'Pro': 'Stiftung Inklusion Muster',
        'Stiftung': 'Stiftung Kinderlachen Muster', 'Glückskette,': 'Spendenwerk Muster', 'Heilsarmee': 'Sozialwerk Muster',
        'Die': 'Partei A Kanton Solothurn', 'Grüne': 'Partei B Kanton Solothurn'}
for (d, name, betrag), partei in [(x, False) for x in g('SPENDEN')] + [(x, True) for x in g('PARTEIEN')]:
    beleg('Bestätigung Mitglieder- und Spendenbeitrag' if partei else 'Spendenbestätigung', fake[name.split()[0]],
          'Postfach, ' + name.split(', ')[-1], d[:6] + '20' + d[6:], SA,
          [(f'Zuwendung vom {d[:6]}20{d[6:]}', f(betrag) + '.00')], ('Total 2026', f(betrag) + '.00'),
          ziel='184 S. 2 / ' + ('585' if partei else '610'), font=['Helvetica', 'Times-Roman', 'Courier'][betrag % 3])

# ---------------------------------------------------------------- Krankheit / Behinderung
krank_von = {'6200': ('Zahnarztpraxis Dr. Brunner', S), '6201': ('Kieferorthopädie Dr. Weber', ('Wyss Lea', STR, ORT)),
             '6202': ('Optik Studer', A), '6204': ('Physiotherapie Muster', S)}
for z, txt, betrag in g('KRANK'):
    if z in krank_von:
        beleg('Rechnung', krank_von[z][0], 'Gesundheitsweg 8, 4600 Olten', '30.11.2026', krank_von[z][1],
              [(txt.split(',')[0] + (', ' + txt.split('(')[-1].rstrip(')') if '(' in txt else ''), f(betrag) + '.00'),
               ('Nicht durch Krankenkasse gedeckt', '')], ('Total', f(betrag) + '.00'), ziel='191 Ziff. ' + z)
beh_von = {'5652': 'Hörcenter Muster', '5653': 'Audiopädagogischer Dienst Muster', '5654': 'Aufstellung Wyss Claudia'}
for z, txt, betrag in g('BEH'):
    beleg('Rechnung' if z != '5654' else 'Aufstellung Fahrkosten', beh_von[z], 'Hörweg 2, 3010 Bern' if z != '5654' else STR + ', ' + ORT,
          '15.12.2026', ('Wyss Mia', STR, ORT), [(txt, f(betrag) + '.00'), ('Kind: Wyss Mia, hochgradige Schwerhörigkeit', '')],
          ('Total', f(betrag) + '.00'), ziel='190 Ziff. ' + z)

# ---------------------------------------------------------------- Liegenschaft
for d, firma, arbeit, betrag in g('KOSTEN'):
    beleg('Rechnung', firma.split(',')[0], 'Gewerbestrasse 12,' + firma.split(',')[-1], d[:6] + '20' + d[6:], SA,
          [(f'{arbeit}, Liegenschaft Musterstrasse 85, Olten', f(betrag) + '.00')], ('Total inkl. MWST', f(betrag) + '.00'),
          ziel='185 S. 2 Liegenschaftskosten', font=['Helvetica', 'Times-Roman', 'Courier'][betrag % 3])
for d, txt, betrag in g('ENERGIE'):
    beleg('Schlussrechnung', 'Weber Wärmetechnik AG', 'Energiestrasse 5, 4614 Hägendorf', d[:6] + '20' + d[6:], SA,
          [('Ersatz Ölheizung durch Luft-Wasser-Wärmepumpe', f(betrag) + '.00'), ('Musterstrasse 85, Olten', '')],
          ('Total inkl. MWST', f(betrag) + '.00'), ziel='185 Energiesparmassnahmen')
beleg('Auszahlung Förderbeitrag', 'Energieförderung Muster', 'Postfach, 4500 Solothurn', '20.10.2026', SA,
      [('Förderbeitrag Ersatz fossile Heizung durch Wärmepumpe', "6'000.00")], ('Auszahlung', "6'000.00"), ziel='185 Ziff. 4395')
beleg('Prämienrechnung Gebäudeversicherungen 2026', 'Muster Versicherungen Genossenschaft', 'Versicherungsstrasse 4, 8022 Zürich',
      '05.01.2026', SA, [('Glasversicherung Gebäude', '380.00'), ('Gebäudehaftpflicht', '740.00')], ('Total', "1'120.00"),
      ziel='185 Ziff. 4370')
beleg('Jahresrechnung Gebühren 2026', 'Werke Muster', 'Werkhofstrasse 1, 4600 Olten', '31.12.2026', SA,
      [('Abwasser / Gewässerschutz', '310.00'), ('Kehricht Grundgebühr', '180.00'), ('Strassenreinigung / Beleuchtung', '150.00')],
      ('Total', '640.00'), ziel='185 Ziff. 4375')
beleg('Mieterspiegel 2026', 'Wyss Markus und Claudia', STR + ', ' + ORT, '31.12.2026', SA,
      [(m[0], f"Miete {f(m[3])}  HK {f(m[4])}  NK {f(m[5])}") for m in g('MIETER')], ('Total Einnahmen', f(g('L')['4340'])),
      ziel='185 S. 2 Mietzinseinnahmen', font='Courier')

# ---------------------------------------------------------------- WV S. 4 (Kapitalleistung, Schenkung)
beleg('Auszahlungsbestätigung Todesfallkapital Säule 3a', 'Vorsorgestiftung Muster 3a', 'Vorsorgeplatz 3, 8001 Zürich', '30.06.2026', S,
      [('Vorsorgenehmerin: Wyss Elsa, Trimbach, gest. 14.02.2025', ''), ('Begünstigter: Wyss Markus (Sohn)', ''),
       ('Valuta', '30.06.2026')], ('Auszahlungsbetrag', "30'000.00"), ziel='160 S. 4 Kapitalleistungen aus Vorsorge')
beleg('Schenkungsbestätigung', 'Keller Rosa', STR + ', ' + ORT, '15.05.2026', A,
      [('Ich bestätige, meiner Tochter Wyss Claudia am 15.05.2026', ''), ('folgenden Betrag geschenkt zu haben:', "15'000.00")],
      None, ziel='160 S. 4 Schenkungen', font='Times-Roman')


# ---------------------------------------------------------------- Ausgabe
STEM = 'beispiel_2026_ehepaar'
out = os.path.join(os.path.dirname(HERE), 'out', STEM); os.makedirs(out, exist_ok=True)
n = render(B, os.path.join(out, 'STE2026_Beispiel_Ehepaar_Belege_A4.pdf'), os.path.join(out, 'belegliste.md'),
           'Beispielfall 2026 Ehepaar', stem=STEM)
print(n, 'Belege ->', out)
