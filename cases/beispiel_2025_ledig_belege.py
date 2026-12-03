"""Testbelege zum Beispielfall 2025 ledig (Werte aus cases/beispiel_2025_ledig.json).
Aussteller fiktiv, jede Seite TESTBELEG.   python cases/beispiel_2025_ledig_belege.py -> out/beispiel_2025_ledig/..."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from belege_lib import beleg, render

K = ('Hofer Lukas', 'Musterstrasse 25a', '5015 Erlinsbach SO')
B = []
beleg(B, 'Lohnausweis 2025', 'Bank Muster AG', 'Aeschenplatz 6, 4051 Basel', '20.01.2026', K,
      [('Zeitraum', '01.01.2025 – 31.12.2025'), ('1  Lohn', "84'350"), ('8  Bruttolohn total', "84'350"),
       ('9  Beiträge AHV/IV/EO/ALV/NBUV', "– 6'326"), ('10.1 Berufliche Vorsorge ordentlich', "– 3'538")],
      ('11 Nettolohn', "74'486"), ziel='110 Ziff. 100')
beleg(B, 'Quittung Jahresabonnement öffentlicher Verkehr', 'Transportunternehmen Muster', 'Bahnhof, 5000 Aarau', '27.12.2024', K,
      [('Jahresabonnement 2. Klasse, gültig 01.01.–31.12.2025', "3'995.00")], ('Bezahlt', "3'995.00"),
      ziel='130 Ziff. 5000', font='Courier')
beleg(B, 'Bescheinigung über Vorsorgebeiträge Säule 3a 2025', 'Vorsorgestiftung 3a Bank Muster', 'Aeschenplatz 6, 4051 Basel',
      '08.01.2026', K, [('Einzahlungen 2025', "2'400.00")], ('Total einbezahlt 2025', "2'400.00"), ziel='110 Ziff. 530')
beleg(B, 'Prämienbescheinigung 2025', 'Krankenkasse Muster AG', 'Gesundheitsplatz 1, 6002 Luzern', '12.01.2026', K,
      [('Grundversicherung', "4'230.00"), ('Zusatzversicherungen', '705.00')], ('Total Prämien', "4'935.00"),
      ziel='137 Ziff. 5401', font='Times-Roman')
beleg(B, 'Leistungsabrechnung 2025 (Kostenbeteiligung)', 'Krankenkasse Muster AG', 'Gesundheitsplatz 1, 6002 Luzern', '12.01.2026', K,
      [('Franchise', "2'500.00"), ('Selbstbehalt 10 %', '485.00')], ('Total Kostenbeteiligung', "2'985.00"),
      ziel='191 Ziff. 6200', font='Times-Roman')
beleg(B, 'Steuerauszug per 31.12.2025', 'Bank Muster AG', 'Aeschenplatz 6, 4051 Basel', '09.01.2026', K,
      [('Privatkonto', 'Saldo 243   Zins 10'), ('Sparkonto 1', "Saldo 7'783   Zins 55"),
       ('Sparkonto 2', "Saldo 1'055   Zins 7"), ('Sparkonto 3', 'Saldo 809   Zins 6'),
       ('Zinsen unter CHF 200 je Konto: keine Verrechnungssteuer', '')], ('Total Saldi', "9'890"), ziel='160 WV / 137 Ziff. 5404')
beleg(B, 'Steuerausweis Kryptowährungen per 31.12.2025', 'Kryptohandel Muster AG', 'Kryptostrasse 1, 6300 Zug', '10.01.2026', K,
      [('Bitcoin Cash (BCH), Wallet 1: 50 BCH', "Steuerwert 23'529"), ('Bitcoin Cash (BCH), Wallet 2: 500 BCH', "Steuerwert 235'285"),
       ('Kurs per 31.12.2025 gemäss ESTV-Kursliste', '')], ('Total Steuerwert', "258'814"), ziel='160 WV', font='Courier')
STEM = 'beispiel_2025_ledig'
out = os.path.join(ROOT, 'out', STEM); os.makedirs(out, exist_ok=True)
n = render(B, os.path.join(out, 'STE2025_Beispiel_ledig_Belege_A4.pdf'), os.path.join(out, 'belegliste.md'), 'Beispielfall 2025 ledig', stem=STEM)
print(n, 'Belege ->', out)
