# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _


class AccountInvoice(models.Model):
    _inherit = "account.invoice"

    @api.multi
    def recalculate_names(self):
        for line in self.mapped('invoice_line_ids').filtered('product_id'):
            # we make this to isolate changed values:
            line2 = self.env['account.invoice.line'].new({
                'product_id': line.product_id,
            })
            line2._onchange_product_id()
            line.name = line2.name
            if line.purchase_line_id:
                line.name = line.purchase_line_id.order_id.name + ': ' + line.purchase_line_id.name,
        return True
