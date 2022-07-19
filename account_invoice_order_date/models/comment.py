# Copyright 2014 Guewen Baconnier (Camptocamp SA)
# Copyright 2013-2014 Nicolas Bessi (Camptocamp SA)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from odoo import models, fields, api, _
import logging

_logger = logging.getLogger(__name__)


class BaseCommentTemplate(models.Model):
    _inherit = "base.comment.template"

    position = fields.Selection(selection_add=[
        ('sale_dates', _('Add sale order dates')),
    ])

    @api.multi
    def get_value(self, partner_id=False, field_name='text', res=False):
        def format_amount(env, amount, currency):
            fmt = "%.{0}f".format(currency.decimal_places)
            lang = env['res.lang']._lang_get(env.context.get('lang') or 'en_US')

            formatted_amount = lang.format(fmt, currency.round(amount), grouping=True, monetary=True) \
                .replace(r' ', u'\N{NO-BREAK SPACE}').replace(r'-', u'-\N{ZERO WIDTH NO-BREAK SPACE}')

            pre = post = u''
            if currency.position == 'before':
                pre = u'{symbol}\N{NO-BREAK SPACE}'.format(symbol=currency.symbol or '')
            else:
                post = u'\N{NO-BREAK SPACE}{symbol}'.format(symbol=currency.symbol or '')

            return u'{pre}{0}{post}'.format(formatted_amount, pre=pre, post=post)

        source = super(BaseCommentTemplate, self).get_value(partner_id=partner_id, field_name=field_name, res=res)
        for record in self:
            # _logger.info("POSITION %s:%s" % (self._context, record.position))
            if record.position == 'sale_dates' and self._context.get('invoice_id'):
                invoice_id = self.env['account.invoice'].browse(self._context['invoice_id'])
                if invoice_id:
                    requested_dates = invoice_id.get_sale_order_dates()
                    # _logger.info("RES %s" % requested_dates)
                    source = '<table><tr>'
                    if requested_dates:
                        source += '<td style="padding: 5px; vertical-align: top;"><table style="border: 1px solid LightGray">\n'
                        source += '<tr><th style="border: 1px solid LightGray; padding-left: 3px; padding-right: 3px;">Customer PO</th><th style="border: 1px solid LightGray; padding-left: 3px; padding-right: 3px;">Amount</th><th style="border: 1px solid LightGray;padding-left: 3px; padding-right: 3px;">Ref. #</th></tr>'
                        for requested_date, value in requested_dates.items():
                            if value[1]:
                                currency = self.env.user.company_id.currency_id
                                reference = []
                                amount_untaxed = 0.0
                                for x in value[1]:
                                    # _logger.info("LINE %s:%s" % (x, x.amount_untaxed))
                                    amount_untaxed += x.amount_untaxed
                                    currency = x.currency_id
                                    # _logger.info("LINE %s:%s" % (x._table, x))
                                    if x._table == 'account_invoice' and x.type in ('in_invoice', 'in_refund'):
                                        reference += [{'name': "%s-%s (%s)" % (x.reference, x.date_invoice,
                                                                               format_amount(self.env, x.amount_untaxed,
                                                                                             x.currency_id)),
                                                       'amount': x.amount_untaxed}]
                                    elif x._table == 'account_invoice' and x.type in ('out_invoice', 'out_refund'):
                                        reference += [{'name': "%s-%s (%s)" % (
                                            _('Not information in Vendor bills'), x.date_invoice,
                                            format_amount(self.env, x.amount_untaxed, x.currency_id)),
                                                       'amount': x.amount_untaxed}]
                                    else:
                                        reference += [{'name': "%s-%s (%s)" % (
                                            x.name, x.date_order,
                                            format_amount(self.env, x.amount_untaxed, x.currency_id)),
                                                       'amount': x.amount_untaxed}]
                                if not reference:
                                    amount_untaxed = 1.0
                                    reference += [{'name': '', 'amount': 1.0}]
                                if amount_untaxed == 0.0:
                                    amount_untaxed = 1.0
                                for line in reference:
                                    source += '<tr><td style="page-break-before: avoid !important; padding-left: 3px; padding-right: 3px;">%s</td>\n<td style="page-break-before: avoid !important; padding-left: 3px; padding-right: 3px;">%s</td>\n<td style="page-break-before: avoid !important; padding-left: 3px; padding-right: 3px;">%s</td></tr>\n' \
                                              % (requested_date.name,
                                                 format_amount(self.env, value[0] * (line['amount'] / amount_untaxed),
                                                               currency), line['name'])
                        source += "</table></td>"
                    source += '<td style="padding: 5px; vertical-align: top;"><table style="border: 1px solid LightGray">\n'
                    source += '<tr><th style="border: 1px solid LightGray; padding-left: 3px; padding-right: 3px;">H.S. Code</th><th style="border: 1px solid LightGray; padding-left: 3px; padding-right: 3px;">GROSS WEIGHT IN KG</th><th style="border: 1px solid LightGray;padding-left: 3px; padding-right: 3px;">NET WEIGHT IN KG</th></tr>'

                    hs_code = self.env['stock.picking.intrastat'].get_hs_code()
                    for hs, weight in hs_code.items():
                        source += '<tr><td style="page-break-before: avoid !important; padding-left: 3px; padding-right: 3px;">%s</td>\n<td style="page-break-before: avoid !important; padding-left: 3px; padding-right: 3px;">%s</td>\n<td style="page-break-before: avoid !important; padding-left: 3px; padding-right: 3px;">%s</td></tr>\n' \
                                  % (hs and hs.local_code or '', weight[0], weight[1])
                    source += "</table></td></tr></table>"
                    # _logger.info("SOURCE %s" % source)
        return source
