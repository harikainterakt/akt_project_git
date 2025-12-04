from odoo import models, fields,api,_
from odoo.exceptions import UserError, ValidationError


# **********(harika) adding Approvals,for send email,proforma *****************************************


class SaleOrder(models.Model):
    _inherit = 'sale.order'


 
    READONLY_STATES = {
        'purchase': [('readonly', True)],
        'done': [('readonly', True)],
        'cancel': [('readonly', True)],
    }

    approval_level_1 = fields.Many2one('res.users', string='Quotation Approver*', domain="[('share', '=', False)]", states=READONLY_STATES)
    approval_level_2 = fields.Many2one('res.users', string='Proforma Approver*', domain="[('share', '=', False)]", states=READONLY_STATES)

   

    is_approver = fields.Boolean(
        string="Is Approver",
        compute="_compute_is_approver",
        store=False
    )


    state = fields.Selection(selection_add=[('draft', 'Draft'),("waiting","Waiting"),("approved","Approved"),('rejected', 'Rejected'),('sent','Sent'),("pwaiting","P-Waiting"),("papproved","P-Approved"),('prejected', 'P-Rejected'),('psent','Psent'),('sale','Sales Order'),('done', "Locked"),('cancel', "Cancelled"),])
    
    show_approve_button = fields.Boolean(string='Show Approve Button', compute='_compute_show_approve_button', tracking=True)
    show_reject_button = fields.Boolean(string='Show Reject Button', compute='_compute_show_reject_button', tracking=True)

    # show_papprove_button = fields.Boolean(string='Show Approve Button', compute='_compute_show_papprove_button', tracking=True)
    # show_preject_button = fields.Boolean(string='Show Reject Button', compute='_compute_show_preject_button', tracking=True)


  
# ************* compute show approve reject buttons*************************************
    @api.depends('approval_level_1')
    def _compute_is_approver(self):
        for record in self:
            record.is_approver = record.approval_level_1 == self.env.user


    @api.depends('state', 'approval_level_1')
    def _compute_show_approve_button(self):
        for record in self:
            record.show_approve_button = record.is_approver and record.state in ['waiting', 'pwaiting']

    # Compute Show Reject Button (Only visible to the assigned approver)
    @api.depends('state', 'approval_level_1')
    def _compute_show_reject_button(self):
        for record in self:
            record.show_reject_button = record.is_approver and record.state in ['waiting', 'pwaiting']

    
# ******************************************************************************************

# ************** buttons request for approval actions*******************************************


    def button_request_approval(self):
        self.ensure_one()
        if not self.approval_level_1:
            raise UserError("Please assign an approver before requesting approval.")
        self.state = 'waiting'

        self.sudo()._create_mail_activity_to_approval(self.approval_level_1)
        

        return True

    def button_request_papproval(self):
        self.ensure_one()
        if not self.approval_level_2:
            raise UserError("Please assign an approver before requesting approval.")
        self.state = 'pwaiting'
        self.sudo()._create_mail_activity_to_approval(self.approval_level_2)
        

        return True



# ****************** buttons Approve,Reject buttons ***************************************

    def button_approve(self):
        self.ensure_one()
        # State is changed only if the button is visible, so this check is redundant
        if self.state == 'waiting':
            self.state = 'approved'
        elif self.state == 'pwaiting':
            self.state = 'papproved'
        
        self.sudo()._create_mail_activity_to_user_for_approval(self.create_uid)  
        return True

    def button_reject(self):
        self.ensure_one()
        # State is changed only if the button is visible, so this check is redundant
        if self.state == 'waiting':
            self.state = 'rejected'

        elif self.state == 'pwaiting':
            self.state = 'prejected'
        self.sudo()._create_mail_activity_to_user_for_rejection(self.create_uid).action_done()
        return True


    # def button_papprove(self):
    #     self.ensure_one()
    #     # State is changed only if the button is visible, so this check is redundant
    #     if self.state == 'pwaiting':
    #         self.state = 'papproved'
        
    #     self.sudo()._create_mail_activity_to_user_for_approval(self.create_uid)  
    #     return True

    # def button_preject(self):
    #     self.ensure_one()
    #     # State is changed only if the button is visible, so this check is redundant
    #     if self.state == 'pwaiting':
    #         self.state = 'prejected'
    #     self.sudo()._create_mail_activity_to_user_for_rejection(self.create_uid).action_done()
    #     return True


# ********************************************************************************************************************


# *********************** creating mail activity remainders for approver************************************************************

    def _create_mail_activity_to_approval(self, approval_level_1):
        """Create an activity for the specified approver."""
        print("%%%%%%%%%%%%%%%$$$$$$$$$$$$$$$$$1111111111")
        if approval_level_1 :
            print("%%%%%%%%%%%%%%%$$$$$$$$$$$$$$$$$222222222222222")
            activity = self.env['mail.activity'].sudo().create({
                'activity_type_id': self.env.ref('mail.mail_activity_data_todo').id,
                'date_deadline': fields.Date.today(),
                'user_id': approval_level_1.id,  # Using approval_level_1's user_id
                'res_model_id': self.env.ref('custom_code_akt.model_sale_order').id,  # Updated model reference
                'res_id': self.id,
                'summary': 'Sale Order: %s' % self.name,
                'note': 'Sale Order: %s' % self.name,
                'display_name': 'Sale Order Approval',
            })
            print("%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%",activity)
            return activity
        return False


# *********************** creating mail activity remainders for user(Approved) ************************************************************


    def _create_mail_activity_to_user_for_approval(self, create_uid):
        print("Called with create_uid:", create_uid)
        """Create an activity for the specified approver."""
        if create_uid:
            print("Creating activity for user:", create_uid.name)
            activity = self.env['mail.activity'].sudo().create({
                'activity_type_id': self.env.ref('mail.mail_activity_data_todo').id,
                'date_deadline': fields.Date.today(),
                'user_id': create_uid.id,  # Using create_uid's user_id
                'res_model_id': self.env.ref('custom_code_akt.model_sale_order').id,  # Updated model reference
                'res_id': self.id,
                'summary': f'Sale Order: {self.name}',
                'note': f'Sale Order: {self.name}',
                'display_name': 'Sale Order Approval',
            })
            print("Activity created successfully:", activity)
            return activity
        else:
            print("No create_uid provided. Activity creation skipped.")
        return False


# *********************** creating mail activity remainders for user(Rejected) ************************************************************

    def _create_mail_activity_to_user_for_rejection(self, create_uid):
        print("%%%%%%%%%%%%%%%$$$$$$$$$$$$$$$$$11111111111")
        """Create an activity for the specified approver."""
        if create_uid:
            print("%%%%%%%%%%%%%%%$$$$$$$$$$$$$$$$$222222222222222")
            activity = self.env['mail.activity'].sudo().create({
                'activity_type_id': self.env.ref('mail.mail_activity_data_todo').id,
                'date_deadline': fields.Date.today(),
                'user_id': create_uid.id,  # Using approval_level_1's user_id
                'res_model_id': self.env.ref('custom_code_akt.model_sale_order').id,  # Updated model reference
                'res_id': self.id,
                'summary': 'Sale Order: %s' % self.name,
                'note': 'Sale Order: %s' % self.name,
                'display_name': 'Sale Order Rejection',
            })
            print("%%%%%%%%%%%%%%%%%%%%%###################",activity)
            return activity
        return False



# **********overriding send by email button****************************************************************************

    def action_quotation_send(self):
        """
        Extend to handle custom state changes and call the parent method.
        """
        self.ensure_one()  # Ensure only one record is processed at a time

        # Fetch mail template based on the context or default
        lang = self.env.context.get('lang')
        mail_template = self._find_mail_template()
        if mail_template and mail_template.lang:
            lang = mail_template._render_lang(self.ids)[self.id]

        ctx = {
            'default_model': 'sale.order',
            'default_res_id': self.id,
            'default_use_template': bool(mail_template),
            'default_template_id': mail_template.id if mail_template else None,
            'default_composition_mode': 'comment',
            'mark_so_as_sent': True,
            'default_email_layout_xmlid': 'mail.mail_notification_layout_with_responsible_signature',
            'proforma': self.env.context.get('proforma', False),
            'force_email': True,
            'model_description': self.with_context(lang=lang).type_name,
            'change_state_after_send': self.state == 'approved'  # Ensure flag is passed
        }

        # Open the email composition wizard
        return {
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'mail.compose.message',
            'views': [(False, 'form')],
            'view_id': False,
            'target': 'new',
            'context': ctx,
        }

# *****************************************************************************************************************


# *******overriding button_confirm*******************************************************************************************

    def button_confirm(self):
        for record in self:
            # Check if the state is 'approved' or 'sent'
            if record.state not in ['approved', 'sent']:
                raise UserError(_("You can only confirm an order when it is in 'Approved' or 'Sent' state."))
        # Call the super method to handle the standard functionality
        res = super(SalesOrder, self).button_confirm()
        # Update the state to 'purchase' if conditions are met
        for record in self:
            if record.state in ['approved', 'sent']:
                record.write({'state': 'sale'})
        return res



# ************************************************************************************
    # @api.depends('approval_level_1','approval_level_2')
    # def _compute_is_approver(self):
    #     for order in self:
    #         order.is_approver = (self.env.user.employee_id == order.approval_level_1.employee_id or
    #                              self.env.user.employee_id == order.approval_level_2.employee_id)


    # @api.depends('approval_level_1','approval_level_2')
    # def _compute_is_approver(self):
    #     for order in self:
    #         order.is_approver = self.env.user.employee_id == order.approval_level_1.employee_id
    #         order.is_approver = self.env.user.employee_id == order.approval_level_2.employee_id

   

#  Sale_order_line

class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'
    
    partner_id = fields.Many2one('res.users', string='Customer')
    
    duration = fields.Integer (string='License Duration(yrs)', required=True, default=0)
    license_number = fields.Char(string='License No')
    license_start_date = fields.Date(string='License Start date')
    license_expiration_date = fields.Date(string='License Expiration date')
    no_of_licenses = fields.Integer(string='No.of Licenses', required=True, default=0)
    is_renewal = fields.Selection(
        selection=[('yes', 'Yes'), ('no', 'No')],
        string='Is Renewal',
        default='yes',
        # help="Indicates if this sale order is a renewal for a future order."
    )




class MailComposeMessage(models.TransientModel):
    _inherit = 'mail.compose.message'

    def _action_send_mail(self, auto_commit=False):
        """Ensure state changes only after sending email"""
        res = super(MailComposeMessage, self)._action_send_mail(auto_commit=auto_commit)

        # Check if the model is 'sale.order' and if state should be updated
        if self.model == 'sale.order' and self.env.context.get('default_res_id'):
            sale_order = self.env['sale.order'].browse(self.env.context['default_res_id'])
            
            # Only update state if it's still in 'approved' state
            if sale_order.state == 'approved':
                sale_order.write({'state': 'sent'})
            elif sale_order.state == 'papproved':
                sale_order.write({'state': 'psent'})

        return res
