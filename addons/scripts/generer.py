import random, datetime as dt
from openpyxl import Workbook
random.seed(7)
def xl(nom, entete, lignes):
    wb = Workbook(); ws = wb.active; ws.append(entete)
    for l in lignes: ws.append(l)
    wb.save(f'data/bruts/{nom}.xlsx')
pre = 'Amine Sara Youssef Salma Hamza Imane Mehdi Aya Omar Nada Anas Hiba Reda Kawtar Ilyas Meryem'.split()
noms = 'Alaoui Bennani Chakir Idrissi Amrani Tazi Berrada Lahlou Fassi Ouazzani Naciri Ziani'.split()
F = [('ID', 'Ingénierie des Données'), ('GL', 'Génie Logiciel')]
var = {'ID': ['ID', 'id ', 'Ingénierie des Données'], 'GL': ['GL', 'gl', 'Génie Logiciel']}
mods = [('M01','Bases de données','ID'),('M02','Big Data','ID'),('M03','Statistiques','ID'),('M04','Machine Learning','ID'),
        ('M05','Génie logiciel','GL'),('M06','Développement Web','GL'),('M07','Java avancé','GL'),('M08','DevOps','GL'),
        ('M09','ERP','ID;GL'),('M10','Communication','ID;GL')]
profs = [f'{pre[i+3]} {noms[i+2]}' for i in range(8)]
pm = {m[0]: profs[i % 8] for i, m in enumerate(mods)}
etus = []
for i in range(32):
    n = f'{pre[i % 16]} {noms[(i + i // 12) % 12]}'
    f = 'ID' if i < 16 else 'GL'
    tel = f'06{random.randint(10000000, 99999999)}'
    etus.append([f'R1300{i:05d}', n, f'etu{i+1:02d}@ensiasd.test', tel, dt.date(2003 + i % 3, 1 + i % 12, 1 + i % 27), f])
e1 = []
for i, e in enumerate(etus):
    c, n, m, t, d, f = e
    if i % 5 == 0: n = '  ' + n.upper() + ' '
    if i % 4 == 0: t = '+212 ' + t[1:]
    if i % 6 == 0: m = None
    e1.append([c, n, m, t, d.strftime('%d/%m/%Y') if i % 3 else d.isoformat(), None if i == 9 else random.choice(var[f])])
e1 += [e1[2], e1[20], [None, 'Inconnu Test', None, None, None, 'ID']]
xl('1_etudiants', ['CNE','Nom complet','Email','Téléphone','Date naissance','Filière'], e1)
xl('2_professeurs', ['Nom','Email','Téléphone','Modules'],
   [[p, f'prof{i+1}@ensiasd.test', None if i == 4 else f'06 61 00 00 {i:02d}', ';'.join(k for k in pm if pm[k] == p)] for i, p in enumerate(profs)] + [[profs[0].upper() + ' ', 'prof1@ensiasd.test', None, 'M01']])
xl('3_modules_filieres', ['Code','Module','Coefficient','Filières'],
   [[c, n, '1,5' if i % 3 == 0 else 2, f] for i, (c, n, f) in enumerate(mods)] + [['m01 ', 'Bases de données', 2, 'ID']])
paires = [(c, f) for c, _, fs in mods for f in fs.split(';')]
J = ['Lundi','Mardi','Mercredi','Jeudi','Vendredi','Samedi']
h, ctl, exa = [], [], []
for i, (c, f) in enumerate(paires):
    deb = ['08:30', '10:30', '14:30'][i % 3]
    fin = ['10:00', '12:00', '16:00'][i % 3]
    salle = f'S{1 + i % 4}'
    h.append([J[i // 3].upper() if i % 4 == 0 else J[i // 3], deb.replace(':', 'h') if i % 2 else deb, fin, salle, c, pm[c], f])
    surv = ';'.join([profs[i % 8], profs[(i + 1) % 8]])
    for lst, base in ((ctl, dt.date(2026, 11, 2)), (exa, dt.date(2027, 1, 11))):
        d = base + dt.timedelta(days=i)
        lst.append([d.strftime('%d/%m/%Y') if i % 2 else d.isoformat(), deb, 2, salle, c, f, surv])
xl('4_horaires', ['Jour','Début','Fin','Salle','Module','Professeur','Filière'], h + [h[1]])
ent = ['Date','Heure','Durée','Salle','Module','Filière','Surveillants']
xl('5_controles', ent, ctl + [ctl[0]])
xl('6_examens', ent, exa)
notes = []
for e in etus:
    for c, _, fs in mods:
        if e[5] in fs.split(';'):
            a, b = round(random.uniform(7, 18), 1), round(random.uniform(6, 19), 1)
            notes.append([e[0], c, a, b, round(.4 * a + .6 * b, 2)])
for i in range(0, len(notes), 17): notes[i][2] = str(notes[i][2]).replace('.', ',')
for i in (5, 60, 120): notes[i][3] = None
notes[33][2] = 25; notes[77][4] = 3
notes += [notes[8], ['R999999999', 'M01', 10, 10, 10]]
xl('7_notes', ['CNE','Module','Contrôle','Examen','Finale'], notes)
