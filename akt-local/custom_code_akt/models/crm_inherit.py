from odoo import models, fields, api, _,exceptions
from datetime import date, timedelta
from odoo.exceptions import UserError, ValidationError



class Lead(models.Model):
    _inherit = "crm.lead"
    

    expected_revenue = fields.Monetary('Expected Revenue', currency_field='company_currency', tracking=True, required=True)
    partner_id = fields.Many2one(
        'res.partner', string='Customer', check_company=True, index=True, tracking=10,
        required=True,  # Make the field mandatory
        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]",
        help="Linked partner (optional). Usually created when converting the lead. You can find a partner by its Name, TIN, Email, or Internal Reference."
    )

    personal = fields.Char(string='Personal Emails',compute='_compute_personal_email',store=True)  # Adding another email address
    # reports_to = fields.Many2one('hr.employee', string='Reports to')
    department_selection = fields.Many2one('hr.department', string='Department')
    email_opt_out = fields.Boolean()
    industry = fields.Char()
    licence_tree_line_ids = fields.One2many(
        'licence.partner.tree', 'lead_id', string='License Tree Lines'
    )
    # ****************** reflecting salesperson same from contacts(res.partner) in lead****************************
    user_id = fields.Many2one(
        'res.users',
        string='Salesperson',
        store=True,
        readonly=False,
        required=True
    )
    @api.onchange('partner_id')
    def _compute_user_id(self):
        for lead in self:
            # print("*************************",lead.partner_id.user_id)
            lead.user_id = lead.partner_id.user_id

# ******************** adding linkedin directly from contcts ***********************************************
    linkedin_url_lead_page = fields.Char(string="LinkedIn URL",compute='_compute_linkedin_url',store=True)

    # *********************************************************
    @api.depends('partner_id')
    def _compute_linkedin_url(self):
        for record in self:
            if record.partner_id:
                record.linkedin_url_lead_page = record.partner_id.linkedin_url
            else:
                record.linkedin_url_lead_page = False


# ******************** adding personal email directly from contcts ***********************************************
    @api.depends('partner_id')
    def _compute_personal_email(self):
        for record in self:
            if record.partner_id:
                record.personal = record.partner_id.personal
            else:
                record.personal = False

#-------- WON RESTRICT----
    
    def write(self, vals):
        # Check if stage is being updated
        if 'stage_id' in vals:
            won_stage = self.env['crm.stage'].search([('is_won', '=', True)], limit=1)
            if won_stage and self.stage_id == won_stage:
                if not self.user_has_groups('sales_team.group_sale_manager'):
                    raise exceptions.UserError("Only Sales Administrators can change the stage from 'Won'.")
        
        return super().write(vals) 
# ******************** changing main tile for creating lead(comapny_name,name,opp)***********************************************
    @api.depends('partner_id')
    def _compute_name(self):
        """
        Compute the name of the lead as:
        Company Name, Contact Name's opportunity
        """
        for lead in self:
            if not lead.name and lead.partner_id:
                # Get company name if partner has a parent company
                company_name = lead.partner_id.parent_id.name if lead.partner_id.parent_id else ''
                # Get contact name from the partner
                contact_name = lead.partner_id.name or ''
                # Format the name: "Company Name, Contact Name's opportunity"
                components = [company_name, contact_name]
                name_prefix = ", ".join(filter(bool, components))
                lead.name = _("%s's opportunity") % name_prefix


    @api.onchange('partner_id')
    def _onchange_partner_id(self):
        for record in self:
            if record.partner_id:
                record.industry = record.partner_id.industry_names.name
                record.linkedin_url_lead_page = record.partner_id.linkedin_url
            else:
                record.industry = False
                record.linkedin_url_lead_page = False


        
# --------- Field to display related Sales Orders in the Sales License tab-------------------
    
    sale_order_line_ids = fields.One2many(
        'sale.order.line', 'partner_id', 
        string="Sale Order Lines",
        compute='_compute_sale_order_line_ids'
    )

    def _compute_sale_order_line_ids(self):
        for lead in self:
            if lead.partner_id:
                # Retrieve sale order lines related to the lead's partner
                lead.sale_order_line_ids = self.env['sale.order.line'].search([('order_partner_id', '=', lead.partner_id.id)])
            else:
                lead.sale_order_line_ids = False

# ------------Field to display related Purchase Orders in the Purchase License tab-----------------

    purchase_order_line_ids = fields.One2many(
        'purchase.order.line', 'partner_id', 
        string="Purchase Order Lines",
        compute='_compute_purchase_order_line_ids'
    )

    def _compute_purchase_order_line_ids(self):
        for lead in self:
            # Retrieve sales orders related to the partner
            lead.purchase_order_line_ids = self.env['purchase.order.line'].search([('partner_id', '=', lead.id)])


# ********************* to add licenec_expiration_tree view*************************************************

    license_expiration_date = fields.Date(
        string="License Expiration Date",
        compute="_compute_license_expiration_date",
        store=False,
        help="Date when the license expires, taken from the first line of license tree.",
    )

    license_expiration_days = fields.Integer(
        string="Days Until Expiration",
        compute="_compute_license_expiration_date",
        store=True,
        help="Number of days left until the license expiration date.",
    )

    license_expiration_days_display = fields.Char(
        string="Days Until Expiration (Formatted)",
        compute="_compute_license_expiration_days_display",
        store=False,
        help="Number of days left until the license expiration date, displayed as 'X days'.",
    )

    @api.depends('licence_tree_line_ids.license_expiration_date')
    def _compute_license_expiration_date(self):
        for lead in self:
            # Get the first line based on the creation order
            first_line = lead.licence_tree_line_ids[:1]
            if first_line and first_line.license_expiration_date:
                # Assign the license expiration date
                lead.license_expiration_date = first_line.license_expiration_date
                # Calculate the difference in days
                today = fields.Date.today()
                days_difference = (first_line.license_expiration_date - today).days
                # Assign the days difference to the field
                lead.license_expiration_days = days_difference
            else:
                # Clear the fields if no valid expiration date is found
                lead.license_expiration_date = False
                lead.license_expiration_days = 0


    def _compute_license_expiration_days_display(self):
        for lead in self:
            if lead.license_expiration_days:
                lead.license_expiration_days_display = f"{lead.license_expiration_days} days"
            else:
                lead.license_expiration_days_display = " "


    license_start_date = fields.Date(
        string="License Start Date",
        compute="_compute_license_start_date",
        store=False,  # Not stored, so it always computes dynamically
        help="Date when the license starts, taken from the first line of license tree.",
    )

    license_start_days = fields.Integer(
        string="Days Until License Starts",
        compute="_compute_license_start_date",
        store=True,  # This can be stored for better performance on filtering or reporting
        help="Number of days until the license starts from today.",
    )

    license_start_days_display = fields.Char(
        string="Days Since Start (Formatted)",
        compute="_compute_license_start_days_display",
        store=False,
        help="Number of days passed since the license start date, displayed as 'X days'.",
    )


   # Computation for License Start
    @api.depends('licence_tree_line_ids.license_start_date')
    def _compute_license_start_date(self):
        for lead in self:
            first_line = lead.licence_tree_line_ids[:1]  # Get the first line
            if first_line and first_line.license_start_date:
                # Assign the license start date
                lead.license_start_date = first_line.license_start_date
                # Calculate the difference in days
                today = fields.Date.today()
                days_difference = (first_line.license_start_date - today).days
                # Assign the days difference to the field
                lead.license_start_days = days_difference
            else:
                # Clear the fields if no valid start date is found
                lead.license_start_date = False
                lead.license_start_days = 0


    def _compute_license_start_days_display(self):
        for lead in self:
            if lead.license_start_days:
                lead.license_start_days_display = f"{lead.license_start_days} days"
            else:
                lead.license_start_days_display = " "



    

# *****************************************************************************************************************************

# *********************************** function for create opportunity by schedule action ********************************************
    def _check_and_create_renewal_opportunities(self):
        today = date.today()
        # Get the month 3 months ahead
        next_quarter_month = (today.month + 3 - 1) % 12 + 1
        print("NNNNNNNNNNNNNNNNNNNNNNNNNNNNN1111111111",next_quarter_month)
        next_quarter_year = today.year if next_quarter_month > today.month else today.year + 1
        print("NNNNNNNNNNNNNNNNNNNNNNNNNNNNN22222222222222222",next_quarter_year)
        # Define the start and end dates for the target month
        month_start_date = date(next_quarter_year, next_quarter_month, 1)
        next_month = (next_quarter_month % 12) + 1
        month_end_date = (date(next_quarter_year, next_month, 1) - timedelta(days=1))
        print("NNNNNNNNNNNNNNNNNNNNNNNNNNNNN333333333333333333",month_start_date,next_month,month_end_date)
         # Process new records (sale order lines)
        new_records = self.env['sale.order.line'].search([
            ('license_expiration_date', '>=', month_start_date),
            ('license_expiration_date', '<=', month_end_date),
            ('state', '=', 'sale'),
        ])
        expired_lines = self.env['licence.partner.tree'].search([
            ('license_expiration_date', '>=', month_start_date),
            ('license_expiration_date', '<=', month_end_date),
        ])
        print("New records expiring in target month:", new_records,expired_lines)
        for rec in new_records:
            print("Processing upcoming renewal line...")
            # Check if there is already an open opportunity for this client
            existing_opportunity_for_renewal = self.env['crm.lead'].search([
                ('partner_id', '=', rec.order_partner_id.id),
                ('stage_id.name', '=', 'Won')
            ])
            print("Existing opportunities:", existing_opportunity_for_renewal)
            for opportunity in existing_opportunity_for_renewal:
                if opportunity:
                    print(f"Skipping opportunity creation for {rec.license_number} as an open opportunity exists.")
                    # Create a new opportunity for the expiring license
                    opportunity_name = (f"Renewal Opportunity for {rec.order_partner_id.name} - "
                                    f"{rec.license_expiration_date.year}" )
                    new_opportunity = self.env['crm.lead'].create({
                        'name': opportunity_name,
                        'partner_id': rec.order_partner_id.id,
                        'type': 'opportunity',
                        'description': (
                            f"License expires on {rec.license_expiration_date}. "
                            f"Renewal is required for the year {rec.license_expiration_date.year}."
                        ),
                        'user_id': rec.order_id.user_id.id,  # Assign to the same salesperson as the sale order
                        'company_id': rec.company_id.id,
                    })
                    print(f"Opportunity created for@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@ {rec.license_number}.")
                    # Create a mail activity for the opportunity
                    activity_summary = f"Follow-up on Renewal Opportunity for {rec.license_number}"
                    self.env['mail.activity'].create({
                        'res_model_id': self.env['ir.model']._get_id('crm.lead'),
                        'res_id': new_opportunity.id,
                        'activity_type_id': self.env.ref('mail.mail_activity_data_todo').id,  # Generic To Do activity
                        'summary': activity_summary,
                        'user_id': rec.order_id.user_id.id,  # Assign to the same salesperson
                        'date_deadline': rec.license_expiration_date,  # Set deadline to 7 days later
                        'note': (
                            f"Ensure to follow up for the renewal of license {rec.license_number}. "
                            f"The license expires on {rec.license_expiration_date}."
                        ),
                    })
                    print(f"Mail activity created for opportunity$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$$ {new_opportunity.id}.")


            print("Licenses expiring in Jan-Dec next year (2025):", expired_lines)

        for line in expired_lines:
            print("Processing upcoming renewal line...")
            print(f"Lead ID: {line.lead_id.id}, Partner ID: {line.lead_id.partner_id.id}")
            
            # Check if there is already an open opportunity for this client
            existing_opportunity = self.env['crm.lead'].search([
                ('partner_id', '=', line.lead_id.partner_id.id),
                ('stage_id.name', '=', 'Won')
            ])

            print("Existing opportunities:", existing_opportunity)

            for opportunity in existing_opportunity:
                if opportunity:
                    print("Creating a new renewal opportunity...")
                    renewal_name = (
                        f"Renewal Opportunity for {opportunity.name} - "
                        f"{line.license_expiration_date.year}"
                    )
                    
                    new_opportunity = self.env['crm.lead'].create({
                        'name': renewal_name,
                        'partner_id': line.lead_id.partner_id.id,
                        'type': 'opportunity',
                        'description': (
                            f"License expires on {line.license_expiration_date}. "
                            f"Renewal is required for the year {line.license_expiration_date.year}."
                        ),
                        'user_id': opportunity.user_id.id if opportunity.user_id else self.env.user.id,  # Ensure user_id is set
                    })
                    
                    # Get the res_model_id for the 'crm.lead' model
                    res_model_id = self.env['ir.model']._get('crm.lead').id
                    
                    # Ensure that user_id is set before creating activity
                    user_id = line.lead_id.user_id.id if line.lead_id.user_id else self.env.user.id
                    
                    # Create follow-up activity for the license expiration date
                    self.env['mail.activity'].create({
                        'res_model_id': res_model_id,  # Correctly map the res_model_id
                        'res_id': new_opportunity.id,  # Associate activity with the new opportunity
                        'activity_type_id': self.env.ref('mail.mail_activity_data_todo').id,  # To-Do activity
                        'summary': "Follow up on license expiration date",
                        'note': (
                            f"Follow up with {line.lead_id.partner_id.name} regarding the license "
                            f"that expires on {line.license_expiration_date}."
                        ),
                        'user_id': user_id,  # Assign to the salesperson
                        'date_deadline': line.license_expiration_date,  # Follow-up on the expiration date
                    })
                    print(f"Follow-up activity scheduled on {line.license_expiration_date}.")

            

        # --------------------------------------------------------------------------------------
                 # # Send email alert to the responsible user
                 #    user = new_opportunity.user_id
                 #    if user.email:
                 #        email_subject = "Action Required: Follow-up on License Expiration"
                 #        email_body = (
                 #            f"Dear {user.name},<br/><br/>"
                 #            f"A follow-up activity has been created for the opportunity '{renewal_name}'.<br/>"
                 #            f"Details:<br/>"
                 #            f"- Client: {line.lead_id.partner_id.name}<br/>"
                 #            f"- License Expiration Date: {line.license_expiration_date}<br/><br/>"
                 #            f"Please ensure that you take the necessary actions.<br/><br/>"
                 #            f"Thank you,<br/>"
                 #            f"The Team"
                 #        )
                 #        self.env['mail.mail'].create({
                 #            'subject': email_subject,
                 #            'email_to': user.email,
                 #            'body_html': email_body,
                 #            'auto_delete': True,
                 #            'email_from': self.env.user.email ,
                 #        }).send()



    def _compute_sale_order_line_ids(self):
        for lead in self:
            if lead.partner_id:
                # Retrieve sale order lines related to the lead's partner
                lead.sale_order_line_ids = self.env['sale.order.line'].search([('order_partner_id', '=', lead.partner_id.id)])
            else:
                lead.sale_order_line_ids = False


# ------------Field to display related Purchase Orders in the Purchase License tab-----------------

    purchase_order_line_ids = fields.One2many(
        'purchase.order.line', 'partner_id', 
        string="Purchase Order Lines",
        compute='_compute_purchase_order_line_ids'
    )

    def _compute_purchase_order_line_ids(self):
        for lead in self:
            # Retrieve sales orders related to the partner
            lead.purchase_order_line_ids = self.env['purchase.order.line'].search([('partner_id', '=', lead.id)])


class LicencePartnerTree(models.Model):
    _name = "licence.partner.tree"

    duration = fields.Integer (string='License Duration(yrs)', required=True, default=0)
    license_number = fields.Char(string='License No')
    license_start_date = fields.Date(string='License Start date')
    license_expiration_date = fields.Date(string='License Expiration date')

     # ***************licenece_expiration in tree view *************************************
    lead_id = fields.Many2one('crm.lead', string='Related Lead')
    # ****************************************************************************************
    no_of_licenses = fields.Integer(string='No.of Licenses', required=True, default=0)
    product_id = fields.Many2one('product.product',string='Product Name')   
    licence_partner_tree_id = fields.Many2one('crm.lead', string="Tree Partners")

    # Adding Many2many field for attachments
    attachment_ids = fields.Many2many(
        'ir.attachment',
        'licence_partner_tree_attachment_rel',
        'licence_partner_tree_id',
        'attachment_id',
        string='Attachments'
    )

    # adding the create method to aviod the error of the " sorry, you are not allowed to access this document"
   
    # @api.model
    # def create(self, vals):
    #     licenses_record = super(LicencePartnerTree,self).create(vals)
    #     for license in licenses_record:
    #         if license.attachment_ids:
    #             license.attachment_ids.write({'res_model': self._name, 'res_id': license.id})
        
    #     return licenses_record

    

