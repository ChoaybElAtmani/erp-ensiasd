from odoo import api, fields, models
from odoo.exceptions import ValidationError


class Note(models.Model):
    _name = 'ensiasd.note'
    _description = 'Note'
    _rec_name = 'etudiant_id'

    etudiant_id = fields.Many2one('ensiasd.etudiant', 'Étudiant', required=True, ondelete='cascade')
    module_id = fields.Many2one('ensiasd.module', 'Module', required=True)
    note_controle = fields.Float('Contrôle')
    note_examen = fields.Float('Examen')
    note_finale = fields.Float('Note finale', compute='_compute_finale', store=True)
    publiee = fields.Boolean('Publiée')

    _une_note = models.Constraint('UNIQUE(etudiant_id, module_id)',
                                  'Une note existe déjà pour cet étudiant et ce module.')

    @api.depends('note_controle', 'note_examen')
    def _compute_finale(self):
        for n in self:
            n.note_finale = 0.4 * n.note_controle + 0.6 * n.note_examen

    @api.constrains('note_controle', 'note_examen')
    def _check_notes(self):
        for n in self:
            if not (0 <= n.note_controle <= 20 and 0 <= n.note_examen <= 20):
                raise ValidationError('Les notes doivent être entre 0 et 20.')
