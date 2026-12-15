from odoo import api, fields, models
from odoo.exceptions import ValidationError


class Seance(models.Model):
    _name = 'ensiasd.seance'
    _description = 'Séance'
    _rec_name = 'module_id'

    jour = fields.Selection([('1', 'Lundi'), ('2', 'Mardi'), ('3', 'Mercredi'),
                             ('4', 'Jeudi'), ('5', 'Vendredi'), ('6', 'Samedi')], required=True)
    heure_debut = fields.Float('Début', required=True)
    heure_fin = fields.Float('Fin', required=True)
    salle = fields.Char(required=True)
    module_id = fields.Many2one('ensiasd.module', 'Module', required=True)
    prof_id = fields.Many2one('ensiasd.professeur', 'Professeur', required=True)
    filiere_id = fields.Many2one('ensiasd.filiere', 'Filière', required=True)

    @api.constrains('jour', 'heure_debut', 'heure_fin', 'salle', 'prof_id', 'filiere_id')
    def _check_conflit(self):
        for s in self:
            if s.heure_fin <= s.heure_debut:
                raise ValidationError("L'heure de fin doit suivre l'heure de début.")
            conflit = self.search_count([
                ('id', '!=', s.id), ('jour', '=', s.jour),
                ('heure_debut', '<', s.heure_fin), ('heure_fin', '>', s.heure_debut),
                '|', '|', ('salle', '=', s.salle), ('prof_id', '=', s.prof_id.id),
                ('filiere_id', '=', s.filiere_id.id)])
            if conflit:
                raise ValidationError('Conflit : salle, professeur ou filière déjà occupé.')


class Evaluation(models.Model):
    _name = 'ensiasd.evaluation'
    _description = 'Contrôle ou examen'
    _rec_name = 'module_id'

    type = fields.Selection([('controle', 'Contrôle'), ('examen', 'Examen')], required=True)
    date = fields.Datetime(required=True)
    duree = fields.Float('Durée', default=2.0)
    salle = fields.Char()
    module_id = fields.Many2one('ensiasd.module', 'Module', required=True)
    filiere_id = fields.Many2one('ensiasd.filiere', 'Filière', required=True)
    surveillant_ids = fields.Many2many('ensiasd.professeur', string='Surveillants')
