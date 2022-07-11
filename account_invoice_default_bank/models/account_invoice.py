# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _


class AccountInvoice(models.Model):
    _inherit = "account.invoice"

    @api.onchange('partner_id', 'company_id')
    def _onchange_partner_id(self):
        res = super(AccountInvoice, self)._onchange_partner_id()
        partner_bank_id = self.env['res.partner.bank'].search([('partner_id', '=', self.partner_id.id),
                                                               ('main_bank', '=', True)], limit=1)
        if partner_bank_id and type in ('in_invoice', 'out_refund'):
            self.partner_bank_id = partner_bank_id
        return res
