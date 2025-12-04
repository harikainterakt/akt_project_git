# -*- coding: utf-8 -*-

from odoo import api, fields, models
from ast import literal_eval


class ResConfig(models.TransientModel):
    _inherit = 'res.config.settings'

    def _get_contacts_fields_domain(self):
        return [
            ('model', '=', 'res.partner'), ('store', '=', True),
            ('ttype', 'in', ['binary', 'char'])]

    is_unique_contact = fields.Boolean(string="Unique Contacts Alert")
    unique_contact_ids = fields.Many2many(
        'ir.model.fields', string='Contact Fields',
        domain=_get_contacts_fields_domain,
        help='Warning to avoid duplication of customer/vendor'
             ' details in the system')

    def set_values(self):
        super(ResConfig, self).set_values()
        self.env['ir.config_parameter'].set_param(
            'duplicate_contact_details_alert_akt.is_unique_contact',
            self.is_unique_contact)

        self.env['ir.config_parameter'].set_param(
            'duplicate_contact_details_alert_akt.unique_contact_ids',
            self.unique_contact_ids.ids)

    @api.model
    def get_values(self):
        res = super(ResConfig, self).get_values()
        params = self.env['ir.config_parameter'].sudo()
        contact_field_ids = params.get_param(
            'duplicate_contact_details_alert_akt.unique_contact_ids')
        if contact_field_ids:
            res.update(
                is_unique_contact=params.get_param(
                    'duplicate_contact_details_alert_akt.is_unique_contact'),
                unique_contact_ids=[(6, 0, literal_eval(contact_field_ids))],
            )
            return res
        else:
            return res
