{
    'name': 'ENSIASD ERP',
    'version': '19.0.2.0.0',
    'summary': 'Scolarité de l\'ENSIASD Taroudant',
    'category': 'Education',
    'depends': ['hr', 'contacts'],
    'data': [
        'security/groups.xml',
        'security/ir.model.access.csv',
        'security/rules.xml',
        'views/views.xml',
        'views/cours.xml',
    ],
    'application': True,
    'license': 'LGPL-3',
}
