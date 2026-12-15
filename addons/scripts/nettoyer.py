import re, datetime as dt, unicodedata
from openpyxl import Workbook, load_workbook
journal, stats = [], []
def lire(n):
    ws = load_workbook(f'data/bruts/{n}.xlsx').active
    r = list(ws.values)
    return r[0], [list(x) for x in r[1:]]
def ecrire(chemin, ent, lignes):
    wb = Workbook(); ws = wb.active; ws.append(list(ent))
    for l in lignes: ws.append(l)
    wb.save(chemin)
def log(f, i, action, motif): journal.append([f, i + 2, action, motif])
def txt(v): return ' '.join(str(v).split()) if v is not None else ''
def cle(v): return unicodedata.normalize('NFD', txt(v).lower()).encode('ascii', 'ignore').decode()
FIL = {'id': 'ID', 'ingenierie des donnees': 'ID', 'gl': 'GL', 'genie logiciel': 'GL'}
def date(v):
    if hasattr(v, 'year'): return v.strftime('%Y-%m-%d')
    for f in ('%d/%m/%Y', '%Y-%m-%d'):
        try: return dt.datetime.strptime(txt(v), f).strftime('%Y-%m-%d')
        except ValueError: pass
    return ''
def tel(v):
    c = re.sub(r'\D', '', txt(v))
    if c.startswith('212'): c = '0' + c[3:]
    return c if len(c) == 10 else ''
def nombre(v):
    try: return float(str(v).replace(',', '.'))
    except ValueError: return None
def traiter(n, convertir, identite):
    ent, lignes = lire(n); vus, ok = set(), []
    rej = 0
    for i, l in enumerate(lignes):
        avant = list(l)
        r, motif = convertir(i, l)
        if r is None:
            log(n, i, 'REJET', motif); rej += 1; continue
        k = identite(r)
        if k in vus:
            log(n, i, 'DOUBLON', 'ligne en double supprimée'); continue
        vus.add(k); ok.append(r)
        if [txt(x) for x in avant] != [txt(x) for x in r]:
            log(n, i, 'CORRIGÉ', 'format normalisé')
    ecrire(f'data/propres/{n}.xlsx', ent, ok)
    stats.append([n, len(lignes), len(ok), rej, len(lignes) - len(ok) - rej])
    return ok
# filière manquante : retrouvée grâce aux modules notés
fil_notes = {}
for l in lire('7_notes')[1]:
    if l[1] in ('M01','M02','M03','M04'): fil_notes[l[0]] = 'ID'
    if l[1] in ('M05','M06','M07','M08'): fil_notes[l[0]] = 'GL'
def etu(i, l):
    c = txt(l[0]).upper()
    if not c: return None, 'CNE manquant'
    f = FIL.get(cle(l[5])) or fil_notes.get(c)
    if not f: return None, 'filière introuvable'
    return [c, txt(l[1]).title(), txt(l[2]).lower(), tel(l[3]), date(l[4]), f], ''
E = traiter('1_etudiants', etu, lambda r: r[0])
traiter('2_professeurs', lambda i, l: ([txt(l[0]).title(), txt(l[1]).lower(), tel(l[2]), txt(l[3]).upper()], ''), lambda r: r[1])
traiter('3_modules_filieres', lambda i, l: ([txt(l[0]).upper(), txt(l[1]), nombre(l[2]), txt(l[3]).upper()], ''), lambda r: r[0])
def hor(i, l):
    return [txt(l[0]).capitalize(), txt(l[1]).replace('h', ':'), txt(l[2]), txt(l[3]), txt(l[4]), txt(l[5]), txt(l[6])], ''
traiter('4_horaires', hor, lambda r: tuple(r))
for n in ('5_controles', '6_examens'):
    traiter(n, lambda i, l: ([date(l[0])] + l[1:], ''), lambda r: (r[0], r[4], r[5]))
cnes = {e[0] for e in E}
def note(i, l):
    a, b = nombre(l[2]), nombre(l[3])
    if l[0] not in cnes: return None, 'CNE inconnu'
    if a is None or b is None: return None, 'note manquante'
    if not (0 <= a <= 20 and 0 <= b <= 20): return None, 'note hors de 0-20'
    f = round(.4 * a + .6 * b, 2)
    if abs(f - (nombre(l[4]) or 0)) > .02: log('7_notes', i, 'CORRIGÉ', f'finale recalculée : {l[4]} -> {f}')
    return [l[0], l[1], a, b, f], ''
traiter('7_notes', note, lambda r: (r[0], r[1]))
ecrire('data/rejets/journal.xlsx', ['Fichier','Ligne','Action','Motif'], journal)
ecrire('data/rejets/bilan.xlsx', ['Fichier','Lues','Valides','Rejetées','Doublons'], stats)
for s in stats: print(s)
