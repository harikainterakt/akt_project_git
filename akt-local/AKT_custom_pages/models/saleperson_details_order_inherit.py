import logging

from odoo import models, fields, api,_

_logger = logging.getLogger(__name__)


class SaleOrder(models.Model):
    _inherit = 'sale.order'

     #------------- Contact's Information------------------

    contact_name = fields.Char(string="Contact Name", related='partner_id.name', store=True)
    contact_phone = fields.Char(string="Contact Phone", related='partner_id.phone', store=True)
    contact_email = fields.Char(string="Contact Email", related='partner_id.email', store=True)

    #------------- Salesperson's Information------------------

    salesperson_email = fields.Char(string="Salesperson Email", compute='_compute_salesperson_details', store=True)
    salesperson_phone = fields.Char(string="Salesperson Phone", compute='_compute_salesperson_details', store=True)
    salesperson_designation = fields.Char(string="Salesperson Designation", compute='_compute_salesperson_details', store=True)
    
    # --------------Sales sequence Number-----------------

    sale_sequence_number = fields.Char(string="Sale sequence number")

    # --function for the sale'e person details to reflect from the employee--------------
    
    @api.depends('user_id', 'company_id')
    def _compute_salesperson_details(self):
        for order in self:
            user = order.user_id
            employee = self.env['hr.employee'].search([
                ('user_id', '=', user.id),
                ('company_id', '=', order.company_id.id)
            ], limit=1)

            order.salesperson_email = user.email if user.email else "N/A"
            order.salesperson_phone = "N/A"
            order.salesperson_designation = "N/A"

            if employee:
                phone = employee.mobile_phone or employee.work_phone
                order.salesperson_phone = phone if phone and phone.strip() else "N/A"
                order.salesperson_designation = employee.job_id.name or "N/A"

    #-----------  reflecting the about company description in the sale order----------------------

    company_description = fields.Text(
        string="Company Description",compute="_compute_company_description",
        store=True    
    )
    
    @api.depends('company_id')
    def _compute_company_description(self):
        for order in self:
            order.company_description = order.company_id.description or "No Description Available"



    #---Removing the view quotaion button in the emial--------- 
    
    def _notify_get_recipients_groups(self, msg_vals=None):
        """ Remove button access for customers in email notifications """
        groups = super()._notify_get_recipients_groups(msg_vals=msg_vals)

        if not self:
            return groups

        self.ensure_one()

        # Disable button access for portal customers
        for group in groups:
            if group[0] in ('portal_customer', 'portal'):
                group[2]['has_button_access'] = False
                group[2].pop('button_access', None)  # Remove the button access completely

        return groups
