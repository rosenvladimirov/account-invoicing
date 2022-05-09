# Copyright 2022 Rosen Vladimirov, BioPrint Ltd.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

{
    'name': 'Account Invoice Default Bank',
    'summary': """
        Use default bank for vendor bill from main bank in partners.""",
    'version': '11.0.1.0.0',
    'license': 'AGPL-3',
    'author': 'Rosen Vladimirov, BioPrint Ltd.,Odoo Community Association (OCA)',
    'website': 'https://github.com/rosenvladimirov/account-invoicing',
    'depends': [
        'base',
        'account',
    ],
    'data': [
        'views/partner_view.xml',
        'views/res_bank_view.xml',
    ],
    'demo': [
    ],
}
