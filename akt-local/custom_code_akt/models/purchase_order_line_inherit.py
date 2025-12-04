from odoo import models, fields,api,_

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
from datetime import datetime
from dateutil.relativedelta import relativedelta
from odoo.tools.float_utils import float_is_zero
from itertools import groupby
import logging

_logger = logging.getLogger(__name__)



# ***********(harika) adding approval section,commission, and few related customer fields*******************************

class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    total_commission = fields.Monetary(
        string='Total Commission', compute='_amount_all', store=True, readonly=True)
    state = fields.Selection(selection_add=[
        ('waiting', 'Waiting for Approval'),
        ('rejected', 'Rejected'),
        ('approved', 'Approved'),
    ])

    READONLY_STATES = {
        'purchase': [('readonly', True)],
        'done': [('readonly', True)],
        'cancel': [('readonly', True)],
    }

    purchase_customer = fields.Many2one('res.partner',string='Customer')
    purchase_customer_mobile_no = fields.Char(string="Customer Mobile No")
    purchase_sequence_number = fields.Char(string="Purchase sequence Number")
    po_date= fields.Date(string="Date")
    my_company_id = fields.Many2one(
        'res.company',
        string="Company",
        default=lambda self: self.env.company.id,  # Automatically fill the company
        readonly=True,  # Optional: Make it readonly if it should not be edited manually
    )

    approval_level_1 = fields.Many2one('res.users', string='Quotation Approver', domain="[('share', '=', False)]", states=READONLY_STATES)

    is_approver = fields.Boolean(
        string="Is Approver",
        compute="_compute_is_approver",
        store=False
    )

 
    state = fields.Selection(selection_add=[('draft', 'Draft PO'),("waiting","Waiting"),("approved","Approved"),('rejected', 'Rejected'),('sent','Sent')])
    
    show_approve_button = fields.Boolean(string='Show Approve Button', compute='_compute_show_approve_button', tracking=True)
    show_reject_button = fields.Boolean(string='Show Reject Button', compute='_compute_show_reject_button', tracking=True)


 


    @api.onchange('purchase_customer')
    def _compute_purchase_customer_mobile_no(self):
        for record in self:
            if record.purchase_customer:
                if record.purchase_customer.mobile:
                    record.purchase_customer_mobile_no = record.purchase_customer.mobile
                elif record.purchase_customer.phone:
                    record.purchase_customer_mobile_no = record.purchase_customer.phone




    @api.depends('approval_level_1')
    def _compute_is_approver(self):
        for record in self:
            record.is_approver = record.approval_level_1 == self.env.user


    @api.depends('state', 'approval_level_1')
    def _compute_show_approve_button(self):
        for record in self:
            record.show_approve_button = record.approval_level_1 and record.is_approver and record.state == 'waiting'

    @api.depends('state', 'approval_level_1')
    def _compute_show_reject_button(self):
        for record in self:
            record.show_reject_button = record.approval_level_1 and record.is_approver and record.state == 'waiting'



    def button_request_approval(self):
        self.ensure_one()
        if not self.approval_level_1:
            raise UserError("Please assign an approver before requesting approval.")
        self.state = 'waiting'
        self.sudo()._create_mail_activity_to_approval(self.approval_level_1)
        

        return True



    def button_approve(self):
        self.ensure_one()
        # State is changed only if the button is visible, so this check is redundant
        self.state = 'approved'
        
        self.sudo()._create_mail_activity_to_user_for_approval(self.create_uid)  
        return True

    def button_reject(self):
        self.ensure_one()
        # State is changed only if the button is visible, so this check is redundant
        self.state = 'rejected'
        self.sudo()._create_mail_activity_to_user_for_rejection(self.create_uid)
        return True


    def _create_mail_activity_to_approval(self, approval_level_1):
        # print("%%%%%%%%%%%%%%%$$$$$$$$$$$$$$$$$11111111111")
        """Create an activity for the specified approver."""
        if approval_level_1 :
            # print("%%%%%%%%%%%%%%%$$$$$$$$$$$$$$$$$222222222222222")
            activity = self.env['mail.activity'].sudo().create({
                'activity_type_id': self.env.ref('mail.mail_activity_data_todo').id,
                'date_deadline': fields.Date.today(),
                'user_id': approval_level_1.id,  # Using approval_level_1's user_id
                'res_model_id': self.env.ref('custom_code_akt.model_purchase_order').id,  # Updated model reference
                'res_id': self.id,
                'summary': 'Purchase Order: %s' % self.name,
                'note': 'Purchase Order: %s' % self.name,
                'display_name': 'Purchase Order Approval',
            })
            print("%%%%%%%%%%%%%%%%%%%%%###################",activity)
            return activity
        return False

    def _create_mail_activity_to_user_for_approval(self, create_uid):
        print("%%%%%%%%%%%%%%%$$$$$$$$$$$$$$$$$11111111111")
        """Create an activity for the specified approver."""
        if create_uid:
            print("%%%%%%%%%%%%%%%$$$$$$$$$$$$$$$$$222222222222222")
            activity = self.env['mail.activity'].sudo().create({
                'activity_type_id': self.env.ref('mail.mail_activity_data_todo').id,
                'date_deadline': fields.Date.today(),
                'user_id': create_uid.id,  # Using approval_level_1's user_id
                'res_model_id': self.env.ref('custom_code_akt.model_purchase_order').id,  # Updated model reference
                'res_id': self.id,
                'summary': 'Purchase Order: %s' % self.name,
                'note': 'Purchase Order: %s' % self.name,
                'display_name': 'Purchase Order Approval',
            })
            print("%%%%%%%%%%%%%%%%%%%%%###################",activity)
            return activity
        return False

    def _create_mail_activity_to_user_for_rejection(self, create_uid):
        print("%%%%%%%%%%%%%%%$$$$$$$$$$$$$$$$$11111111111")
        """Create an activity for the specified approver."""
        if create_uid:
            print("%%%%%%%%%%%%%%%$$$$$$$$$$$$$$$$$222222222222222")
            activity = self.env['mail.activity'].sudo().create({
                'activity_type_id': self.env.ref('mail.mail_activity_data_todo').id,
                'date_deadline': fields.Date.today(),
                'user_id': create_uid.id,  # Using approval_level_1's user_id
                'res_model_id': self.env.ref('custom_code_akt.model_purchase_order').id,  # Updated model reference
                'res_id': self.id,
                'summary': 'Purchase Order: %s' % self.name,
                'note': 'Purchase Order: %s' % self.name,
                'display_name': 'Purchase Order Rejection',
            })
            print("%%%%%%%%%%%%%%%%%%%%%###################",activity)
            return activity
        return False

    def action_rfq_send(self):
        '''
        This function opens a window to compose an email, with the edi purchase template message loaded by default
        '''
        print("%%%%%%%%%%%%%%%%%%%%%%%%")
        self.ensure_one()
        ir_model_data = self.env['ir.model.data']
        try:
            if self.env.context.get('send_rfq', False):
                template_id = ir_model_data._xmlid_lookup('purchase.email_template_edi_purchase')[2]
            else:
                template_id = ir_model_data._xmlid_lookup('purchase.email_template_edi_purchase_done')[2]
        except ValueError:
            template_id = False
        try:
            compose_form_id = ir_model_data._xmlid_lookup('mail.email_compose_message_wizard_form')[2]
        except ValueError:
            compose_form_id = False
        ctx = dict(self.env.context or {})
        ctx.update({
            'default_model': 'purchase.order',
            'active_model': 'purchase.order',
            'active_id': self.ids[0],
            'default_res_id': self.ids[0],
            'default_use_template': bool(template_id),
            'default_template_id': template_id,
            'default_composition_mode': 'comment',
            'default_email_layout_xmlid': "mail.mail_notification_layout_with_responsible_signature",
            'force_email': True,
            'mark_rfq_as_sent': True,
        })

        # In the case of a RFQ or a PO, we want the "View..." button in line with the state of the
        # object. Therefore, we pass the model description in the context, in the language in which
        # the template is rendered.
        lang = self.env.context.get('lang')
        if {'default_template_id', 'default_model', 'default_res_id'} <= ctx.keys():
            template = self.env['mail.template'].browse(ctx['default_template_id'])
            if template and template.lang:
                lang = template._render_lang([ctx['default_res_id']])[ctx['default_res_id']]

        self = self.with_context(lang=lang)
        if self.state in ['draft', 'approved']:  # Modified this line to include 'approved' state
            ctx['model_description'] = _('Request for Quotation')
        else:
            ctx['model_description'] = _('Purchase Order')

        return {
            'name': _('Compose Email'),
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'mail.compose.message',
            'views': [(compose_form_id, 'form')],
            'view_id': compose_form_id,
            'target': 'new',
            'context': ctx,
        }

    def button_confirm(self):
        for record in self:
            # Check if the state is 'approved' or 'sent'
            if record.state not in ['approved', 'sent']:
                raise UserError(_("You can only confirm an order when it is in 'Approved' or 'Sent' state."))
        # Call the super method to handle the standard functionality
        res = super(PurchaseOrder, self).button_confirm()
        # Update the state to 'purchase' if conditions are met
        for record in self:
            if record.state in ['approved', 'sent']:
                record.write({'state': 'purchase'})
        return res




 # ********************************************************************************************************************

    def button_create_bill(self):
        # Call the standard method to create the vendor bill
        action = super(PurchaseOrder, self).button_create_bill()

        # Ensure custom fields are carried over
        for order in self:
            for line in order.order_line:
                vendor_bill_line = line._prepare_vendor_bills_line()
                # Perform additional processing if necessary

        return action


        # ********************************************************************************************************

# *********************************************************************************************************************

    @api.depends('order_line.price_total', 'order_line.commission_amount')
    def _amount_all(self):
        """Compute the total amounts, subtracting commission from the subtotal."""
        for order in self:
            amount_untaxed = amount_tax = total_commission = 0.0

            for line in order.order_line:
                # Subtract commission from the line's subtotal
                amount_untaxed += line.price_subtotal
                amount_tax += line.price_tax
                total_commission += line.commission_amount

            total = amount_untaxed + amount_tax 
            currency = order.currency_id or self.env.company.currency_id
            order.update({
                'amount_untaxed': currency.round(amount_untaxed),
                'amount_tax': currency.round(amount_tax),
                'amount_total': currency.round(total),
                'total_commission': currency.round(total_commission),
            })
            # print("%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%",order.amount_total)

# **************************************(Approval,fields,commisiion)*******************
class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    #  adding the license fields and connecting with the sales order_inherit .py and contact_inheit.py
   
    duration = fields.Integer (string='License Duration(yrs)', required=True, default=0)
    license_number = fields.Char(string='License No')
    license_start_date = fields.Date(string='License Start date')

    license_expiration_date = fields.Date(string='License Expiration date')
    # no_of_licenses = fields.Integer(string='No.of Licenses', required=True, default=0)
    product_qty = fields.Float(string='No.of Licenses', digits='Product Unit of Measure', required=True,
                               compute='_compute_product_qty', store=True, readonly=False)
    subtotal_without_commission = fields.Float(string="Subtotal w/o commission",compute='_compute_subtotal_without_comsn')

    commission_percentage = fields.Float(
        string='Commission (%)',
        default=0.0,
        help="Commission percentage to apply on this line."
    )
    commission_amount = fields.Monetary(
        string='Commission Amount', compute='_compute_commission_amount',  currency_field='currency_id',store=True, readonly=True)



     # Onchange method to automatically calculate expiration date based on start date and duration
    # @api.onchange('license_start_date', 'duration')
    # def _compute_license_expiration_date(self):
    #     for record in self:
    #         if record.license_start_date and record.duration:
    #             try:
    #                 # Adding the duration in years to the start date
    #                 expiration_date = record.license_start_date + relativedelta(years=record.duration)
    #                 record.license_expiration_date = expiration_date
    #             except Exception:
    #                 raise UserError("An error occurred while calculating the license expiration date.")

    @api.constrains('license_start_date', 'license_expiration_date')
    def _check_license_dates(self):
        for record in self:
            if record.license_start_date and record.license_expiration_date:
                if record.license_expiration_date <= record.license_start_date:
                    raise ValidationError("The license expiration date must be later than the license start date.")

        

    @api.depends('product_qty', 'price_unit')
    def _compute_subtotal_without_comsn(self):
        for record in self:
            record.subtotal_without_commission = record.product_qty * record.price_unit


    @api.depends('price_unit', 'product_qty', 'commission_percentage')
    def _compute_commission_amount(self):
        """Compute the commission amount based on the percentage."""
        for line in self:
            line.commission_amount = (
                line.price_unit * line.product_qty * line.commission_percentage / 100
            )

# ****************************************************here subtotal ,total,untax amount all values************************

    @api.depends('product_qty', 'price_unit', 'taxes_id', 'commission_amount')
    def _compute_amount(self):
        """Include the commission in the subtotal and total amounts."""
        for line in self:
            # Call the original _compute_amount method
            super(PurchaseOrderLine, line)._compute_amount()
            tax_results = self.env['account.tax']._compute_taxes([line._convert_to_tax_base_line_dict()])
            totals = list(tax_results['totals'].values())[0]
            amount_tax = totals['amount_tax']
            # Subtract the commission amount from the subtotal
            line.price_subtotal -= line.commission_amount
            # Recompute the total price including the modified subtotal
            line.price_total = line.price_subtotal + amount_tax
            line.price_tax = amount_tax

#  overriding the create invoice like when the duration is passed in the salesorder it is passed in the account.move.line
 
    def _prepare_vendor_bills_line(self, **optional_values):
        vendor_bills_line_vals = super(PurchaseOrderLine, self)._prepare_vendor_bills_line(**optional_values)
    
        # Add custom fields to the invoice line
        
        vendor_bills_line_vals.update({
            'duration': self.duration,
            'license_number': self.license_number,
            'license_expiration_date': self.license_expiration_date,
            'no_of_licenses': self.no_of_licenses,
        })
        return vendor_bills_line_vals




    def _prepare_account_move_line(self, move=False):
        self.ensure_one()
        res = super(PurchaseOrderLine, self)._prepare_account_move_line(move=move)

        # Adjust the subtotal and taxes with commission
        adjusted_subtotal = self.price_subtotal - self.commission_amount
        tax_results = self.env['account.tax']._compute_taxes([self._convert_to_tax_base_line_dict()])
        totals = list(tax_results['totals'].values())[0]
        adjusted_tax = totals['amount_tax']
        adjusted_total = adjusted_subtotal + adjusted_tax

        res.update({
            'duration': self.duration,
            'license_number': self.license_number,
            'license_start_date':self.license_start_date,
            'license_expiration_date': self.license_expiration_date,
            'quantity': self.product_qty,
            'subtotal_without_commission':self.subtotal_without_commission,
            'commission_percentage': self.commission_percentage,
            'commission_amount': self.commission_amount,
            'price_subtotal': adjusted_subtotal,
            'price_total': adjusted_total,
        })

        return res  


class MailComposeMessage(models.TransientModel):
    _inherit = 'mail.compose.message'

    def _action_send_mail(self, auto_commit=False):
        """Ensure state changes only after sending email"""
        res = super(MailComposeMessage, self)._action_send_mail(auto_commit=auto_commit)

        # Check if the model is 'sale.order' and if state should be updated
        if self.model == 'purchase.order' and self.env.context.get('default_res_id'):
            purchase_order = self.env['purchase.order'].browse(self.env.context['default_res_id'])
            
            # Only update state if it's still in 'approved' state
            if purchase_order.state == 'approved':
                purchase_order.write({'state': 'sent'})
          

        return res
