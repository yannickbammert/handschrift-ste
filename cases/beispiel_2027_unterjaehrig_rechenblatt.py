"""Beispielfall 2027 UNTERJÄHRIG (fiktive Personen Frey Daniel & Nora, Bellach; Wegzug nach Portugal per 30.09.2027).
Echte Test-Identitäten (z. B. aus einer NEST-ABN) gehören in cases/local/beispiel_2027_unterjaehrig.json (DATENSCHUTZ.md).
Rechenblatt (Werte nach Wegleitung 2026 + Kurzwegleitung 2027 VA) + Falldatei + Soll-Werte.

    python cases/beispiel_2027_unterjaehrig_rechenblatt.py  -> cases/beispiel_2027_unterjaehrig.json, out/.../soll_werte.md

Regeln unterjährig (Kurzwegleitung 2027 VA): Pauschal- und Maximalabzüge auf die Dauer der Steuerpflicht kürzen (9/12);
Sozialabzüge voll einsetzen (anteilige Gewährung durch die Veranlagungsbehörde); Vermögen per Ende Steuerpflicht;
Kapitalisierungssatz Ertragswert = Satz der Vorperiode 2026 (0,09). Säule 3a 2027 max. 7'373 (nicht gekürzt).
"""
import json, os, math

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
R = lambda x: int(math.floor(x + 0.5))
f = lambda v: f"{v:,}".replace(',', "'")
PR = 9 / 12                                       # Dauer der Steuerpflicht 01.01.–30.09.2027
K = lambda x: R(x * PR)                           # Pauschal-/Maximalbetrag gekürzt
V, NOTES = {}, []


def soll(form, z, v):
    V[(form, str(z))] = v


# ============================================================ Stammdaten (PersID/AHV/Adresse aus der ABN)
P1 = dict(name='Frey', vorname='Daniel', geb='07.05.1979', persid='99000301',
          beruf='Software-Architekt', ag='Tschudin Medical AG', ao='Bern')
P2 = dict(name='Frey', vorname='Nora', geb='19.11.1983', persid='99000302',
          beruf='Physiotherapeutin', ag='Physio Weissenstein GmbH', ao='Grenchen')
STR, ORT = 'Musterstrasse 12', '4512 Bellach'
IBAN = 'CH93 0076 2011 6238 5295 7'
ORT_DATUM = 'Lissabon, 12.11.2027'
PCT = 10.02                                       # Mietwert Bellach = Gemeindegruppe II

# ============================================================ 130 / 131 Berufsauslagen (9 Monate)
b1 = dict(abo=3580, rueck=830, velo=700, tage=128, nettolohn=96750)
b1['5000'] = b1['abo'] - b1['rueck']              # Jahresabo, bei Wegzug anteilig zurückerstattet
b1['5001'] = K(b1['velo'])
b1['5009'] = (min(K(7300), b1['5000'] + b1['5001']), min(K(3300), b1['5000'] + b1['5001']))
b1['5010'] = min(K(1600), R(b1['tage'] * 7.5))   # verbilligte Verpflegung (Personalrestaurant)
b1['5040'] = min(K(4000), max(K(2000), R(0.03 * b1['nettolohn'])))
b1['5049'] = tuple(b1['5009'][i] + b1['5010'] + b1['5040'] for i in (0, 1))
b2 = dict(tage=105, km_tag=36, nettolohn=41400, neben=2250)
b2['km_total'] = b2['tage'] * b2['km_tag']
b2['5052'] = R(b2['km_total'] * 0.75)
b2['5059'] = (min(K(7300), b2['5052']), min(K(3300), b2['5052']))
b2['5090'] = min(K(4000), max(K(2000), R(0.03 * b2['nettolohn'])))
b2['5095'] = min(b2['neben'], min(K(2400), max(K(800), R(0.2 * b2['neben']))))
b2['5099'] = tuple(b2['5059'][i] + b2['5090'] + b2['5095'] for i in (0, 1))
NOTES += [f"130: Abo 3'580 − Rückerstattung 830 bei Wegzug = 2'750; Velo 700 × 9/12 = 525; Bund-Maximum 3'300 × 9/12 = 2'475 greift.",
          f"130/131: übrige Berufskosten 3 %, Minimum 2'000 × 9/12 = 1'500 (Nora: 3 % = {f(R(0.03 * 41400))} → 1'500); "
          f"Nebenerwerb 20 % = 450 < Minimum 800 × 9/12 = 600 → 600.",
          f"131: Auto {f(b2['km_total'])} km × 0.75 = {f(b2['5052'])}; Bund-Maximum 2'475 greift."]

# ============================================================ 136 Kinder / unterstützte Person
noel = dict(bezahlt=6480, verpfl=114 * 5)
noel['total'] = min(K(25900), noel['bezahlt'] - noel['verpfl'])
lina_alim = 9 * 650                               # erhaltene Kinderalimente (Vater von Lina), Jan.–Sep.
heidi = 4500                                      # Unterstützung Mutter von Daniel

# ============================================================ 137 Versicherungen / Säule 3a
s3a = dict(p1=7373, p2=7373, ek1=3000)            # 3a 2027 max. 7'373; Einkauf Lückenjahr 2025 (P1)
KK = 13860

# ============================================================ 160 WV per 30.09.2027 (+ 163 DA-1)
WV = [  # code, nenn, valor, bez, eroeffnung, verfall, sw, A, B, vvk
    ('', '', '', 'Valiant Privat Daniel', '', '', 18420, None, 4, None),
    ('', '', '', 'Valiant Sparkonto Nora', '', '300927', 0, 512, None, None),
    ('', '', '', 'Jugendsparkonto Lina', '', '', 3940, None, 9, None),
    ('', '', '', 'Jugendsparkonto Noel', '', '', 2210, None, 5, None),
    ('', '', '', 'Millennium BCP Lissabon', '010927', '', 268800, None, 0, None),
    ('', '60', '12688156', 'Swiss Re AG N', '', '', 7380, 414, None, None),
    ('', '30', '1203204', 'Roche Holding GS', '', '', 8460, 291, None, None),
    ('', '50', '1213853', 'Swisscom AG N', '', '', 26950, 1100, None, None),
    ('', '', '', 'Depotgebühren Valiant', '', '', None, None, None, 285),
]
DA1 = [('US', '45', '908440', 'Apple Inc', '', '', 9180, 41, 15),
       ('NL', '12', '243358', 'ASML Holding NV', '', '', 7920, 74, 15),
       ('DE', '40', '827766', 'Siemens AG', '', '', 7360, 186, 15)]
assert all(len(r[3]) <= 26 for r in WV), [r[3] for r in WV if len(r[3]) > 26]
da1 = []
for st, n, val, bez, zu, ab_, sw, br, pct in DA1:
    da1.append(dict(st=st, n=n, val=val, bez=bez, zu=zu, sw=sw, br=br, pct=pct, pa=R(br * pct / 100),
                    usa=R(br * 0.15) if st == 'US' else None))
da1_tot = dict(sw=sum(d['sw'] for d in da1), br=sum(d['br'] for d in da1), pa=sum(d['pa'] for d in da1),
               usa=sum(d['usa'] or 0 for d in da1))
w = {'7020': sum(r[6] or 0 for r in WV) + da1_tot['sw'], '3015': sum(r[7] or 0 for r in WV),
     '3016': sum(r[8] or 0 for r in WV) + da1_tot['br'], 'vvk': sum(r[9] or 0 for r in WV)}
w['7000'] = w['7020']; w['3000'] = w['3015']; w['3001'] = w['3016']; w['3009'] = w['3000'] + w['3001']
w['7001'] = R(w['3009'] * 100 / 0.09)
w['7009'] = w['7000'] + w['7001']; w['7010'] = R(w['7009'] / 2)
w['3010'] = f"{w['3000'] * 0.35:.2f}"
w['3011'] = da1_tot['usa']; w['3012'] = da1_tot['pa']
assert w['7000'] == sum(r[6] or 0 for r in WV) + da1_tot['sw']
ZINS_SPAR = sum((r[7] or 0) + (r[8] or 0) for r in WV if 'konto' in r[3].lower() or 'BCP' in r[3])
NOTES += [f"WV per 30.09.2027 (Ende Steuerpflicht). Sparkonto Nora bei Wegzug saldiert (Zins 512 mit VSt → A, Rückforderung "
          f"nur dank Saldierung). Verkaufserlös Wohnung auf Konto in Lissabon (ab 01.09.2027).",
          f"WV: 7001 = {f(w['3009'])} × 100 : 0,09 (Satz der Vorperiode 2026) = {f(w['7001'])} → 700 = 7000."]

# ============================================================ 185 Eigentumswohnung Musterstrasse 12 (verkauft 30.09.2027)
L = {'7500': 228000, '7505': 0, '7506': 0}
L['7509'] = L['7500']; L['7519'] = L['7509']
assert L['7519'] <= 240000
mw = L['7519'] * PCT / 100 * PR
L['4300'] = (R(mw), R(mw * 1.25)); L['4309'] = L['4300']
L['4319'] = L['4309']; L['4329'] = L['4319']
KOSTEN = [('21.01.27', 'Elektro Studer AG, Bellach', 'Ersatz Geschirrspüler', 1650),
          ('03.03.27', 'STWEG Musterstrasse 12', 'Einlage Erneuerungsfonds', 1800),
          ('14.05.27', 'Sanitär Kunz AG, Solothurn', 'Ersatz Armaturen Bad', 980),
          ('30.06.27', 'Immo Verwaltung Muster AG, Solothurn', 'Verwaltungskosten STWE', 1350)]
L['4360'] = sum(k[3] for k in KOSTEN); L['4365'] = 0; L['4369'] = L['4360']
L['4370'] = 420; L['4375'] = 510
L['4399'] = L['4369'] + L['4370'] + L['4375']
L['pauschal'] = tuple(R(0.2 * L['4319'][i]) for i in (0, 1))
L['4335'] = tuple(max(L['4399'], L['pauschal'][i]) for i in (0, 1))
L['4339'] = tuple(L['4329'][i] - L['4335'][i] for i in (0, 1))
NOTES += [f"185: Mietwert 10,02 % (Bellach, Gruppe II) von {f(L['7519'])} × 9/12 = {f(L['4300'][0])}, Bund × 1,25 = {f(L['4300'][1])}. "
          f"Wohnung verkauft 30.09.2027 (Grundstückgewinn separat) → 750 = 0.",
          f"185: effektive Kosten {f(L['4399'])}, Pauschale 20 % {f(L['pauschal'][0])} / {f(L['pauschal'][1])} → "
          f"Staat {'effektiv' if L['4335'][0] == L['4399'] else 'Pauschale'}, Bund {'effektiv' if L['4335'][1] == L['4399'] else 'Pauschale'}."]

# ============================================================ 184 Schulden / Zuwendungen
SCHULDEN = [('Valiant Bank AG, 3001 Bern (Hypothek, zurückbezahlt 30.09.2027)', 0, 5760),
            ('Frey Martin, Musterweg 8, 4500 Solothurn (Darlehen)', 25000, 375)]
sch = dict(s=sum(x[1] for x in SCHULDEN), z=sum(x[2] for x in SCHULDEN))
SPENDEN = [('10.02.27', 'Ärzte ohne Grenzen, Genf', 300), ('08.05.27', 'Pro Juventute, Zürich', 200),
           ('19.08.27', 'Schweizer Berghilfe, Adliswil', 500)]
PARTEIEN = [('15.03.27', 'GLP Kanton Solothurn, Solothurn', 300)]
spenden = sum(x[2] for x in SPENDEN); parteien = sum(x[2] for x in PARTEIEN)

# ============================================================ 134 Weiterbildung
WB = [('16.01.27', 'Zertifikat Cloud Architecture, Bern', 2200, None),
      ('05.03.27', 'Weiterbildung Manuelle Therapie, Zürich', None, 4800)]
wb = dict(t1=2200, t2=4800)
wb['5900'] = min(K(12400), wb['t1']); wb['5901'] = min(K(12400), wb['t2'])
wb['5902'] = min(K(13100), wb['t1']); wb['5903'] = min(K(13100), wb['t2'])
wb['590'] = (wb['5900'] + wb['5901'], wb['5902'] + wb['5903'])

# ============================================================ 191 Krankheitskosten
KRANK = [('6200', 'Zahnarzt Dr. Meier, Bellach (Nora)', 3250), ('6201', 'Kieferorthopädie Lina, Dr. Roth, Solothurn', 4900),
         ('6202', 'Franchise und Selbstbehalte KK', 2840), ('6203', 'Brille Daniel, Optik Gerber, Solothurn', 690)]
kr = dict(A=sum(x[2] for x in KRANK), B=1200)
kr['6229'] = kr['A'] - kr['B']

# ============================================================ 110 Einkommen
E = {'100': b1['nettolohn'], '101': b2['nettolohn'], '111': b2['neben'], '300': w['3009'], '320': lina_alim}
E['400'] = sum(E.values()); E['410'] = (E['400'], E['400'])
E['430'] = L['4339']
E['499'] = tuple(E['410'][i] + E['430'][i] for i in (0, 1))

# ============================================================ 110 Abzüge
D = {'500': b1['5049'], '501': b2['5099'], '510': (sch['z'],) * 2,
     '530': (s3a['p1'],) * 2, '531': (s3a['p2'],) * 2, '532': (s3a['ek1'],) * 2}
v = dict(A=KK + ZINS_SPAR)
v['5420'] = (K(5200), K(3700)); v['5422'] = (2 * K(700),) * 2; v['5423'] = K(700)
v['B'] = (v['5420'][0] + v['5422'][0], v['5420'][1] + v['5422'][1] + v['5423'])
v['5499'] = (min(v['A'], v['B'][0]), min(v['A'], v['B'][1]))
D['540'] = v['5499']
D['550'] = (20000, 20000)
D['560'] = (w['vvk'],) * 2
D['570'] = (noel['total'],) * 2
D['585'] = (min(K(20700), parteien), min(K(10600), parteien))
D['590'] = wb['590']
erw2 = b2['nettolohn'] + b2['neben'] - b2['5099'][1] - s3a['p2']
D['595'] = (K(1000), min(K(14100), max(K(8600), R(0.5 * erw2))))
D['599'] = tuple(sum(D[z][i] for z in D) for i in (0, 1))
NOTES += [f"540: Versicherungsabzug gekürzt (5'200/3'700 + 2 × 700 + Bund 700 unterstützte Person) × 9/12; A = {f(v['A'])} > B.",
          f"595: Staat 1'000 × 9/12 = 750; Bund 50 % von {f(erw2)} = {f(R(0.5 * erw2))}, Rahmen 8'600–14'100 × 9/12 = 6'450–10'575."]

C = {'600': E['499'], '605': D['599']}
C['609'] = tuple(C['600'][i] - C['605'][i] for i in (0, 1))
C['610'] = tuple(min(spenden, R(0.2 * C['609'][i])) for i in (0, 1))
kr['6230'] = (kr['6229'],) * 2
kr['6235'] = tuple(R(0.05 * C['609'][i]) for i in (0, 1))
kr['6239'] = tuple(max(0, kr['6230'][i] - kr['6235'][i]) for i in (0, 1))
C['620'] = kr['6239']
C['629'] = tuple(C['609'][i] - C['610'][i] - C['620'][i] for i in (0, 1))
C['630'] = (2 * 9300, 2 * 6800); C['635'] = (2100, 6800); C['650'] = 2800
C['690'] = (C['629'][0] - C['630'][0] - C['635'][0], C['629'][1] - C['630'][1] - C['635'][1] - C['650'])
C['699'] = C['690']
NOTES.append("630/635/650/910/930: Sozialabzüge voll eingesetzt; die anteilige Gewährung nimmt die Veranlagungsbehörde vor.")

# ============================================================ 110 Vermögen per 30.09.2027
LV = [('Helvetia Leben', '2015', '2040', "80'000", 31200)]
AUTOS = [('Skoda Octavia', 38000, 2022)]
auto_sw = lambda p, j: R(p * 0.5 * 0.5 ** (2027 - j))
VM = {'700': min(w['7000'], w['7010']), '710': sum(x[4] for x in LV), '730': sum(auto_sw(p, j) for _, p, j in AUTOS),
      '740': 9850, '750': 0}
VM['799'] = sum(VM.values())
VM['800'] = sch['s']
VM['900'] = VM['799'] - VM['800']
VM['910'] = 100000; VM['930'] = 3 * 20000
VM['990'] = VM['900'] - VM['910'] - VM['930']; VM['999'] = VM['990']

# ------------------------------------------------------------ Soll-Werte
for z, v_ in E.items(): soll('110 S.2', z, v_)
for z, v_ in list(D.items()) + list(C.items()): soll('110 S.3', z, v_)
for z, v_ in VM.items(): soll('110 S.4', z, v_)
for z in ('7000', '7001', '7009', '7010', '3000', '3001', '3009', '3010', '3011', '3012'): soll('160 S.1', z, w[z])
soll('160 S.3', '7020', w['7020']); soll('160 S.3', '3015', w['3015']); soll('160 S.3', '3016', w['3016'])
soll('160 S.3', 'VVK → 560', w['vvk'])
soll('163', 'Total Steuerwert', da1_tot['sw']); soll('163', 'Total Bruttoertrag', da1_tot['br'])
soll('163', 'Pauschale Steueranrechnung → 3012', da1_tot['pa']); soll('163', 'Rückbehalt USA → 3011', da1_tot['usa'])
for z in ('5000', '5001', '5009', '5010', '5040', '5049'): soll('130', z, b1[z])
for z in ('5052', '5059', '5090', '5095', '5099'): soll('131', z, b2[z])
for z in ('5900', '5901', '5902', '5903', '590'): soll('134', z, wb[z])
soll('136', 'Drittbetreuung Noel → 570', noel['total']); soll('136', 'Alimente Lina erhalten → 320', lina_alim)
soll('136', 'Unterstützung Frey Heidi', heidi)
soll('137', '5409/5419 (A)', v['A']); soll('137', '5429 (B)', v['B']); soll('137', '5499', v['5499']); soll('137', '532', s3a['ek1'])
soll('184', 'Schulden → 800', sch['s']); soll('184', 'Zinsen → 510', sch['z']); soll('184', 'Spenden → 610', spenden)
soll('184', 'Parteien → 585', parteien)
for z in ('7509', '7519', '4300', '4319', '4335', '4339', '4360', '4369', '4399'): soll('185', z, L[z])
for z in ('6229', '6235', '6239'): soll('191', z, kr[z])


def fmt(v_):
    if isinstance(v_, tuple):
        return ' / '.join(f(x) if isinstance(x, int) else str(x) for x in v_)
    return f(v_) if isinstance(v_, int) else str(v_)


# ============================================================ Falldatei
def amt(pairs, col=None):
    o = {'op': 'amounts', 'values': {z: (list(v_) if isinstance(v_, tuple) else v_) for z, v_ in pairs.items()}}
    if col: o['col'] = col
    return o


def names():
    return {'op': 'fs', 'items': [[0, P1['name']], [1, P1['vorname']], [2, P2['name']], [3, P2['vorname']]]}


G = json.load(open(os.path.join(PKG, 'forms', 'SO2027_VA', 'geom.json')))
_wd = {w_['text']: w_ for w_ in G['131/0']['words'] if w_['text'] in ('Mo', 'Di', 'Mi') and 560 < w_['top'] < 610}
WOCHENTAGE = [[round((_wd[d]['x0'] + _wd[d]['x1']) / 2), round(_wd[d]['bottom'] + 24)] for d in ('Mo', 'Di', 'Mi')]
SIG_S = {'text': 'DFrey', 'seed': 43, 'style': 9}
SIG_A = {'text': 'NFrey', 'seed': 59, 'style': 7}
pages = {}

pages['110/0'] = [
    {'op': 'cs', 'items': [[0, 0, '010127'], [1, 0, '300927'], [2, 0, IBAN.replace(' ', '')], [3, 0, '0320001754'],
                           [3, 1, '0310007240']]},
    {'op': 'fs', 'items': [[4, P1['geb']], [5, P2['geb']], [7, P1['beruf']], [8, P2['beruf']], [9, P1['ag']], [10, P2['ag']],
                           [11, P1['ao']], [12, P2['ao']], [13, 'd.frey@example.com'],
                           [14, 'Wegzug nach Portugal (Lissabon) per 30.09.2027. Eigentumswohnung Musterstrasse 12 per'],
                           [15, '30.09.2027 verkauft. Vertreter in der Schweiz: Frey Martin, Musterweg 8, 4500 Solothurn.']]},
    {'op': 'cb', 'i': 1},
]
pages['110/1'] = [
    amt({z: E[z] for z in ('100', '101', '111', '300', '320', '400')}, col='main'),
    amt({'410': E['410'], '430': E['430'], '499': E['499']}),
]
pages['110/2'] = [
    amt({z: D[z] for z in D if z != '599'}),
    amt({'599': D['599'], '600': C['600'], '605': C['605'], '609': C['609'], '610': C['610'], '620': C['620'],
         '629': C['629'], '630': C['630'], '635': C['635'], '690': C['690'], '699': C['699']}),
    amt({'650': C['650']}, col='main'),
]
pages['110/3'] = [
    amt({z: VM[z] for z in VM if z != '750'}, col='main'),
    {'op': 'fs', 'items': [[0, LV[0][0]], [1, LV[0][1]], [2, LV[0][2]], [3, LV[0][3], 'r'], [4, f(LV[0][4]), 'r'],
                           [25, f(VM['710']), 'r'], [26, AUTOS[0][0]], [27, f(AUTOS[0][1]), 'r'], [28, str(AUTOS[0][2])],
                           [32, 'Ethereum 2.5 ETH (ertragslos), Bargeld']]},
    {'op': 'ort_datum', 'text': ORT_DATUM, 'key': 'od110'},
    dict(op='signature', person=1, **SIG_S),
    dict(op='signature', person=2, hand='A', **SIG_A),
]

wv_rows = []
for code, nenn, val, bez, er, ve, sw, A, B, vvk in WV:
    r = {'bezeichnung': bez}
    for k_, v_ in (('code', code), ('nennwert', nenn), ('valor', val), ('eroeffnung', er), ('verfall', ve)):
        if v_: r[k_] = v_
    for k_, v_ in (('steuerwert', sw), ('A', A), ('B', B), ('vvk', vvk)):
        if v_ is not None: r[k_] = v_
    wv_rows.append(r)
pages['160/0'] = [
    {'op': 'after_word', 'word': 'PersID', 'text': P1['persid'], 'dx_px': 60, 'dy_px': -6, 'key': 'wv_persid'},
    {'op': 'lines', 'x_px': 1365, 'y_px': 735, 'dy_px': 56, 'texts': ['Frey Daniel und Nora', STR, ORT], 'key': 'wv_adr'},
    {'op': 'fs', 'items': [[0, 'Bellach'], [1, 'Bellach']]},
    {'op': 'at', 'x_px': 1318, 'y_px': 1378, 'text': 'SO', 'key': 'wv_kt1'},
    {'op': 'at', 'x_px': 2272, 'y_px': 1378, 'text': 'SO', 'key': 'wv_kt2'},
    amt({z: w[z] for z in ('7000', '7001', '7009', '7010', '3000', '3001', '3009', '3011', '3012')}, col='main'),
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
    {'op': 'cb', 'i': [0, 5]},
    {'op': 'cs', 'items': [[0, 0, '0302'], [0, 1, 20000, 'amt']]},
    {'op': 'fs', 'items': [[1, 'Frey Martin und Ruth, Musterweg 8, 4500 Solothurn (Eltern von Daniel)']]},
    {'op': 'ort_datum', 'text': ORT_DATUM, 'key': 'od160'},
    dict(op='signature', person=1, **SIG_S),
    dict(op='signature', person=2, hand='A', **SIG_A),
]
pages['163/0'] = [
    {'op': 'fs', 'items': [[0, P1['persid']], [1, 'Bellach'], [2, P1['name']], [3, P1['vorname']], [4, P2['name']], [5, P2['vorname']]]},
    {'op': 'cb', 'i': [0, 6, 12]},
    {'op': 'ort_datum', 'text': ORT_DATUM, 'key': 'od163'},
    dict(op='signature', person=1, **SIG_S),
    dict(op='signature', person=2, hand='A', **SIG_A),
]
it1, it2 = [], []
for i, d in enumerate(da1):
    it1 += [[i, 0, d['st']], [i, 1, d['n'], 'r'], [i, 2, d['val'], 'r'], [i, 3, d['bez']]]
    it2 += [[i, 1, d['sw'], 'amt'], [i, 2, d['br'], 'amt'], [i, 3, str(d['pct']), 'r'], [i, 4, d['pa'], 'amt']]
    if d['usa'] is not None:
        it2.append([i, 5, d['usa'], 'amt'])
it2 += [[33, 0, da1_tot['sw'], 'amt'], [33, 1, da1_tot['br'], 'amt'], [33, 2, da1_tot['pa'], 'amt'], [33, 3, da1_tot['usa'], 'amt']]
pages['163/1'] = [{'op': 'cs', 'items': it1}]
pages['163/2'] = [{'op': 'cs', 'items': it2}]

pages['130/0'] = [
    {'op': 'fs', 'items': [[0, P1['name']], [1, P1['vorname']], [2, STR], [3, ORT]]},
    {'op': 'cs', 'items': [[0, 0, '100', 'r'], [1, 0, '32', 'r']], 'size': 'small'},
    amt({'5000': (b1['5000'],) * 2, '5001': (b1['5001'],) * 2, '5009': b1['5009'], '5010': (b1['5010'],) * 2,
         '5040': (b1['5040'],) * 2, '5049': b1['5049']}),
]
pages['131/0'] = [
    {'op': 'fs', 'items': [[0, P2['name']], [1, P2['vorname']], [2, STR], [3, ORT]]},
    {'op': 'cs', 'items': [[0, 0, '60', 'r']], 'size': 'small'},
    {'op': 'xat', 'at': WOCHENTAGE, 'size_mm': 1.9},
    {'op': 'cb', 'i': 0},
    amt({'5052': (b2['5052'],) * 2, '5059': b2['5059'], '5090': (b2['5090'],) * 2, '5095': (b2['5095'],) * 2, '5099': b2['5099']}),
]
pages['131/1'] = [
    {'op': 'f', 'i': 0, 'text': 'Volkshochschule Solothurn (Kurse Rückengymnastik)'},
    {'op': 'cs', 'items': [[0, 0, b2['neben'], 'amt'], [7, 1, b2['5052'], 'amt']]},
    amt({'1111': b2['neben'], '5053': b2['5052']}, col='main'),
    {'op': 'fs', 'items': [[6, 'Grenchen, Praxis Weissenstein'], [7, '01.01.'], [8, '30.09.'], [9, f(b2['km_total']), 'r']]},
    {'op': 'cs', 'items': [[7, 0, b2['tage'], 'amt', [0, 3]], [7, 0, b2['km_tag'], 'amt', [3, 6]]], 'size': 'small'},
    {'op': 'at', 'x_px': 2040, 'y_px': 1150, 'text': '0.75', 'align': 'right', 'max_w_mm': 7, 'key': 'kmansatz'},
]

fi, it = [], []
for i, (dat, art, a1, a2) in enumerate(WB):
    fi += [[4 + 2 * i, dat], [5 + 2 * i, art]]
    if a1: it.append([i, 0, a1, 'amt'])
    if a2: it.append([i, 1, a2, 'amt'])
it += [[18, 0, wb['t1'], 'amt'], [18, 1, wb['t2'], 'amt'], [20, 0, wb['t1'], 'amt'], [20, 1, wb['t2'], 'amt'],
       [21, 0, wb['5900'], 'amt'], [21, 1, wb['5901'], 'amt'], [22, 0, wb['5901'], 'amt'], [23, 0, wb['590'][0], 'amt'],
       [24, 0, wb['5902'], 'amt'], [24, 1, wb['5903'], 'amt'], [25, 0, wb['5903'], 'amt'], [26, 0, wb['590'][1], 'amt']]
pages['134/0'] = [names(), {'op': 'fs', 'items': fi}, {'op': 'cs', 'items': it}]

pages['136/0'] = [
    {'op': 'fs', 'items': [[0, 'Mensah'], [1, 'Lina'], [2, 'Oberstufe Bellach'],
                           [3, 'Mensah Kofi, Musterweg 21, 2540 Grenchen, 03.02.1980'],
                           [4, 'Frey'], [5, 'Noel'], [6, 'Primarschule Bellach']]},
    {'op': 'cs', 'items': [[0, 0, '240314'], [8, 0, lina_alim, 'amt'],
                           [9, 0, '110619'], [12, 0, noel['bezahlt'], 'amt'], [13, 0, noel['verpfl'], 'amt'],
                           [15, 0, noel['total'], 'amt'], [15, 1, noel['total'], 'amt'], [15, 2, noel['total'], 'amt']]},
    {'op': 'cb', 'i': [0, 13]},
]
pages['136/2'] = [
    {'op': 'fs', 'items': [[0, 'Frey'], [1, 'Heidi'], [2, 'Musterweg 44, 4500 Solothurn']]},
    {'op': 'cs', 'items': [[0, 0, '120449'], [0, 1, heidi, 'amt']]},
    {'op': 'cb', 'i': [1]},
]
pages['137/0'] = [
    names(),
    amt({'5401': KK, '5404': ZINS_SPAR, '5409': v['A'], '5419': v['A']}, col='main'),
    {'op': 'cb', 'i': 0},
    amt({'5420': v['5420'], '5422': v['5422'], '5429': v['B'], '5499': v['5499']}),
    amt({'5423': v['5423']}, col='main'),
]
pages['137/1'] = [
    names(),
    {'op': 'cs', 'items': [[0, 0, s3a['p1'], 'amt'], [0, 1, s3a['p1'], 'amt'], [1, 0, s3a['p2'], 'amt'], [1, 1, s3a['p2'], 'amt'],
                           [2, 0, '2025'], [2, 1, s3a['ek1'], 'amt'], [7, 0, s3a['ek1'], 'amt']]},
]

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

pages['185/0'] = [
    {'op': 'fs', 'items': [[0, 'Frey Daniel und Nora, je zur Hälfte'], [2, STR]]},
    {'op': 'cs', 'items': [[0, 0, 'Bellach'], [0, 1, 'SO'], [1, 0, '2381'], [1, 1, '2008'], [3, 0, '3009'],
                           [13, 0, '10'], [13, 1, '02']]},
    {'op': 'cb', 'i': [7]},
    amt({z: L[z] for z in ('7500', '7509', '7519')}, col='main'),
    amt({'4300': L['4300'], '4309': L['4309'], '4319': L['4319'], '4329': L['4329'], '4335': L['4335'], '4339': L['4339']}),
]
fi, it = [], []
for i, (d_, firma, arbeit, b_) in enumerate(KOSTEN):
    fi += [[39 + 3 * i, d_], [40 + 3 * i, firma], [41 + 3 * i, arbeit]]; it.append([9 + i, 0, b_, 'amt'])
pages['185/1'] = [
    {'op': 'fs', 'items': fi}, {'op': 'cs', 'items': it},
    amt({z: L[z] for z in ('4360', '4369', '4370', '4375', '4399')}, col='main'),
]
pages['190/1'] = [
    names(),
    {'op': 'fs', 'items': [[4, 'Frey'], [5, 'Daniel'], [6, 'Bellach'], [7, 'Frey'], [8, 'Nora'], [9, 'Bellach'],
                           [10, 'Mensah'], [11, 'Lina'], [12, 'Bellach']] + [[13 + i, k[1]] for i, k in enumerate(KRANK)]},
    amt({**{k[0]: k[2] for k in KRANK}, '6209': kr['A'], '6210': kr['B'], '6219': kr['B'], '6220': kr['A'], '6225': kr['B'],
         '6229': kr['6229']}, col='main'),
    amt({'6230': kr['6230'], '6235': kr['6235'], '6239': kr['6239']}),
]

FORMS = [('110', 4, True), ('160', 4, True), ('163', 4, True), ('130', 2, False), ('131', 2, False), ('134', 1, False),
         ('136', 3, False), ('137', 2, False), ('184', 2, False), ('185', 2, False), ('190', 2, False)]
forms = []
for fid, n, a3 in FORMS:
    e = {'id': fid, 'pdf': f'forms/SO2027_VA/{fid}.pdf', 'pages': n}
    if a3:
        e.update(a3_pdf=f'forms/SO2027_VA/{fid}_a3.pdf', imposition=[[3, 0], [1, 2]])
    if fid == '110':
        e['overlay_pdf'] = None
    forms.append(e)
reroll_path = os.path.join(HERE, 'beispiel_2027_unterjaehrig_reroll.json')
case = {
    'name': 'Beispielfall 2027 unterjährig (Wegzug 30.09.2027), maximal, fiktive Personen',
    'output_name': 'STE2027_Beispiel_unterjaehrig',
    'geometry': 'forms/SO2027_VA/geom.json', 'model_dir': 'model',
    'hands': {'S': {'style': 0, 'seeds': [24, 25, 26], 'text_cap_mm': 2.75, 'comb_cap_mm': 3.1, 'small_cap_mm': 2.6},
              'A': {'style': 5, 'seeds': [34, 35, 36], 'text_cap_mm': 2.6, 'comb_cap_mm': 3.0, 'small_cap_mm': 2.5}},
    'default_hand': 'S', 'page_hand': {'131': 'A', '136': 'A', '190': 'A', '134': 'A'},
    'ink_rgb': [28, 48, 128], 'duplex': True, 'forms': forms,
    'reroll': json.load(open(reroll_path)) if os.path.exists(reroll_path) else {},
    'pages': pages,
}
json.dump(case, open(os.path.join(HERE, 'beispiel_2027_unterjaehrig.json'), 'w'), ensure_ascii=False, indent=1)

out = os.path.join(PKG, 'out', 'beispiel_2027_unterjaehrig'); os.makedirs(out, exist_ok=True)
lines, cur = ['# Soll-Werte Beispielfall 2027 unterjährig (01.01.–30.09.2027)', '',
              'Staat / Bund wo zwei Werte; CHF ohne Rappen.'], None
for (form, z), v_ in V.items():
    if form != cur:
        lines += ['', f'## {form}', '', '| Ziffer | Wert |', '|---|---:|']; cur = form
    lines.append(f'| {z} | {fmt(v_)} |')
lines += ['', '## Prüfpunkte', ''] + [f'- {n}' for n in NOTES]
open(os.path.join(out, 'soll_werte.md'), 'w').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
