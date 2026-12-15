from odoo import fields, models


class Filiere(models.Model):
    _name = 'ensiasd.filiere'
    _description = 'Filière'

    name = fields.Char('Nom', required=True)
    code = fields.Char(required=True)
    module_ids = fields.Many2many('ensiasd.module', 'ensiasd_module_filiere_rel',
                                  'filiere_id', 'module_id', string='Modules')

    _code_unique = models.Constraint('UNIQUE(code)', 'Ce code de filière existe déjà.')


class Module(models.Model):
    _name = 'ensiasd.module'
    _description = 'Module'

    name = fields.Char('Nom', required=True)
    code = fields.Char(required=True)
    coefficient = fields.Float(default=1.0)
    filiere_ids = fields.Many2many('ensiasd.filiere', 'ensiasd_module_filiere_rel',
                                   'module_id', 'filiere_id', string='Filières')
    prof_ids = fields.Many2many('ensiasd.professeur', string='Professeurs')

    _code_unique = models.Constraint('UNIQUE(code)', 'Ce code de module existe déjà.')


class Professeur(models.Model):
    _name = 'ensiasd.professeur'
    _description = 'Professeur'

    name = fields.Char('Nom complet', required=True)
    email = fields.Char('E-mail')
    telephone = fields.Char('Téléphone')
    employee_id = fields.Many2one('hr.employee', 'Fiche employé',
                                  groups='ensiasd_erp.group_admin')
    user_id = fields.Many2one('res.users', 'Compte utilisateur')
    module_ids = fields.Many2many('ensiasd.module', string='Modules enseignés')


class Etudiant(models.Model):
    _name = 'ensiasd.etudiant'
    _description = 'Étudiant'

    name = fields.Char('Nom complet', required=True)
    cne = fields.Char('CNE', required=True)
    email = fields.Char('E-mail')
    telephone = fields.Char('Téléphone')
    date_naissance = fields.Date('Date de naissance')
    filiere_id = fields.Many2one('ensiasd.filiere', 'Filière', required=True)
    user_id = fields.Many2one('res.users', 'Compte utilisateur')

    _cne_unique = models.Constraint('UNIQUE(cne)', 'Ce CNE existe déjà.')
