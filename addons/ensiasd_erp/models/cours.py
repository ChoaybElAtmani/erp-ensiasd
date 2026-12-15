import base64
import io
import time

import requests

from odoo import fields, models
from odoo.exceptions import UserError

try:
    from pypdf import PdfReader
except ImportError:
    from PyPDF2 import PdfReader

OLLAMA_URL = 'http://ollama:11434/api/generate'
MODELE = 'qwen2.5:3b'


class Cours(models.Model):
    _name = 'ensiasd.cours'
    _description = 'Cours'

    name = fields.Char('Titre', required=True)
    module_id = fields.Many2one('ensiasd.module', 'Module', required=True)
    prof_id = fields.Many2one(
        'ensiasd.professeur', 'Professeur', required=True,
        default=lambda self: self.env['ensiasd.professeur'].search(
            [('user_id', '=', self.env.uid)], limit=1))
    support = fields.Binary('Support PDF', required=True, attachment=True)
    nom_fichier = fields.Char()
    resume = fields.Text('Résumé')
    publie = fields.Boolean('Publié aux étudiants')
    modele_ia = fields.Char('Modèle utilisé', readonly=True)
    duree = fields.Float('Durée de génération (s)', readonly=True)

    def _extraire_texte(self):
        try:
            lecteur = PdfReader(io.BytesIO(base64.b64decode(self.support)))
            texte = '\n'.join(page.extract_text() or '' for page in lecteur.pages)
        except Exception:
            raise UserError('Fichier illisible : déposez un PDF valide.')
        if len(texte.strip()) < 200:
            raise UserError('Pas assez de texte (PDF scanné ?).')
        return texte

    def _demander(self, consigne, texte):
        try:
            reponse = requests.post(OLLAMA_URL, json={
                'model': MODELE,
                'prompt': consigne + '\n\nTEXTE :\n' + texte,
                'stream': False,
                'options': {'temperature': 0.2, 'num_ctx': 8192},
            }, timeout=600)
            reponse.raise_for_status()
        except requests.RequestException as erreur:
            raise UserError('Service IA indisponible : %s' % erreur)
        return reponse.json().get('response', '').strip()

    def action_resumer(self):
        for cours in self:
            debut = time.time()
            texte = cours._extraire_texte()
            if len(texte) > 60000:
                raise UserError('Cours trop long : déposez un chapitre à la fois.')
            blocs = [texte[i:i + 8000] for i in range(0, len(texte), 8000)]
            if len(blocs) > 1:
                texte = '\n'.join(cours._demander(
                    'Résume en français cet extrait de cours en 5 points, sans rien inventer.',
                    bloc) for bloc in blocs)
            cours.resume = cours._demander(
                'Rédige en français un résumé de ce cours : une introduction de 2 phrases, '
                'les notions clés en liste, puis une conclusion. N\'invente rien.', texte)
            cours.modele_ia = MODELE
            cours.duree = time.time() - debut
            cours.publie = False
