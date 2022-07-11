# Copyright 2022 Rosen Vladimirov, BioPrint Ltd.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

{
    'name': 'Account Invoice Order Date',
    'summary': """
        Add in invoice table with customer purchase order amount for subcontractor deals in EU.""",
    'version': '11.0.1.0.0',
    'license': 'AGPL-3',
    'author': 'Rosen Vladimirov, BioPrint Ltd.,Odoo Community Association (OCA)',
    'website': 'https://github.com/rosenvladimirov/account-invoicing',
    'depends': [
        'account',
        'sale',
        'purchase',
        'l10n_bg_extend',
        'sale_order_line_date',
        'purchase_sale_order_line_date',
        'mrp',
        'mrp_bom_losses',
        'base_comment_template',
        'account_invoice_comment_template',
        'intrastat_product',
        'intrastat_product_picking_package',
        'report_theming',
    ],
    'data': [
        'views/account_invoice_view.xml',
        'views/report_accepted_delivery.xml',
    ],
    'demo': [
    ],
}
