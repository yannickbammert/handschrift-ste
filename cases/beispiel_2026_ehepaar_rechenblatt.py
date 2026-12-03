"""Beispielfall 2026 Ehepaar «maximal» (fiktive Personen Wyss Markus & Claudia, Olten), alle Beilagen, zwei Hände.
Rechenblatt (alle Werte und Totale nach Wegleitung 2026) + Falldatei für fill_case.py + Soll-Werte-Liste.
Echte Test-Identitäten (z. B. aus einer NEST-ABN) gehören in cases/local/beispiel_2026_ehepaar.json (DATENSCHUTZ.md).

    python cases/beispiel_2026_ehepaar_rechenblatt.py  -> cases/beispiel_2026_ehepaar.json, out/beispiel_2026_ehepaar/soll_werte.md
"""
import json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
R = lambda x: int(math.floor(x + 0.5))          # kaufmännisch runden
f = lambda v: f"{v:,}".replace(',', "'")          # 12'345
V = {}                                            # Soll-Werte: (formular, ziffer/feld) -> wert
NOTES = []


def soll(form, z, v, txt=''):
    V[(form, str(z))] = (v, txt)
    return v


# ============================================================ Stammdaten
P1 = dict(name='Wyss', vorname='Markus', geb='14.03.1970', persid='99000201', ahv='756.0000.0201.04',
          beruf='Projektleiter Gebäudetechnik', ag='Brunner Haustechnik AG', ao='Zürich')
P2 = dict(name='Wyss', vorname='Claudia', geb='22.09.1976', persid='99000202', ahv='756.0000.0202.03',
          beruf='Pflegefachfrau HF', ag='Solothurner Spitäler AG', ao='Solothurn')
STR, ORT = 'Musterstrasse 85', '4600 Olten'
IBAN = 'CH93 0076 2011 6238 5295 7'
ORT_DATUM = 'Olten, 26.02.2027'

# ============================================================ 130 / 131 Berufsauslagen
# P1: Streckenabo Olten-Zürich, Velo zum Bahnhof, Personalrestaurant, 1 Tag Home-Office/Woche, Unfall 9.-20.3.
b1 = dict(abo=3640, velo=700, verpfl=176 * 7.5, nettolohn=128400, neben=6480)
b1['5000'] = b1['abo']; b1['5001'] = b1['velo']
b1['5009'] = (min(7200, b1['abo'] + b1['velo']), min(3300, b1['abo'] + b1['velo']))
b1['5010'] = R(min(1600, b1['verpfl']))
b1['5040'] = R(min(4000, max(2000, 0.03 * b1['nettolohn'])))
b1['5045'] = R(min(2400, max(800, 0.2 * b1['neben'])))
b1['5049'] = tuple(b1['5009'][i] + b1['5010'] + b1['5040'] + b1['5045'] for i in (0, 1))
# P2: Auto (Schichtdienst, kein ÖV), 80 % Mo-Do, Verpflegung verbilligt + Schichttage, Nebenerwerb Spitex
b2 = dict(tage=176, km_tag=72, nettolohn=76800, neben=3960)
b2['km_total'] = b2['tage'] * b2['km_tag']
b2['5052'] = R(b2['km_total'] * 0.75)                              # 5053 Rückseite = 5052
b2['5059'] = (min(7200, b2['5052']), min(3300, b2['5052']))
b2['5060'] = R(116 * 7.5)                                          # verbilligte Verpflegung
b2['5062'] = 60 * 15                                               # Schichttage
b2['5090'] = R(min(4000, max(2000, 0.03 * b2['nettolohn'])))
b2['5095'] = R(min(2400, max(800, min(b2['neben'], 0.2 * b2['neben']) if 0.2 * b2['neben'] >= 800 else min(800, b2['neben']))))
b2['5099'] = tuple(b2['5059'][i] + b2['5060'] + b2['5062'] + b2['5090'] + b2['5095'] for i in (0, 1))
NOTES.append(f"130: Fahrkosten {f(b1['abo'] + b1['velo'])} → Bund auf 3'300 begrenzt (5009).")
NOTES.append(f"131: Autokosten {f(b2['5052'])} → Staat auf 7'200, Bund auf 3'300 begrenzt (5059); "
             f"Nebenerwerb 20 % = {f(R(0.2 * b2['neben']))} < Minimum 800 → 800 (5095).")

# ============================================================ 140 / 141 Selbständige
s1 = dict(reingewinn=24860, ertrag_g=18, privatanteile=2400, ahv=2640)
s1['5'] = s1['reingewinn'] - s1['ertrag_g'] + s1['privatanteile'] - s1['ahv']
s1['7'] = s1['5'] + s1['ertrag_g']
s1['8.1'] = 46300; s1['8.3'] = s1['8.1']; s1['8.4'] = 8420; s1['8.6'] = s1['8.3'] - s1['8.4']
s1['9.1'] = 18500; s1['9.3'] = s1['9.1']
s1['10.5'] = s1['8.6'] + s1['8.4'] - s1['9.3']
s2 = dict(bar=6850, bank=21430, natural=300, kg_ende=1200, kg_anf=800)
s2['1.5'] = s2['bar'] + s2['bank'] + s2['natural'] + s2['kg_ende'] - s2['kg_anf']; s2['1.7'] = s2['1.5']
s2.update({'2.1': 2100, '2.2': 5480, '2.3': 350, '2.5': 2450, '2.6': 280})
s2['2.4'] = s2['2.1'] + s2['2.2'] + s2['2.3']; s2['2.7'] = s2['2.4'] - s2['2.5'] - s2['2.6']
s2['3'] = s2['1.7'] - s2['2.7']
s2['4.4'] = 1200; s2['4.5'] = s2['3'] + s2['4.4']
s2.update({'5.2': 1850, '5.4': 4800, 'auto_priv': 1500, '5.7': 1260, 'uebr_priv': 240, '5.8': 2140})
ab = dict(anf=6400, neu=1800); ab['zt'] = ab['anf'] + ab['neu']; ab['abschr'] = R(0.2 * ab['zt']); ab['ende'] = ab['zt'] - ab['abschr']
s2['5.9'] = ab['abschr']
s2['5tot'] = s2['5.2'] + s2['5.4'] + s2['5.7'] + s2['5.8'] + s2['5.9']
s2['6'] = s2['4.5'] - s2['5tot']; s2['7.6'] = s2['6']
s2['9'] = dict(kasse=420, kg=s2['kg_ende'], vorrat=s2['2.5'], masch=ab['ende'])
s2['9.9'] = sum(s2['9'].values())
s2['10.4'] = s2['2.3']; s2['10.5'] = s2['9.9'] - s2['10.4']

# ============================================================ 136 Kinder / unterstützte Personen
mia_betreuung = dict(bezahlt=7800, verpfl=152 * 5)               # Kind bis 13: Mittagessen 5.00/Tag
mia_betreuung['total'] = min(25800, mia_betreuung['bezahlt'] - mia_betreuung['verpfl'])
jan = dict(bis=8 * 800, ab=4 * 800)                               # volljährig 15.08.2026
monika = 6000
thomas = 7200

# ============================================================ 137 Säule 3a / Versicherungen
s3a = dict(p1=7258, p2=7258, ek1=4258, ek2=2500)
KK = 21840; LEBEN = 2400
# Zinsen Sparkapitalien = Kontozinsen Privatvermögen (WV), ohne Geschäftskonto
# (berechnet unten nach WV)

# ============================================================ 156 Erbengemeinschaft (Anteil 1/4)
eg = dict(bargeld=(1800, 450), ws=(186400, 46600), schulden=(3200, 800), ertr_ws=(2480, 620), andere=(1200, 300), vvk=(320, 80))
eg['netto_v'] = tuple(eg['bargeld'][i] + eg['ws'][i] - eg['schulden'][i] for i in (0, 1))
eg['netto_e'] = tuple(eg['ertr_ws'][i] + eg['andere'][i] - eg['vvk'][i] for i in (0, 1))

# ============================================================ 160 WV (+ 163 DA-1)
WV = [  # code, nenn, valor, bez, eroeffnung, verfall, sw, A, B, vvk
    ('', '', '', 'Raiffeisen Sparkonto Claudia', '', '', 64230, 321, None, None),
    ('', '120', '3886335', 'Nestle SA N', '', '', 10080, 372, None, None),
    ('', '80', '1200526', 'Novartis AG N', '', '', 7440, 280, None, None),
    ('', '20', '1107539', 'Zurich Insurance Group N', '120326', '', 11360, 560, None, None),
    ('B', '120', '', 'Haustech Holding AG', '', '', 184800, 12000, None, None),
    ('E', '', '', 'EG Wyss Elsa Anteil 1/4', '', '', eg['ws'][1], eg['ertr_ws'][1], None, eg['vvk'][1]),
    ('G', '', '', 'Raiffeisen Geschäftskonto', '', '', s1['8.4'], None, 18, None),
    ('', '', '', 'Raiffeisen Privat Markus', '', '', 12840, None, 6, None),
    ('', '', '', 'Raiffeisen Privat Claudia', '', '', 5310, None, 3, None),
    ('', '', '', 'Jugendsparkonto Lea', '', '', 4120, None, 41, None),
    ('', '', '', 'Jugendsparkonto Mia', '', '', 2860, None, 29, None),
    ('', '', '', 'UBS Sparkonto saldiert', '', '300626', 0, None, 12, None),
    ('', '', '', 'Depotgebühren Raiffeisen', '', '', None, None, None, 420),
    ('', '', '', 'Schliessfach Raiffeisen', '', '', None, None, None, 150),
]
DA1 = [  # staat, stueck, valor, bez, zugang, abgang, sw, brutto, pct, pauschal, usa
    ('US', '400', '1191498', 'Pfizer Inc', '', '', 8400, 550, 15),
    ('US', '40', '951692', 'Microsoft Corp', '0503', '', 15200, 109, 15),
    ('DE', '30', '322646', 'Allianz SE', '', '', 9900, 430, 15),
    ('FR', '100', '1120784', 'TotalEnergies SE', '', '', 5200, 298, 15),
]
da1 = []
for st, n, val, bez, zu, ab_, sw, br, pct in DA1:
    pa = R(br * pct / 100)
    usa = R(br * 0.15) if st == 'US' else None
    da1.append(dict(st=st, n=n, val=val, bez=bez, zu=zu, ab=ab_, sw=sw, br=br, pct=pct, pa=pa, usa=usa))
da1_tot = dict(sw=sum(d['sw'] for d in da1), br=sum(d['br'] for d in da1), pa=sum(d['pa'] for d in da1),
               usa=sum(d['usa'] or 0 for d in da1))
wv_sw = sum(r[6] or 0 for r in WV) + da1_tot['sw']
wv_A = sum(r[7] or 0 for r in WV)
wv_B = sum(r[8] or 0 for r in WV) + da1_tot['br']
wv_vvk = sum(r[9] or 0 for r in WV)
w = {'7020': wv_sw, '3015': wv_A, '3016': wv_B, 'vvk': wv_vvk}
w['7000'] = wv_sw; w['3000'] = wv_A; w['3001'] = wv_B; w['3009'] = wv_A + wv_B
w['7001'] = R(w['3009'] * 100 / 0.09)
w['7009'] = w['7000'] + w['7001']; w['7010'] = R(w['7009'] / 2)
w['teilbest'] = WV[4][7]
w['3010'] = f"{wv_A * 0.35:.2f}"
w['3011'] = da1_tot['usa']; w['3012'] = da1_tot['pa']
WV700 = min(w['7000'], w['7010'])
ZINS_SPAR = sum(r[7] or 0 for r in WV if 'konto' in r[3].lower() and r[0] != 'G') + \
            sum(r[8] or 0 for r in WV if ('konto' in r[3].lower() or 'privat' in r[3].lower()) and r[0] != 'G')
NOTES.append(f"WV: Ertragswert 7001 = {f(w['3009'])} × 100 : 0,09 = {f(w['7001'])} → 700 = tieferer Wert = 7000.")
NOTES.append(f"WV: Code B (Haustech Holding AG, 12 %) – Dividende {f(w['teilbest'])} → Teilbesteuerung (WV S. 1) und Abzug 580.")

# ============================================================ 185 Liegenschaft Musterstrasse 85 (EFH mit Einliegerwohnung)
L = {'7500': 248000, '7505': 16500, '7506': 9500}
L['7509'] = L['7500'] + L['7505'] + L['7506']
L['7510'] = 42000; L['7515'] = L['7506']
L['7519'] = L['7509'] - L['7510'] - L['7515']
assert L['7519'] <= 240000, 'Einzelbewertung statt Pauschale nötig'
mw = L['7519'] * 10.63 / 100
L['4300'] = (R(mw), R(mw * 1.25)); L['4309'] = L['4300']
MIETER = [('Einliegerwohnung, Meier Sandra', '2', 'Parterre', 13800, 960, 720),
          ('Garage, Huber Daniel', '', '', 1440, 0, 0)]
L['4340'] = sum(m[3] + m[4] + m[5] for m in MIETER)
L['4345'] = sum(m[4] + m[5] for m in MIETER)
L['4349'] = L['4340'] - L['4345']; L['4310'] = L['4349']
L['4319'] = tuple(L['4309'][i] + L['4310'] for i in (0, 1)); L['4329'] = L['4319']
KOSTEN = [('14.03.26', 'Elektro Gerber AG, Olten', 'Ersatz Boiler', 4860),
          ('05.06.26', 'Gartenbau Kunz AG, Trimbach', 'Gartenunterhalt', 2340),
          ('18.08.26', 'Sanitär Studer AG, Olten', 'Badsanierung', 18400),
          ('30.09.26', 'Kaminfeger Meister, Olten', 'Kaminfeger', 280),
          ('10.11.26', 'Lüthi Bedachungen AG, Hägendorf', 'Dachrinnen ersetzen', 3120)]
L['4360'] = sum(k[3] for k in KOSTEN)
L['4365'] = R(0.3 * 18400)                    # wertvermehrender Anteil Badsanierung 30 %
L['4369'] = L['4360'] - L['4365']
L['4370'] = 1120; L['4375'] = 640
ENERGIE = [('12.07.26', 'Wärmepumpe statt Ölheizung, Weber Wärmetechnik AG', 38600)]
L['energie'] = sum(e[2] for e in ENERGIE)
L['4395'] = 6000                              # Förderbeitrag Wärmepumpe
L['4399'] = L['4369'] + L['4370'] + L['4375'] + L['energie'] - L['4395']
L['4335'] = (L['4399'], L['4399'])
L['pauschal'] = tuple(R(0.2 * L['4319'][i]) for i in (0, 1))
L['4339'] = tuple(L['4329'][i] - L['4335'][i] for i in (0, 1))
NOTES.append(f"185: Mietwert 10,63 % (Olten, Gemeindegruppe I) von {f(L['7519'])} = {f(L['4300'][0])}, Bund × 1,25 = {f(L['4300'][1])}.")
NOTES.append(f"185: effektive Kosten {f(L['4399'])} > Pauschale 20 % ({f(L['pauschal'][0])} / {f(L['pauschal'][1])}) "
             f"→ negativer Liegenschaftsertrag {f(L['4339'][0])} / {f(L['4339'][1])} (Minus im *-Feld).")

# ============================================================ 184 Schulden / Zuwendungen
SCHULDEN = [('Raiffeisenbank Olten, 4600 Olten (1. Hypothek)', 420000, 6090),
            ('Raiffeisenbank Olten, 4600 Olten (2. Hypothek)', 55000, 1340),
            ('Wyss Hans, Musterweg 3, 4632 Trimbach (Darlehen)', 30000, 450),
            ('Erbengemeinschaft Wyss Elsa, Trimbach (Anteil 1/4)', eg['schulden'][1], 0)]
sch = dict(s=sum(x[1] for x in SCHULDEN), z=sum(x[2] for x in SCHULDEN))
SPENDEN = [('15.03.26', 'Schweizerisches Rotes Kreuz, Bern', 500), ('02.05.26', 'Krebsliga Solothurn, Solothurn', 300),
           ('20.06.26', 'Pro Infirmis, Zürich', 250), ('11.09.26', 'Stiftung Theodora, Lausanne', 200),
           ('01.12.26', 'Glückskette, Genf', 1000), ('18.12.26', 'Heilsarmee Schweiz, Bern', 150)]
PARTEIEN = [('28.02.26', 'Die Mitte Kanton Solothurn, Solothurn', 500), ('14.06.26', 'Grüne Kanton Solothurn, Solothurn', 250)]
spenden = sum(x[2] for x in SPENDEN); parteien = sum(x[2] for x in PARTEIEN)

# ============================================================ 134 Weiterbildung
WB = [('12.02.26', 'CAS Energieeffizienz im Gebäude, FHNW Muttenz', 6800, None),
      ('03.09.26', 'Fachliteratur und Kursunterlagen CAS', 640, None),
      ('15.01.26', 'NDS HF Intensivpflege, Bildungszentrum Aarau', None, 15200),
      ('24.04.26', 'Fachtagung Pflege, Bern', None, 480)]
wb = dict(t1=sum(x[2] or 0 for x in WB), t2=sum(x[3] or 0 for x in WB), d1=0, d2=3000)
wb['s1'] = wb['t1'] - wb['d1']; wb['s2'] = wb['t2'] - wb['d2']
wb['5900'] = min(12400, wb['s1']); wb['5901'] = min(12400, wb['s2'])
wb['5902'] = min(13000, wb['s1']); wb['5903'] = min(13000, wb['s2'])
wb['590'] = (wb['5900'] + wb['5901'], wb['5902'] + wb['5903'])
NOTES.append(f"134: Claudia selbstgetragen {f(wb['s2'])} → Staat auf 12'400 begrenzt, Bund {f(wb['5903'])} (Grenze 13'000).")

# ============================================================ 190 Behinderung (Mia) / Krankheit
BEH = [('5652', 'Hörgeräte (Anteil selbst bezahlt)', 3480), ('5653', 'Audiopädagogik / Logopädie', 2150),
       ('5654', 'Fahrten Hörtraining Inselspital Bern', 620)]
beh = dict(A=sum(x[2] for x in BEH), B=2400)
beh['5672'] = beh['A'] - beh['B']; beh['5679'] = beh['5672']
KRANK = [('6200', 'Zahnarzt Dr. Brunner, Olten (Krone)', 4860), ('6201', 'Kieferorthopädie Lea, Dr. Weber, Olten', 6400),
         ('6202', 'Brille Claudia, Optik Studer, Olten', 890), ('6203', 'Franchise und Selbstbehalte KK', 3250),
         ('6204', 'Physiotherapie Markus (Selbstbehalt)', 420)]
kr = dict(A=sum(x[2] for x in KRANK), B=1600)
kr['6229'] = kr['A'] - kr['B']

# ============================================================ 110 Einkommen
E = {'100': b1['nettolohn'], '101': b2['nettolohn'], '110': b1['neben'], '111': b2['neben'], '130': 4500,
     '150': s1['5'], '151': s2['6'], '240': 2380, '300': w['3009'], '330': 0, '350': 1140}
# 330 = Anteil «Andere Einnahmen» netto (Wertschriftenertrag und VVK der EG laufen über das WV)
E['330'] = eg['andere'][1]
E['400'] = sum(E.values())
E['410'] = (E['400'], E['400'])
E['430'] = L['4339']
E['499'] = tuple(E['410'][i] + E['430'][i] for i in (0, 1))

# ============================================================ 110 Abzüge
D = {}
D['500'] = b1['5049']; D['501'] = b2['5099']
D['510'] = (sch['z'], sch['z'])
D['520'] = (monika, monika); D['521'] = (jan['bis'], jan['bis'])
D['530'] = (s3a['p1'],) * 2; D['531'] = (s3a['p2'],) * 2; D['532'] = (s3a['ek1'],) * 2; D['533'] = (s3a['ek2'],) * 2
zins_spar = ZINS_SPAR
v = dict(A=KK + LEBEN + zins_spar)
v['5420'] = (5200, 3700); v['5422'] = (3 * 700, 3 * 700); v['5423'] = 700
v['B'] = (v['5420'][0] + v['5422'][0], v['5420'][1] + v['5422'][1] + v['5423'])
v['5499'] = (min(v['A'], v['B'][0]), min(v['A'], v['B'][1]))
D['540'] = v['5499']
D['550'] = (15000, 15000); D['551'] = (5000, 5000)
D['560'] = (wv_vvk, wv_vvk)
D['565'] = (beh['5679'], beh['5679'])
D['570'] = (mia_betreuung['total'], mia_betreuung['total'])
D['580'] = (R(0.3 * w['teilbest']), R(0.3 * w['teilbest']))
D['585'] = (min(20600, parteien), min(10600, parteien))
D['590'] = wb['590']
erw2 = b2['nettolohn'] + b2['neben'] + s2['6'] - b2['5099'][1] - s3a['p2'] - s3a['ek2'] - 5000
D['595'] = (1000, min(14100, max(8600, R(0.5 * min(erw2, 10 ** 9)))))
D['599'] = tuple(sum(D[z][i] for z in D) for i in (0, 1))
NOTES.append(f"595 Bund: Erwerbseinkommen Claudia netto {f(erw2)} → 50 % = {f(R(0.5 * erw2))} → Maximum 14'100.")

C = {}
C['600'] = E['499']; C['605'] = D['599']
C['609'] = tuple(C['600'][i] - C['605'][i] for i in (0, 1))
C['610'] = tuple(min(spenden, R(0.2 * C['609'][i])) if spenden >= 100 else 0 for i in (0, 1))
kr['6230'] = (kr['6229'], kr['6229'])
kr['6235'] = tuple(R(0.05 * C['609'][i]) for i in (0, 1))
kr['6239'] = tuple(max(0, kr['6230'][i] - kr['6235'][i]) for i in (0, 1))
C['620'] = kr['6239']
C['629'] = tuple(C['609'][i] - C['610'][i] - C['620'][i] for i in (0, 1))
C['630'] = (3 * 9300, 3 * 6800); C['635'] = (2100, 6800); C['640'] = 4300; C['650'] = 2800
C['690'] = (C['629'][0] - C['630'][0] - C['635'][0] - C['640'], C['629'][1] - C['630'][1] - C['635'][1] - C['650'])
C['699'] = C['690']

# ============================================================ 110 Vermögen
LV = [('Swiss Life AG', '2012', '2032', "120'000", 48350), ('Die Mobiliar', '2018', '2038', "50'000", 12600)]
AUTOS = [('VW Touran', 40000, 2021), ('Toyota Yaris', 32000, 2025)]
auto_sw = lambda p, j: R(p * 0.5 * 0.5 ** (2026 - j))
VM = {}
VM['700'] = WV700; VM['710'] = sum(x[4] for x in LV); VM['720'] = eg['bargeld'][1]
VM['730'] = sum(auto_sw(p, j) for _, p, j in AUTOS)
VM['740'] = 14200
VM['750'] = L['7509']; VM['760'] = s1['8.6'] + s2['9.9']
VM['799'] = sum(VM.values())
VM['800'] = sch['s']; VM['810'] = s1['9.3'] + s2['10.4']
VM['900'] = VM['799'] - VM['800'] - VM['810']
VM['910'] = 100000; VM['930'] = 4 * 20000
VM['990'] = VM['900'] - VM['910'] - VM['930']; VM['999'] = VM['990']
NOTES.append(f"730: Steuerwert 50 % vom Kaufpreis, jährlich −50 %: VW 2021 → {f(auto_sw(40000, 2021))}, Toyota 2025 → {f(auto_sw(32000, 2025))}.")

# ------------------------------------------------------------ Soll-Werte sammeln
for z, v_ in E.items():
    soll('110 S.2', z, v_)
for z, v_ in D.items():
    soll('110 S.3', z, v_)
for z, v_ in C.items():
    soll('110 S.3', z, v_)
for z, v_ in VM.items():
    soll('110 S.4', z, v_)
for z in ('7000', '7001', '7009', '7010', '3000', '3001', '3009', '3010', '3011', '3012'):
    soll('160 S.1', z, w[z])
soll('160 S.1', 'Teilbesteuerung', w['teilbest']); soll('160 S.3', '7020', w['7020']); soll('160 S.3', '3015', w['3015'])
soll('160 S.3', '3016', w['3016']); soll('160 S.3', 'VVK → 560', w['vvk'])
soll('163', 'Total Steuerwert → 7020', da1_tot['sw']); soll('163', 'Total Bruttoertrag → 3016', da1_tot['br'])
soll('163', 'Pauschale Steueranrechnung → 3012', da1_tot['pa']); soll('163', 'Steuerrückbehalt USA → 3011', da1_tot['usa'])
for z in ('5000', '5001', '5009', '5010', '5040', '5045', '5049'):
    soll('130', z, b1[z])
for z in ('5052', '5059', '5060', '5062', '5090', '5095', '5099'):
    soll('131', z, b2[z])
soll('131', '5053', b2['5052']); soll('130', '1100', b1['neben']); soll('131', '1111', b2['neben'])
for z in ('5900', '5901', '5902', '5903', '590'):
    soll('134', z, wb[z])
soll('136', '570 (Mia)', mia_betreuung['total']); soll('136', '521 (Jan)', jan['bis']); soll('136', '520 (Studer Monika)', monika)
soll('137', '5409/5419 (A)', v['A']); soll('137', '5429 (B)', v['B']); soll('137', '5499', v['5499'])
soll('137', '532', s3a['ek1']); soll('137', '533', s3a['ek2'])
soll('140', '5 Subtotal → 150', s1['5']); soll('140', '8.6 → 760', s1['8.6']); soll('140', '9.3 → 810', s1['9.3'])
soll('141', '6 Subtotal → 151', s2['6']); soll('141', '9.9 → 760', s2['9.9']); soll('141', '10.4 → 810', s2['10.4'])
soll('156', 'Anteil Nettovermögen', eg['netto_v'][1]); soll('156', 'Anteil Nettoeinkommen', eg['netto_e'][1])
soll('184', '8010 Schulden → 800', sch['s']); soll('184', '8010 Zinsen → 510', sch['z'])
soll('184', '6100 → 610', spenden); soll('184', '5850 → 585', parteien)
for z in ('7509', '7519', '4300', '4310', '4319', '4335', '4339', '4340', '4345', '4349', '4360', '4365', '4369', '4399'):
    soll('185', z, L[z])
soll('190', '5679 → 565', beh['5679']); soll('190', '6229', kr['6229']); soll('190', '6235', kr['6235']); soll('190', '6239 → 620', kr['6239'])


def fmt(v_):
    if isinstance(v_, tuple):
        return ' / '.join(f(x) if isinstance(x, int) else str(x) for x in v_)
    return f(v_) if isinstance(v_, int) else str(v_)


# ============================================================ Falldatei (ops)
def amt(pairs, col=None):
    o = {'op': 'amounts', 'values': {z: (list(v_) if isinstance(v_, tuple) else v_) for z, v_ in pairs.items()}}
    if col:
        o['col'] = col
    return o


def names(p1=True, p2=True, base=0):
    items = []
    if p1:
        items += [[base, P1['name']], [base + 1, P1['vorname']]]
    if p2:
        items += [[base + 2, P2['name']], [base + 3, P2['vorname']]]
    return {'op': 'fs', 'items': items}


G = json.load(open(os.path.join(PKG, 'forms', 'SO2026', 'geom.json')))
_wd = {w_['text']: w_ for w_ in G['131/0']['words'] if w_['text'] in ('Mo', 'Di', 'Mi', 'Do') and 560 < w_['top'] < 610}
WOCHENTAGE = [[round((_wd[d]['x0'] + _wd[d]['x1']) / 2), round(_wd[d]['bottom'] + 24)] for d in ('Mo', 'Di', 'Mi', 'Do')]
SIG_S = {'text': 'MWyss', 'seed': 41, 'style': 9}
SIG_A = {'text': 'CWyss', 'seed': 57, 'style': 7}
pages = {}

# ---------------- 110 Hauptformular (Hand Markus)
pages['110/0'] = [
    {'op': 'fs', 'items': [[4, P1['geb']], [5, P2['geb']], [7, P1['beruf']], [8, P2['beruf']], [9, P1['ag']], [10, P2['ag']],
                           [11, P1['ao']], [12, P2['ao']], [13, 'markus.wyss@example.com'],
                           [14, 'Belege zu Liegenschaftsunterhalt, Weiterbildung und Krankheitskosten liegen bei.']]},
    {'op': 'cb', 'i': 1},
    {'op': 'cs', 'items': [[0, 0, IBAN.replace(' ', '')], [1, 0, '0620004187'], [1, 1, '0440007730']]},
]
pages['110/1'] = [
    amt({z: E[z] for z in ('100', '101', '110', '111', '130', '150', '151', '240', '300', '330', '350', '400')}, col='main'),
    {'op': 'f', 'i': 0, 'text': 'Einspeisevergütung PV-Anlage'},
    amt({'410': E['410'], '430': E['430'], '499': E['499']}),
]
pages['110/2'] = [
    amt({z: D[z] for z in D if z not in ('599',)}),
    amt({'599': D['599'], '600': C['600'], '605': C['605'], '609': C['609'], '610': C['610'], '620': C['620'],
         '629': C['629'], '630': C['630'], '635': C['635'], '690': C['690'], '699': C['699']}),
    amt({'640': C['640'], '650': C['650']}, col='main'),
]
pages['110/3'] = [
    amt({z: VM[z] for z in VM}, col='main'),
    {'op': 'fs', 'items': [[0, LV[0][0]], [1, LV[0][1]], [2, LV[0][2]], [3, LV[0][3], 'r'], [4, f(LV[0][4]), 'r'],
                           [5, LV[1][0]], [6, LV[1][1]], [7, LV[1][2]], [8, LV[1][3], 'r'], [9, f(LV[1][4]), 'r'],
                           [25, f(VM['710']), 'r'],
                           [26, AUTOS[0][0]], [27, f(AUTOS[0][1]), 'r'], [28, str(AUTOS[0][2])],
                           [29, AUTOS[1][0]], [30, f(AUTOS[1][1]), 'r'], [31, str(AUTOS[1][2])],
                           [32, 'Bargeld, Goldvreneli, 0.12 Bitcoin'], [33, f(L['7509']), 'r']]},
    {'op': 'ort_datum', 'text': ORT_DATUM, 'key': 'od110'},
    dict(op='signature', person=1, **SIG_S),
    dict(op='signature', person=2, hand='A', **SIG_A),
]

# ---------------- 160 WV (Hand Markus)
wv_rows = []
for code, nenn, val, bez, er, ve, sw, A, B, vvk in WV:
    r = {'bezeichnung': bez}
    if code: r['code'] = code
    if nenn: r['nennwert'] = nenn
    if val: r['valor'] = val
    if er: r['eroeffnung'] = er
    if ve: r['verfall'] = ve
    if sw is not None: r['steuerwert'] = sw
    if A is not None: r['A'] = A
    if B is not None: r['B'] = B
    if vvk is not None: r['vvk'] = vvk
    wv_rows.append(r)
pages['160/0'] = [
    {'op': 'after_word', 'word': 'PersID', 'text': P1['persid'], 'dx_px': 60, 'dy_px': -6, 'key': 'wv_persid'},
    {'op': 'lines', 'x_px': 1365, 'y_px': 735, 'dy_px': 56, 'texts': ['Wyss Markus und Claudia', STR, ORT], 'key': 'wv_adr'},
    {'op': 'fs', 'items': [[0, 'Olten'], [1, 'Olten']]},
    {'op': 'at', 'x_px': 1318, 'y_px': 1378, 'text': 'SO', 'key': 'wv_kt1'},
    {'op': 'at', 'x_px': 2272, 'y_px': 1378, 'text': 'SO', 'key': 'wv_kt2'},
    amt({z: w[z] for z in ('7000', '7001', '7009', '7010', '3000', '3001', '3009', '3011', '3012')}, col='main'),
    {'op': 'cs', 'items': [[7, 0, w['teilbest'], 'amt']]},
    {'op': 'chf_rp', 'z': '3010', 'value': w['3010'], 'key': 'wv3010'},
]
pages['160/1'] = [{'op': 'wv_rows', 'right_page': '160/2', 'key': 'wv', 'rows': wv_rows}]
pages['160/2'] = [
    {'op': 'wv_line', 'row': 25, 'column': 'steuerwert', 'value': da1_tot['sw'], 'key': 'wv_da1sw'},
    {'op': 'wv_line', 'row': 25, 'column': 'B', 'value': da1_tot['br'], 'key': 'wv_da1b'},
    {'op': 'wv_total', 'z': '7020', 'column': 'steuerwert', 'value': w['7020'], 'key': 'wv_7020'},
    {'op': 'wv_total', 'z': '3016', 'column': 'A', 'value': w['3015'], 'key': 'wv_3015'},
    {'op': 'wv_total', 'z': '3016', 'column': 'B', 'value': w['3016'], 'key': 'wv_3016'},
    {'op': 'wv_line', 'row': 28, 'column': 'vvk', 'value': w['vvk'], 'key': 'wv_vvk'},
]
pages['160/3'] = [
    {'op': 'cb', 'i': [0, 4, 8, 12]},
    {'op': 'cs', 'items': [[0, 0, '1505'], [0, 1, 15000, 'amt'], [1, 0, '2012'], [1, 1, 10000, 'amt'],
                           [2, 0, '300626'], [2, 1, 30000, 'amt'], [4, 0, 850, 'amt'], [4, 1, '140526']]},
    {'op': 'fs', 'items': [[1, 'Keller Rosa, Musterstrasse 85, 4600 Olten (Mutter von Claudia)'],
                           [3, 'Keller Noah, Musterstrasse 85, 4600 Olten (Sohn von Claudia)'],
                           [5, 'Wyss Elsa, Musterweg 3, 4632 Trimbach, gest. 14.02.2025 (noch ungeteilt)']]},
    {'op': 'ort_datum', 'text': ORT_DATUM, 'key': 'od160'},
    dict(op='signature', person=1, **SIG_S),
    dict(op='signature', person=2, hand='A', **SIG_A),
]

# ---------------- 163 DA-1 (Hand Markus)
pages['163/0'] = [
    {'op': 'fs', 'items': [[0, P1['persid']], [1, 'Olten'], [2, P1['name']], [3, P1['vorname']], [4, P2['name']], [5, P2['vorname']]]},
    {'op': 'cb', 'i': [0, 6, 12]},
    {'op': 'ort_datum', 'text': ORT_DATUM, 'key': 'od163'},
    dict(op='signature', person=1, **SIG_S),
    dict(op='signature', person=2, hand='A', **SIG_A),
]
it1, it2 = [], []
for i, d in enumerate(da1):
    it1 += [[i, 0, d['st']], [i, 1, d['n'], 'r'], [i, 2, d['val'], 'r'], [i, 3, d['bez']]]
    if d['zu']:
        it1.append([i, 4, d['zu']])
    it2 += [[i, 1, d['sw'], 'amt'], [i, 2, d['br'], 'amt'], [i, 3, str(d['pct']), 'r'], [i, 4, d['pa'], 'amt']]
    if d['usa'] is not None:
        it2.append([i, 5, d['usa'], 'amt'])
it2 += [[33, 0, da1_tot['sw'], 'amt'], [33, 1, da1_tot['br'], 'amt'], [33, 2, da1_tot['pa'], 'amt'], [33, 3, da1_tot['usa'], 'amt']]
pages['163/1'] = [{'op': 'cs', 'items': it1}]
pages['163/2'] = [{'op': 'cs', 'items': it2}]

# ---------------- 130 Berufsauslagen Markus
pages['130/0'] = [
    {'op': 'fs', 'items': [[0, P1['name']], [1, P1['vorname']], [2, STR], [3, ORT]]},
    {'op': 'cs', 'items': [[0, 0, '100', 'r'], [1, 0, '44', 'r'], [2, 0, '0903'], [2, 1, '2003']], 'size': 'small'},
    amt({'5000': (b1['5000'],) * 2, '5001': (b1['5001'],) * 2, '5009': b1['5009'], '5010': (b1['5010'],) * 2,
         '5040': (b1['5040'],) * 2, '5045': (b1['5045'],) * 2, '5049': b1['5049']}),
]
pages['130/1'] = [
    {'op': 'f', 'i': 0, 'text': 'Gewerblich-industrielle Berufsfachschule Olten (Lehrauftrag)'},
    {'op': 'cs', 'items': [[0, 0, b1['neben'], 'amt']]},
    amt({'1100': b1['neben']}, col='main'),
]
# ---------------- 131 Berufsauslagen Claudia (Hand Claudia)
pages['131/0'] = [
    {'op': 'fs', 'items': [[0, P2['name']], [1, P2['vorname']], [2, STR], [3, ORT]]},
    {'op': 'cs', 'items': [[0, 0, '80', 'r']], 'size': 'small'},
    {'op': 'xat', 'at': WOCHENTAGE, 'size_mm': 1.9},
    {'op': 'cb', 'i': 0},
    amt({'5052': (b2['5052'],) * 2, '5059': b2['5059'], '5060': (b2['5060'],) * 2, '5062': (b2['5062'],) * 2,
         '5090': (b2['5090'],) * 2, '5095': (b2['5095'],) * 2, '5099': b2['5099']}),
]
pages['131/1'] = [
    {'op': 'f', 'i': 0, 'text': 'Spitex Region Olten (Nachtwache)'},
    {'op': 'cs', 'items': [[0, 0, b2['neben'], 'amt'], [7, 1, b2['5052'], 'amt']]},
    amt({'1111': b2['neben'], '5053': b2['5052']}, col='main'),
    {'op': 'fs', 'items': [[6, 'Solothurn, Bürgerspital'], [7, '01.01.'], [8, '31.12.'], [9, f(b2['km_total']), 'r']]},
    {'op': 'cs', 'items': [[7, 0, b2['tage'], 'amt', [0, 3]], [7, 0, b2['km_tag'], 'amt', [3, 6]]], 'size': 'small'},
    {'op': 'at', 'x_px': 2040, 'y_px': 1150, 'text': '0.75', 'align': 'right', 'max_w_mm': 7, 'key': 'kmansatz'},
]

# ---------------- 134 Weiterbildung (Hand Markus)
it = []
fi = []
for i, (dat, art, a1, a2) in enumerate(WB):
    fi += [[4 + 2 * i, dat], [5 + 2 * i, art]]
    if a1: it.append([i, 0, a1, 'amt'])
    if a2: it.append([i, 1, a2, 'amt'])
it += [[18, 0, wb['t1'], 'amt'], [18, 1, wb['t2'], 'amt'], [19, 1, wb['d2'], 'amt'], [20, 0, wb['s1'], 'amt'], [20, 1, wb['s2'], 'amt'],
       [21, 0, wb['5900'], 'amt'], [21, 1, wb['5901'], 'amt'], [22, 0, wb['5900'], 'amt'], [23, 0, wb['590'][0], 'amt'],
       [24, 0, wb['5902'], 'amt'], [24, 1, wb['5903'], 'amt'], [25, 0, wb['5902'], 'amt'], [26, 0, wb['590'][1], 'amt']]
pages['134/0'] = [names(), {'op': 'fs', 'items': fi}, {'op': 'cs', 'items': it}]

# ---------------- 136 Kinder / unterstützte Personen (Hand Claudia)
pages['136/0'] = [
    {'op': 'fs', 'items': [[0, 'Keller'], [1, 'Noah'], [2, 'FHNW Olten, Bachelor Betriebsökonomie'],
                           [4, 'Wyss'], [5, 'Lea'], [6, 'Kantonsschule Olten']]},
    {'op': 'cs', 'items': [[0, 0, '120505'], [0, 1, 6200, 'amt'], [1, 0, '160924'], [2, 0, '310727'],
                           [9, 0, '031110'], [10, 0, '170826'], [11, 0, '300630']]},
    {'op': 'cb', 'i': [0, 13]},
]
pages['136/1'] = [
    {'op': 'fs', 'items': [[0, 'Wyss'], [1, 'Mia'], [2, 'Primarschule Olten, Schulhaus Säli'],
                           [4, 'Wyss'], [5, 'Jan'], [6, 'Lehre Polymechaniker, Stahl Gerlafingen AG'],
                           [7, 'Studer Monika, Musterweg 14, 4600 Olten, 18.04.1972']]},
    {'op': 'cs', 'items': [[0, 0, '270615'], [3, 0, mia_betreuung['bezahlt'], 'amt'], [4, 0, mia_betreuung['verpfl'], 'amt'],
                           [6, 0, mia_betreuung['total'], 'amt'], [6, 1, mia_betreuung['total'], 'amt'],
                           [6, 2, mia_betreuung['total'], 'amt'],
                           [9, 0, '150808'], [10, 0, '090824'], [11, 0, '310728'],
                           [16, 0, jan['bis'], 'amt'], [16, 1, jan['ab'], 'amt']]},
    {'op': 'cb', 'i': [0, 14, 15, 24, 21, 22]},
]
pages['136/2'] = [
    {'op': 'fs', 'items': [[0, 'Keller'], [1, 'Thomas'], [2, 'Musterweg 9, 4702 Oensingen'],
                           [6, 'Studer'], [7, 'Monika'], [8, 'Musterweg 14, 4600 Olten'],
                           [12, 'Keller'], [13, 'Rosa'], [14, STR + ', ' + ORT]]},
    {'op': 'cs', 'items': [[0, 0, '090179'], [0, 1, thomas, 'amt'], [2, 0, '180472'], [2, 1, monika, 'amt'],
                           [4, 0, monika, 'amt'], [5, 0, '300144']]},
    {'op': 'cb', 'i': [1, 4]},
]

# ---------------- 137 Versicherungen / Säule 3a (Hand Markus)
pages['137/0'] = [
    names(),
    amt({'5401': KK, '5403': LEBEN, '5404': zins_spar, '5409': v['A'], '5419': v['A']}, col='main'),
    {'op': 'cb', 'i': 0},
    amt({'5420': v['5420'], '5422': v['5422'], '5429': v['B'], '5499': v['5499']}),
    amt({'5423': v['5423']}, col='main'),
]
pages['137/1'] = [
    names(),
    {'op': 'cs', 'items': [[0, 0, s3a['p1'], 'amt'], [0, 1, s3a['p1'], 'amt'], [1, 0, s3a['p2'], 'amt'], [1, 1, s3a['p2'], 'amt'],
                           [2, 0, '2025'], [2, 1, s3a['ek1'], 'amt'], [7, 0, s3a['ek1'], 'amt'],
                           [8, 0, '2025'], [8, 1, s3a['ek2'], 'amt'], [13, 0, s3a['ek2'], 'amt']]},
]

# ---------------- 140 Fragebogen Markus (kaufmännisch)
pages['140/0'] = [
    {'op': 'fs', 'items': [[0, P1['name']], [1, P1['vorname']], [2, STR], [3, ORT],
                           [4, 'Wyss Engineering'], [5, 'Olten'], [6, 'Ingenieurbüro Gebäudetechnik (Nebenerwerb)'],
                           [7, '01.01.2026'], [8, '31.12.2026'], [9, '31.12.2026'],
                           [10, f(s1['reingewinn']), 'r'], [11, f(s1['ertrag_g']), 'r'], [13, f(s1['privatanteile']), 'r'],
                           [26, f(s1['ahv']), 'r'], [29, f(s1['5']), 'r']]},
]
pages['140/1'] = [
    {'op': 'fs', 'items': [[0, f(s1['ertrag_g']), 'r'], [6, f(s1['7']), 'r'], [7, f(s1['8.1']), 'r'], [9, f(s1['8.3']), 'r'],
                           [10, f(s1['8.4']), 'r'], [12, f(s1['8.6']), 'r'], [13, f(s1['9.1']), 'r'], [15, f(s1['9.3']), 'r'],
                           [16, f(s1['8.6']), 'r'], [17, f(s1['8.4']), 'r'], [19, f(s1['9.3']), 'r'], [20, f(s1['10.5']), 'r']]},
]
pages['140/3'] = [
    {'op': 'ort_datum', 'text': ORT_DATUM, 'key': 'od140'},
    dict(op='sig_at', x_px=1700, y_px=3080, **SIG_S),
]
# ---------------- 141 Fragebogen Claudia (vereinfacht, Hand Claudia)
pages['141/0'] = [
    {'op': 'fs', 'items': [[0, P2['name']], [1, P2['vorname']], [2, STR], [3, ORT],
                           [4, 'Atelier Tonart Claudia Wyss'], [5, 'Olten'], [6, 'Keramikatelier, Kurse und Verkauf (Nebenerwerb)'],
                           [7, '01.01.2026'], [8, '31.12.2026'], [9, '31.12.2026']]},
]
pages['141/1'] = [
    {'op': 'fs', 'items': [[21, f(s2['bar']), 'r'], [22, f(s2['bank']), 'r'], [24, f(s2['natural']), 'r'],
                           [25, f(s2['kg_ende']), 'r'], [26, f(s2['kg_anf']), 'r'], [27, f(s2['1.5']), 'r'], [29, f(s2['1.7']), 'r'],
                           [30, f(s2['2.1']), 'r'], [31, f(s2['2.2']), 'r'], [32, f(s2['2.3']), 'r'], [33, f(s2['2.4']), 'r'],
                           [34, f(s2['2.5']), 'r'], [35, f(s2['2.6']), 'r'], [36, f(s2['2.7']), 'r'], [37, f(s2['3']), 'r']]},
]
pages['141/2'] = [
    {'op': 'fs', 'items': [[3, 'Honorar Projektwoche Kreisschule'], [4, f(s2['4.4']), 'r'], [5, f(s2['4.5']), 'r'],
                           [7, f(s2['5.2']), 'r'], [9, f(s2['5.4']), 'r'], [12, f(s2['auto_priv']), 'r'], [13, f(s2['5.7']), 'r'],
                           [14, f(s2['uebr_priv']), 'r'], [15, f(s2['5.8']), 'r'], [16, f(s2['5.9']), 'r'], [17, f(s2['5tot']), 'r'],
                           [18, f(s2['6']), 'r'], [26, f(s2['7.6']), 'r'],
                           [27, f(ab['anf']), 'r'], [31, f(ab['anf']), 'r'], [32, f(ab['neu']), 'r'], [36, f(ab['neu']), 'r'],
                           [37, f(ab['zt']), 'r'], [41, f(ab['zt']), 'r'], [47, f(ab['zt']), 'r'], [51, f(ab['zt']), 'r'],
                           [52, f(ab['abschr']), 'r'], [56, f(ab['abschr']), 'r'], [57, f(ab['ende']), 'r'], [61, f(ab['ende']), 'r'],
                           [62, f(s2['9']['kasse']), 'r'], [63, f(s2['9']['kg']), 'r'], [65, f(s2['9']['vorrat']), 'r'],
                           [67, f(s2['9']['masch']), 'r'], [71, f(s2['9.9']), 'r'],
                           [72, f(s2['9.9']), 'r'], [75, f(s2['10.4']), 'r'], [76, f(s2['10.5']), 'r']]},
]
pages['141/3'] = [
    {'op': 'ort_datum', 'text': ORT_DATUM, 'key': 'od141'},
    dict(op='sig_at', x_px=1700, y_px=3080, **SIG_A),
]

# ---------------- 156 Erbengemeinschaft (Hand Markus, als Vertreter)
pages['156/0'] = [
    {'op': 'fs', 'items': [[0, '2026'], [1, 'Erbengemeinschaft Wyss Elsa, Musterweg 3, 4632 Trimbach'],
                           [2, 'Wyss Markus, Musterstrasse 85, 4600 Olten'],
                           [5, f(eg['bargeld'][0]), 'r'], [6, f(eg['bargeld'][1]), 'r'], [7, f(eg['ws'][0]), 'r'], [8, f(eg['ws'][1]), 'r'],
                           [13, f(eg['schulden'][0]), 'r'], [14, f(eg['schulden'][1]), 'r'],
                           [15, f(eg['netto_v'][0]), 'r'], [16, f(eg['netto_v'][1]), 'r'],
                           [19, f(eg['ertr_ws'][0]), 'r'], [20, f(eg['ertr_ws'][1]), 'r'],
                           [21, f(eg['andere'][0]), 'r'], [22, f(eg['andere'][1]), 'r'],
                           [27, f(eg['vvk'][0]), 'r'], [28, f(eg['vvk'][1]), 'r'],
                           [31, f(eg['netto_e'][0]), 'r'], [32, f(eg['netto_e'][1]), 'r'],
                           [33, 'Wyss Hans'], [34, 'Trimbach'], [35, '1/2'],
                           [36, 'Wyss Markus'], [37, 'Olten'], [38, '1/4'],
                           [39, 'Brunner-Wyss Ruth'], [40, 'Aarau'], [41, '1/4'],
                           [51, ORT_DATUM]]},
    {'op': 'cs', 'items': [[0, 0, '140225'], [1, 0, '140225'], [2, 0, '140225']]},
    dict(op='sig_at', x_px=1000, y_px=3172, **SIG_S),
]

# ---------------- 184 Schulden / Zuwendungen (Hand Markus)
fi, it = [], []
for i, (gl, s_, z_) in enumerate(SCHULDEN):
    fi.append([4 + i, gl]); it += [[i, 0, s_, 'amt'], [i, 1, z_, 'amt']]
it += [[13, 0, sch['s'], 'amt'], [13, 1, sch['z'], 'amt']]
pages['184/0'] = [names(), {'op': 'fs', 'items': fi}, {'op': 'cs', 'items': it}]
fi, it = [], []
for i, (d_, n_, b_) in enumerate(SPENDEN):
    fi += [[4 + 2 * i, d_], [5 + 2 * i, n_]]; it.append([i, 0, b_, 'amt'])
it.append([18, 0, spenden, 'amt'])
for i, (d_, n_, b_) in enumerate(PARTEIEN):
    fi += [[40 + 2 * i, d_], [41 + 2 * i, n_]]; it.append([19 + i, 0, b_, 'amt'])
it.append([26, 0, parteien, 'amt'])
pages['184/1'] = [names(), {'op': 'fs', 'items': fi}, {'op': 'cs', 'items': it}]

# ---------------- 185 Liegenschaft (Hand Markus)
pages['185/0'] = [
    {'op': 'fs', 'items': [[0, 'Wyss Markus und Claudia, je zur Hälfte'], [2, STR], [3, 'Photovoltaikanlage']]},
    {'op': 'cs', 'items': [[0, 0, 'Olten'], [0, 1, 'SO'], [1, 0, '4127'], [1, 1, '1987'], [13, 0, '10'], [13, 1, '63']]},
    {'op': 'cb', 'i': [4, 3]},
    amt({z: L[z] for z in ('7500', '7505', '7506', '7509', '7510', '7515', '7519')}, col='main'),
    amt({'4300': L['4300'], '4309': L['4309'], '4310': (L['4310'],) * 2, '4319': L['4319'], '4329': L['4329'],
         '4335': L['4335'], '4339': L['4339']}),
]
fi = []
for i, (bez, zi, lage, mz, hz, nk) in enumerate(MIETER):
    fi += [[6 * i, bez], [6 * i + 3, f(mz), 'r']]
    if zi: fi.append([6 * i + 1, zi])
    if lage: fi.append([6 * i + 2, lage])
    if hz: fi.append([6 * i + 4, f(hz), 'r'])
    if nk: fi.append([6 * i + 5, f(nk), 'r'])
it = [[i, 0, m[3] + m[4] + m[5], 'amt'] for i, m in enumerate(MIETER)]
for i, (d_, firma, arbeit, b_) in enumerate(KOSTEN):
    fi += [[39 + 3 * i, d_], [40 + 3 * i, firma], [41 + 3 * i, arbeit]]; it.append([9 + i, 0, b_, 'amt'])
for i, (d_, txt, b_) in enumerate(ENERGIE):
    fi += [[63 + 2 * i, d_], [64 + 2 * i, txt]]; it.append([23 + i, 0, b_, 'amt'])
pages['185/1'] = [
    {'op': 'fs', 'items': fi}, {'op': 'cs', 'items': it},
    amt({z: L[z] for z in ('4340', '4345', '4349', '4360', '4365', '4369', '4370', '4375', '4395', '4399')}, col='main'),
]

# ---------------- 190 Behinderung / Krankheit (Hand Claudia)
pages['190/0'] = [
    names(),
    {'op': 'fs', 'items': [[4, 'Wyss'], [5, 'Mia'], [6, 'Olten'], [7, 'hochgradige Schwerhörigkeit']] +
                          [[16 + i, b[1]] for i, b in enumerate(BEH)]},
    amt({**{b[0]: b[2] for b in BEH}, '5659': beh['A'], '5660': beh['B'], '5669': beh['B'], '5670': beh['A'], '5671': beh['B'],
         '5672': beh['5672'], '5679': beh['5679']}, col='main'),
]
pages['190/1'] = [
    names(),
    {'op': 'fs', 'items': [[4, 'Wyss'], [5, 'Markus'], [6, 'Olten'], [7, 'Wyss'], [8, 'Claudia'], [9, 'Olten'],
                           [10, 'Wyss'], [11, 'Lea'], [12, 'Olten']] + [[13 + i, k[1]] for i, k in enumerate(KRANK)]},
    amt({**{k[0]: k[2] for k in KRANK}, '6209': kr['A'], '6210': kr['B'], '6219': kr['B'], '6220': kr['A'], '6225': kr['B'],
         '6229': kr['6229']}, col='main'),
    amt({'6230': kr['6230'], '6235': kr['6235'], '6239': kr['6239']}),
]

FORMS = [('110', 4, True), ('160', 4, True), ('163', 4, True), ('130', 2, False), ('131', 2, False), ('134', 1, False),
         ('136', 3, False), ('137', 2, False), ('140', 4, True), ('141', 4, True), ('156', 1, False), ('184', 2, False),
         ('185', 2, False), ('190', 2, False)]
forms = []
for fid, n, a3 in FORMS:
    e = {'id': fid, 'pdf': f'forms/SO2026/{fid}.pdf', 'pages': n}
    if a3:
        e.update(a3_pdf=f'forms/SO2026/{fid}_a3.pdf', imposition=[[3, 0], [1, 2]])
    if fid == '110':
        e['overlay_pdf'] = None
    forms.append(e)

reroll_path = os.path.join(HERE, 'beispiel_2026_ehepaar_reroll.json')
reroll = json.load(open(reroll_path)) if os.path.exists(reroll_path) else {}
case = {
    'name': 'Beispielfall 2026 Ehepaar, maximal, alle Beilagen (fiktive Personen)',
    'output_name': 'STE2026_Beispiel_Ehepaar',
    'geometry': 'forms/SO2026/geom.json',
    'model_dir': 'model',
    'hands': {'S': {'style': 0, 'seeds': [21, 22, 23], 'text_cap_mm': 2.75, 'comb_cap_mm': 3.1, 'small_cap_mm': 2.6},
              'A': {'style': 5, 'seeds': [31, 32, 33], 'text_cap_mm': 2.6, 'comb_cap_mm': 3.0, 'small_cap_mm': 2.5}},
    'default_hand': 'S',
    'page_hand': {'131': 'A', '136': 'A', '141': 'A', '190': 'A'},
    'ink_rgb': [28, 48, 128],
    'duplex': True,
    'forms': forms,
    'reroll': reroll,
    'pages': pages,
}
json.dump(case, open(os.path.join(PKG, 'cases', 'beispiel_2026_ehepaar.json'), 'w'), ensure_ascii=False, indent=1)

# ------------------------------------------------------------ Soll-Werte-Liste
lines = ['# Soll-Werte Beispielfall 2026 Ehepaar (maximal)', '', 'Staat / Bund wo zwei Werte; CHF ohne Rappen.', '']
cur = None
for (form, z), (v_, t) in V.items():
    if form != cur:
        lines += ['', f'## {form}', '', '| Ziffer | Wert |', '|---|---:|']; cur = form
    lines.append(f'| {z} | {fmt(v_)} |')
lines += ['', '## Prüfpunkte', ''] + [f'- {n}' for n in NOTES]
OUT = os.path.join(PKG, 'out', 'beispiel_2026_ehepaar'); os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, 'soll_werte.md'), 'w').write('\n'.join(lines) + '\n')
json.dump({f'{a}|{b}': c[0] for (a, b), c in V.items()}, open(os.path.join(OUT, 'werte.json'), 'w'), indent=1, default=list)
print('\n'.join(lines))
