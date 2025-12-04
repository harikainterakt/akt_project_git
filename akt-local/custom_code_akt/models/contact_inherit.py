from odoo import models, fields, api, _
from odoo.exceptions import UserError
from odoo.exceptions import ValidationError


class Partner(models.Model):
    _inherit = "res.partner"
    
    personal = fields.Char(string='Personal Emails')  # Additional email field
    department_selection = fields.Many2one('hr.department', string='Department')
    email_opt_out = fields.Boolean()
    lead_count = fields.Integer(string='Lead', compute='_compute_lead_count')
    opportunity_count = fields.Integer(string='Opportunity Count', compute='_compute_opportunity_count')
    # linkedin_id = fields.Char(string="LinkedIn ID")
    linkedin_url = fields.Char(string="LinkedIn URL", )
    company_id = fields.Many2one('res.company', 'Company', index=True, required=True)


#-----------(harika)Creation of the lead button in the contacts module---------------------------------


   
    # action button for the lead list to open

    def action_open_leads(self):
        return {
            'name': 'Leads',
            'type': 'ir.actions.act_window',
            'res_model': 'crm.lead',
            'view_mode': 'tree,form',
            # 'view_id': self.env.ref('custom_code_akt.view_lead_tree_custom').id,
            'domain': [('partner_id', '=', self.id), ('type', '=', 'lead')],
            'context': {'default_partner_id': self.id, 'default_type': 'lead'},
            'target': 'current',
        }


    def _compute_lead_count(self):
        for partner in self:
            partner.lead_count = self.env['crm.lead'].search_count([
                ('partner_id', '=', partner.id),
                ('type', '=', 'lead'),
            ])

    def _compute_opportunity_count(self):
        """Count the number of opportunities for the partner."""
        for partner in self:
            partner.opportunity_count = self.env['crm.lead'].search_count([
                ('partner_id', '=', partner.id),
                ('type', '=', 'opportunity'),
            ])

    


        # action button for the creation leads

    def action_create_lead(self):
        return {
            'name': 'New Lead',
            'type': 'ir.actions.act_window',
            'res_model': 'crm.lead',
            'view_mode': 'form',
            'context': {'default_partner_id': self.id},
            'target': 'current',
        }
# *********************************************************************************************
