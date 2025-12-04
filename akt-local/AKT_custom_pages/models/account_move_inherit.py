from odoo import models, fields, api

class AccountMove(models.Model):
    _inherit = 'account.move'


    sale_order_customer_name = fields.Char(
        string="Contact Name",
        compute="_compute_sale_order_customer",
        store=True
    )
    sale_order_customer_phone = fields.Char(
        string="Contact Phone",
        compute="_compute_sale_order_customer",
        store=True
    )
    sale_order_customer_mobile = fields.Char(
        string="Contact Mobile",
        compute="_compute_sale_order_customer",
        store=True
    )
    sale_order_customer_email = fields.Char(
        string="Contact Email",
        compute="_compute_sale_order_customer",
        store=True
    )


    @api.depends('invoice_origin')
    def _compute_sale_order_customer(self):
        for move in self:
            sale_order = self.env['sale.order'].search([('name', '=', move.invoice_origin)], limit=1)
            if sale_order:
                partner = sale_order.partner_id
                move.sale_order_customer_name = partner.name or ""
                move.sale_order_customer_phone = partner.phone or ""
                move.sale_order_customer_mobile = partner.mobile or ""
                move.sale_order_customer_email = partner.email or ""
            else:
                move.sale_order_customer_name = ""
                move.sale_order_customer_phone = ""
                move.sale_order_customer_mobile = ""
                move.sale_order_customer_email = ""


    #------- Adding the sequence number----------

    account_sequence_number = fields.Char(string="Invoice sequence number")

    #---------Sale person details----------------- 
    salesperson_email = fields.Char(string="Salesperson Email", compute='_compute_salesperson_details', store=True)
    salesperson_phone = fields.Char(string="Salesperson Phone", compute='_compute_salesperson_details', store=True)
    salesperson_designation = fields.Char(string="Salesperson Designation", compute='_compute_salesperson_details', store=True)

    @api.depends('user_id', 'company_id')
    def _compute_salesperson_details(self):
        for order in self:
            user = order.user_id
            employee = self.env['hr.employee'].search([
                ('user_id', '=', user.id),
                ('company_id', '=', order.company_id.id)], limit=1)
            
            # Check if employee exists and is associated with the correct company
            if employee:
                order.salesperson_email = user.email
                order.salesperson_phone = employee.mobile_phone or employee.work_phone
                order.salesperson_designation = employee.job_id.name if employee.job_id.name else ''
            else:
                order.salesperson_email = ''
                order.salesperson_phone = ''
                order.salesperson_designation = ''

    #---Removing the view invoice button in the emial--------- 
    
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



    

    # -------------Invoice due date remoainder-----------


    # last_reminder_date = fields.Date(string="Last Reminder Date")

    # def _send_due_date_reminders(self):
    #     """ Send reminders for unpaid invoices past their due date. """
    #     today = fields.Date.today()
    #     invoices = self.search([
    #         ('move_type', '=', 'out_invoice'),  # Customer invoices only
    #         ('state', '=', 'posted'),          # Ensure the invoice is posted
    #         ('payment_state', '!=', 'paid'),   # Invoice not fully paid
    #         ('invoice_date_due', '<=', today)  # Past or due today
    #     ])
        
    #     for invoice in invoices:
    #         # Ensure we don't spam the customer with multiple reminders per day
    #         if invoice.last_reminder_date and invoice.last_reminder_date >= today:
    #             continue

    #         # Send email reminder
    #         template = self.env.ref('AKT_custom_pages.invoice_due_reminder_template')
    #         if template:
    #             template.send_mail(invoice.id, force_send=True)

    #         # Update last reminder date
    #         invoice.last_reminder_date = today

