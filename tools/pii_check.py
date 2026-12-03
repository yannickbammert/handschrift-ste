"""Prüft die versionierten Textdateien auf Personendaten, die nicht ins Repository gehören (DATENSCHUTZ.md).

    python tools/pii_check.py            # alle versionierten Dateien
    python tools/pii_check.py --staged   # nur die für den Commit vorgemerkten Dateien (Pre-commit-Hook)

Meldet: AHV-Nummern mit gültiger Prüfziffer, Schweizer IBAN mit gültiger Prüfsumme (ausser der offiziellen
Beispiel-IBAN), E-Mail-Adressen ausserhalb von example.com/.org/.net, Telefonnummern, die nicht dem Muster
«0xx 000 xx xx» folgen, 8-stellige PersID ausserhalb des Testbereichs 99xxxxxx, Dateien in cases/local/ und
ABN-PDFs. Exit-Code 1, wenn etwas gefunden wurde.
"""
import re, subprocess, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLE_IBAN = 'CH9300762011623852957'
TEXT = ('.py', '.json', '.md', '.txt', '.csv')
SKIP = ('model/', 'forms/')


def ean13_ok(d):
    s = sum(int(c) * (3 if i % 2 else 1) for i, c in enumerate(d[:12]))
    return (10 - s % 10) % 10 == int(d[12])


def iban_ok(i):
    s = i[4:] + i[:4]
    return int(''.join(str(int(c, 36)) for c in s)) % 97 == 1


def files(staged):
    cmd = ['git', 'diff', '--cached', '--name-only', '--diff-filter=ACM'] if staged else ['git', 'ls-files']
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True).stdout.split()


def check(path):
    hits = []
    if path.startswith('cases/local/') or re.search(r'abn.*\.pdf$', path, re.I):
        return [('Datei', path, 'lokale Falldaten / ABN dürfen nicht versioniert werden')]
    if not path.endswith(TEXT) or path.startswith(SKIP):
        return hits
    for n, line in enumerate(open(os.path.join(ROOT, path), encoding='utf-8', errors='ignore'), 1):
        for m in re.finditer(r'756[.\s]?\d{4}[.\s]?\d{4}[.\s]?\d{2}', line):
            d = re.sub(r'\D', '', m.group())
            if ean13_ok(d):
                hits.append(('AHV-Nr.', f'{path}:{n}', m.group()))
        for m in re.finditer(r'CH\d{2}(?:\s?[0-9A-Z]){17}', line):
            i = re.sub(r'\s', '', m.group())
            if i != EXAMPLE_IBAN and iban_ok(i):
                hits.append(('IBAN', f'{path}:{n}', m.group()))
        for m in re.finditer(r'[\w.+-]+@[\w-]+\.[\w.]+', line):
            if not re.search(r'@example\.(com|org|net)$', m.group()) and not m.group().startswith('noreply@'):
                hits.append(('E-Mail', f'{path}:{n}', m.group()))
        for m in re.finditer(r'(?<![\d.])0\d{2}[ ]?(\d{3})[ ]?\d{2}[ ]?\d{2}(?![\d.])', line):
            if m.group(1) != '000':
                hits.append(('Telefon', f'{path}:{n}', m.group()))
        for m in re.finditer(r"(?i)pers\.?\s?id\W{0,6}(\d{8})\b", line):
            if not m.group(1).startswith('99'):
                hits.append(('PersID', f'{path}:{n}', m.group(1)))
    return hits


def main():
    staged = '--staged' in sys.argv
    hits = [h for p in files(staged) for h in check(p)]
    for kind, where, what in hits:
        print(f'{kind:8} {where:50} {what}')
    if hits:
        print(f'\n{len(hits)} Fund(e). Personendaten gehören in cases/local/ (nicht versioniert), siehe DATENSCHUTZ.md.')
        sys.exit(1)
    print('pii_check: keine Personendaten gefunden.')


if __name__ == '__main__':
    main()
