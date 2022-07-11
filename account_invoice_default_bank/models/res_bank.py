# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _

import logging

_logger = logging.getLogger(__name__)


class ResPartnerBank(models.Model):
    _inherit = 'res.partner.bank'

    main_bank = fields.Boolean('Main bank account')

    @api.multi
    def write(self, vals):
        res = super(ResPartnerBank, self).write(vals)
        if 'main_bank' in vals and self.partner_id and not self._context.get('force_main_bank', False):
            for record in self:
                bank_ids = self.env['res.partner.bank'].search([('partner_id', '=', record.partner_id.id)])
                inx = 10
                for bank in bank_ids.sorted(lambda r: int(r.main_bank), reverse=True):
                    new_vals = {
                        'sequence': inx
                    }
                    if bank.id != record.id:
                        new_vals.update({
                            'main_bank': False,
                        })
                    bank.with_context(dict(self._context, force_main_bank=True)).write(new_vals)
                    inx += 10
                    # _logger.info("BANK %s:%s:%s" % (bank.acc_number, bank.sequence, bank.main_bank))
        return res
