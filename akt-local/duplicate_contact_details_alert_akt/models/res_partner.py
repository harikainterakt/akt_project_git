from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
import ast
import logging

_logger = logging.getLogger(__name__)

class ResPartner(models.Model):
    _inherit = 'res.partner'

    @api.model
    def create(self, vals):
        unique_contact_ids = self.env['ir.config_parameter'].sudo().get_param(
            'duplicate_contact_details_alert_akt.unique_contact_ids')
        if unique_contact_ids:
            fields_list = ast.literal_eval(unique_contact_ids)
            for x in fields_list:
                contact_fields = self.env['ir.model.fields'].browse(x)
                field_vals = contact_fields.name
                if vals.get(field_vals):
                    # Build the domain to search for duplicates
                    domain = [(field_vals, '=ilike', vals.get(field_vals))]  # Case-insensitive comparison
                    # Add a condition to check if the partner is a company or an individual contact
                    if vals.get('is_company', False):  # Default to False if 'is_company' is not provided
                        domain.append(('is_company', '=', True))  # Only check against other companies
                    else:
                        domain.append(('is_company', '=', False))  # Only check against other individual contacts
                    # Log the domain for debugging
                    _logger.info(f"Checking duplicates for field '{field_vals}' with domain: {domain}")
                    # Search for a partner with the same field value and same type (company/individual)
                    partner = self.env['res.partner'].search(domain, limit=1)
                    if partner:
                        _logger.warning(f"Duplicate found: {partner.name} (ID: {partner.id})")
                        raise ValidationError(
                            _("The %s is already used for contact %s.") %
                            (contact_fields.name, partner.name))
            # If no duplicates are found, proceed with creating the partner
            res = super(ResPartner, self).create(vals)
            return res
        else:
            # If no unique contact fields are configured, proceed with creating the partner
            res = super(ResPartner, self).create(vals)
            return res

    def write(self, vals):
        unique_contact_ids = self.env['ir.config_parameter'].sudo().get_param(
            'duplicate_contact_details_alert_akt.unique_contact_ids')
        if unique_contact_ids:
            fields_list = ast.literal_eval(unique_contact_ids)
            for x in fields_list:
                contact_fields = self.env['ir.model.fields'].browse(x)
                field_vals = contact_fields.name
                if vals.get(field_vals):
                    # Build the domain to search for duplicates
                    domain = [(field_vals, '=ilike', vals.get(field_vals))]  # Case-insensitive comparison
                    # Add a condition to check if the partner is a company or an individual contact
                    if vals.get('is_company', self.is_company):  # Use the new value or the current value
                        domain.append(('is_company', '=', True))  # Only check against other companies
                    else:
                        domain.append(('is_company', '=', False))  # Only check against other individual contacts
                    # Log the domain for debugging
                    _logger.info(f"Checking duplicates for field '{field_vals}' with domain: {domain}")
                    # Search for a partner with the same field value and same type (company/individual)
                    partner = self.env['res.partner'].search(domain, limit=1)
                    if partner and partner != self:  # Exclude the current partner from the check
                        _logger.warning(f"Duplicate found: {partner.name} (ID: {partner.id})")
                        raise ValidationError(
                            _("The %s is already used for contact %s.") %
                            (contact_fields.name, partner.name))
            # If no duplicates are found, proceed with updating the partner
            res = super(ResPartner, self).write(vals)
            return res
        else:
            # If no unique contact fields are configured, proceed with updating the partner
            res = super(ResPartner, self).write(vals)
            return res


