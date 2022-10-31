# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from itertools import groupby
from odoo import api, fields, models, _
import logging

_logger = logging.getLogger(__name__)


class AccountInvoice(models.Model):
    _inherit = 'account.invoice'

    @api.multi
    def view_invoice_lines(self):
        action = self.env.ref('account_invoice_order_date.action_view_invoice_line_tree').read()[0]
        action.update({
            'context': {'default_invoice_id': self[0].id},
            'domain': [('id', 'in', self[0].invoice_line_ids.ids)]
        })
        return action

    @api.multi
    def get_sale_order_dates(self):
        for record in self:
            res = {}
            invoice_line_ids = self.env['account.invoice.line'].search([('invoice_id', '=', record.id)])
            # _logger.info("INV %s:%s" % (record, invoice_line_ids))
            # requested_date_ids = self.env['sale.order.line.dates']
            for line in invoice_line_ids:
                # _logger.info("INV LINE %s" % line)
                for sale_line in line.sale_line_ids:
                    # requested_date_ids |= sale_line.requested_date_ids
                    # _logger.info("LINE %s" % sale_line)
                    for requested_date in sale_line.requested_date_ids:
                        if not res.get(requested_date):
                            purchase_line_ids = self.env['purchase.order.line']. \
                                search([('requested_date_ids', 'in', requested_date.ids)])
                            invoice_line_ids = self.env['account.invoice.line'].\
                                search([('purchase_line_id', 'in', purchase_line_ids.ids)])
                            purchase_id = purchase_line_ids.mapped('order_id')
                            invoice_id = invoice_line_ids.mapped('invoice_id')
                            if invoice_id:
                                invoice_ids = []
                                for inv in invoice_id:
                                    invoice_ids.append(inv)
                                    # invoice_id = len(invoice_id.ids) > 1 and invoice_id or [invoice_id]
                                res[requested_date] = [0.0, invoice_ids]
                            elif purchase_id:
                                purchase_ids = []
                                for purchase in purchase_id:
                                    purchase_ids.append(purchase)
                                # purchase_id = len(purchase_id.ids) > 1 and purchase_id or [purchase_id]
                                res[requested_date] = [0.0, purchase_ids]
                            else:
                                res[requested_date] = [0.0, [line.invoice_id]]
                        mrp_production_id = self.env['mrp.production'].\
                            search([('sale_id', '=', sale_line.order_id.id),
                                    ('product_id', '=', sale_line.product_id.id)], limit=1)
                        currency_id = record.currency_id.with_context(date=record.date_invoice)
                        if mrp_production_id.state not in ('done', 'cancel'):
                            own_calculate_price = mrp_production_id.own_calculate_price*line.quantity
                            own_calculate_price = record.company_id.currency_id.compute(own_calculate_price,
                                                                                        currency_id)
                            res[requested_date][0] += own_calculate_price
                        else:
                            own_calculate_price = line.product_id.own_standard_price*line.quantity
                            own_calculate_price = record.company_id.currency_id.compute(own_calculate_price,
                                                                                        currency_id)
                            res[requested_date][0] += own_calculate_price
            # if requested_date_ids:
            #     for requested_date, line in groupby(requested_date_ids.sorted(lambda r: r.display_name), lambda r: r.name):
            #         line_copy = list(line)
            #         res[requested_date] = sum()
            return res
