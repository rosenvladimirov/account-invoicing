# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _

import logging
_logger = logging.getLogger(__name__)


class ResPartnerBank(models.Model):
    _inherit = 'res.partner.bank'

    main_bank = fields.Boolean('Main bank account')

    @api.onchange('main_bank')
    def onchange_main_bank(self):
        if self.partner_id and self.main_bank:
            self.partner_id.bank_id = self.id
            banks = self.search([('partner_id', '=', self.partner_id.id)])
            for bank in banks.filtered(lambda r: r.id != self.id):
                bank.main_bank = False

    # def __init__(self, pool, cr):
    #     super(ResPartnerBank, self).__init__(pool, cr)
    #     cr.execute("SELECT column_name FROM information_schema.columns "
    #                "WHERE table_name = 'res_partner_bank' AND column_name = 'name_cession'")
    #     if not cr.fetchone():
    #         cr.execute('ALTER TABLE res_partner_bank '
    #                    'ADD COLUMN name_cession character varying;')
