import datetime as dt
from openpyxl import load_workbook

def lire(n):
    return [['' if v is None else v for v in l] for l in load_workbook(f'/tmp/propres/{n}.xlsx').active.values][1:]

def maj(modele, domaine, vals):
    rec = env[modele].search(domaine, limit=1)
    if rec:
        rec.write(vals)
        return rec
    return env[modele].create(vals)

F = {c: maj('ensiasd.filiere', [('code', '=', c)], {'code': c, 'name': n})
     for c, n in [('ID', 'Ingénierie des Données'), ('GL', 'Génie Logiciel')]}
M = {}
for c, n, k, fs in lire('3_modules_filieres'):
    M[c] = maj('ensiasd.module', [('code', '=', c)], {'code': c, 'name': n, 'coefficient': k,
               'filiere_ids': [(6, 0, [F[f].id for f in fs.split(';')])]})
P = {}
for n, mail, t, mods in lire('2_professeurs'):
    P[n] = maj('ensiasd.professeur', [('email', '=', mail)], {'name': n, 'email': mail, 'telephone': t,
               'module_ids': [(6, 0, [M[m].id for m in mods.split(';')])]})
for c, m in M.items():
    m.prof_ids = [(6, 0, [P[n].id for n, _, _, mods in lire('2_professeurs') if c in mods.split(';')])]
E = {}
for c, n, mail, t, d, f in lire('1_etudiants'):
    E[c] = maj('ensiasd.etudiant', [('cne', '=', c)], {'cne': c, 'name': n, 'email': mail, 'telephone': t,
               'date_naissance': d or False, 'filiere_id': F[f].id})
J = {'Lundi': '1', 'Mardi': '2', 'Mercredi': '3', 'Jeudi': '4', 'Vendredi': '5', 'Samedi': '6'}
def heure(s):
    h, m = str(s).split(':')[:2]
    return int(h) + int(m) / 60
for j, a, b, salle, m, p, f in lire('4_horaires'):
    v = {'jour': J[j], 'heure_debut': heure(a), 'heure_fin': heure(b), 'salle': salle,
         'module_id': M[m].id, 'prof_id': P[p].id, 'filiere_id': F[f].id}
    maj('ensiasd.seance', [('module_id', '=', M[m].id), ('filiere_id', '=', F[f].id)], v)
for fichier, typ in [('5_controles', 'controle'), ('6_examens', 'examen')]:
    for d, h, duree, salle, m, f, surv in lire(fichier):
        quand = dt.datetime.strptime(f'{d} {h}', '%Y-%m-%d %H:%M') - dt.timedelta(hours=1)
        maj('ensiasd.evaluation', [('type', '=', typ), ('module_id', '=', M[m].id), ('filiere_id', '=', F[f].id)],
            {'type': typ, 'date': quand, 'duree': duree, 'salle': salle, 'module_id': M[m].id,
             'filiere_id': F[f].id, 'surveillant_ids': [(6, 0, [P[x].id for x in surv.split(';')])]})
for c, m, a, b, _ in lire('7_notes'):
    maj('ensiasd.note', [('etudiant_id', '=', E[c].id), ('module_id', '=', M[m].id)],
        {'etudiant_id': E[c].id, 'module_id': M[m].id, 'note_controle': a, 'note_examen': b, 'publiee': True})
for login, rec in [('prof@ensiasd.test', next(iter(P.values()))), ('etudiant@ensiasd.test', next(iter(E.values())))]:
    u = env['res.users'].search([('login', '=', login)])
    if u:
        rec.user_id = u
env.cr.commit()
for m in ['filiere', 'module', 'professeur', 'etudiant', 'seance', 'evaluation', 'note']:
    print(m, env['ensiasd.' + m].search_count([]))
