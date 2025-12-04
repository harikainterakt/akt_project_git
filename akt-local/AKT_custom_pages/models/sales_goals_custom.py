from odoo import models, fields, api,_
import re
from odoo.exceptions import UserError


class SalesGoalsCustom(models.Model):
    _name = 'sales.goals.custom'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Sales Goals Tracking'
    _rec_name = 'display_sales_goal_name'



   
    display_sales_goal_name = fields.Char(string="Name", compute="_compute_display_name", store=True)
    company_id_in_sales_goals = fields.Many2one('res.company', string="Company", required=True, default=lambda self: self.env.company)
    salesperson = fields.Many2one('res.users', string="salesperson",domain="[('company_ids', 'in', [company_id_in_sales_goals])]")
    sales_goals_team_name = fields.Char(string='Sales Team Name')
    
    target_amount = fields.Float(string="Target Amount", required=True,tracking=True)
    achieved_target_of_salesperson = fields.Float(string="Achieved By Salesperson")
    target_achieved_percentage = fields.Float(
        string="Target Achieved (%)",
        compute="_compute_target_achieved_percentage",
        store=True
    )
    Manger_for_salesperson= fields.Many2one('res.partner',string="Manager")
    month = fields.Selection([
        ('01', 'January'), ('02', 'February'), ('03', 'March'),
        ('04', 'April'), ('05', 'May'), ('06', 'June'),
        ('07', 'July'), ('08', 'August'), ('09', 'September'),
        ('10', 'October'), ('11', 'November'), ('12', 'December')
    ], string="Month", required=True)
    year = fields.Selection(
        [(str(year), str(year)) for year in range(2018, 2060)],
        string="Year", default=str(fields.Date.today().year))
    


    # ***********************removed from UI but exist********************************************************
    salesperson_name = fields.Many2one('res.partner', string="Partner", domain="[('company_id', '=', company_id_in_sales_goals)]")
    # ********************************************************************************************************************


# *************************************** display record name as **************************************
    @api.depends('salesperson')
    def _compute_display_name(self):
        for record in self:
            
            if record.salesperson:
                record.display_name = f"{record.salesperson.name} Goal"
            else:
                record.display_name = "Goal"
   

# **************************** target achieved by individual in %   **********************************

    @api.depends("target_amount", "achieved_target_of_salesperson")
    def _compute_target_achieved_percentage(self):
        for record in self:
            if record.target_amount > 0:
                record.target_achieved_percentage = (record.achieved_target_of_salesperson / record.target_amount) * 100
            else:
                record.target_achieved_percentage = 0
    

# ***************************** creating new record in sale target akt***************************************

    @api.model
    def create(self, vals):
        """Prevent duplicate sales goals, then create a record in Sales Target AKT if no duplicate exists."""
        
        salesperson_id = vals.get('salesperson')
        month = vals.get('month')
        year = vals.get('year')

        # Check for existing record in `sales.goals.custom`
        existing_custom = self.env['sales.goals.custom'].search([
            ('salesperson', '=', salesperson_id),
            ('month', '=', month),
            ('year', '=', year)
        ], limit=1)



        if existing_custom :
            salesperson_name = self.env['res.users'].browse(salesperson_id).name
            month_name = dict(self._fields['month'].selection).get(month, month)
            
            raise UserError(f"A sales goal for {salesperson_name} is already created for {month_name} {year}. Please check Sales goals Menu.")

        # If no duplicate, create the sales goal
        record = super(SalesGoalsCustom, self).create(vals)
        print("Creating Sales Goal for Salesperson:", record.salesperson.id, "Logged-in User (Admin):", self.env.user.id)

        # Check if Sales Target AKT exists for the same salesperson, month, and year
        sales_target = self.env['sales.target.akt'].search([
            ('salesperson', '=', record.salesperson.id),
            ('month', '=', record.month),
            ('year', '=', record.year),
        ], limit=1)

        print("Updating Sales Target AKT:", sales_target)
        
        if not sales_target:
            # Create a new Sales Target AKT entry
            self.env['sales.target.akt'].create({
                'salesperson': record.salesperson.id,
                'month': record.month,
                'year': record.year,
                'your_target': record.target_amount,
                'achieved_target': record.achieved_target_of_salesperson
            })
        else:
            # Update existing Sales Target AKT record
            sales_target.write({
                'your_target': record.target_amount,
                'achieved_target': record.achieved_target_of_salesperson
            })

        return record


# *********************************** updating values of existing record in sales target akt and sales gals team ***********************************

    def write(self, vals):
        """Update sales goals and reflect changes in Sales Target and Sales Team Members."""
        if self.env.context.get('prevent_recursion'):
            return super(SalesGoalsCustom, self).write(vals)  # Prevent infinite recursion

        res = super(SalesGoalsCustom, self).write(vals)

        for record in self:
            # Update Sales Target (sales.target.akt)
            sales_target = self.env['sales.target.akt'].search([
                ('salesperson', '=', record.salesperson.id),
                ('month', '=', record.month),
                ('year', '=', record.year),
            ], limit=1)

            if sales_target:
                update_vals = {}
                if 'target_amount' in vals:
                    update_vals['your_target'] = vals['target_amount']
                if 'achieved_target_of_salesperson' in vals:
                    update_vals['achieved_target'] = vals['achieved_target_of_salesperson']
                if update_vals:
                    sales_target.sudo().with_context(prevent_recursion=True).write(update_vals)

            # **Update Sales Team Members (sales.goals.team.members)**
            sales_team_member = self.env['sales.goals.team.members'].search([
                ('salesperson', '=', record.salesperson.id),
                ('month', '=', record.month),
                ('year', '=', record.year),
            ], limit=1)

            if sales_team_member:
                update_vals = {}
                if 'target_amount' in vals:
                    update_vals['target_amount'] = vals['target_amount']
                if 'sales_goals_team_name' in vals:
                    update_vals['sales_goals_team_name'] = vals['sales_goals_team_name']
                if update_vals:
                    sales_team_member.sudo().with_context(prevent_recursion=True).write(update_vals)

        return res


# ********************** removing records in sales goals custom that should reflcet in sale target akt***************************

    def unlink(self):
        """Delete sales goals and remove related records without infinite recursion."""
        if self.env.context.get('prevent_recursion'):
            return super(SalesGoalsCustom, self).unlink() 


        for record in self:
            # Find and delete the corresponding sales target record
            sales_target = self.env['sales.target.akt'].search([
                ('salesperson', '=', record.salesperson.id),
                ('month', '=', record.month),
                ('year', '=', record.year),
                ('your_target', '=', record.target_amount)
            ], limit=1)

            # If a matching sales target exists, delete it
            if sales_target:
                sales_target.with_context(prevent_recursion=True).unlink()

            # Find and delete the corresponding sales team member record
            sales_team_member = self.env['sales.goals.team.members'].search([
                ('salesperson', '=', record.salesperson.id),
                ('month', '=', record.month),
                ('year', '=', record.year),
                ('target_amount', '=', record.target_amount)
            ], limit=1)
            if sales_team_member:
                sales_team_member.with_context(prevent_recursion=True).unlink()

        return super(SalesGoalsCustom, self).unlink()

       
# ************************************************************************************************************************
# *************************************************************************************************************************************
# ************************************************************************************************************************************



class SalesTargetAkt(models.Model):
    _name = 'sales.target.akt'
    _description = 'Sales Target AKT'
    _inherit = ['mail.thread', 'mail.activity.mixin'] 
    _rec_name = 'display_sales_target_akt_name'



    display_sales_target_akt_name = fields.Char(string="Name", compute="_compute_display_sales_target_akt_name", store=True)
    salesperson = fields.Many2one('res.users', string="Salesperson", required=True)
    month = fields.Selection([
        ('01', 'January'), ('02', 'February'), ('03', 'March'),
        ('04', 'April'), ('05', 'May'), ('06', 'June'),
        ('07', 'July'), ('08', 'August'), ('09', 'September'),
        ('10', 'October'), ('11', 'November'), ('12', 'December')
    ], string="Month", required=True, readonly=True)

    year = fields.Selection(
        [(str(year), str(year)) for year in range(2018, 2040)],
        string="Year", default=str(fields.Date.today().year), required=True, readonly=True)

    your_target = fields.Float(string="Your Target", readonly=True)
    
    achieved_target = fields.Float(string="Achieved Target", compute="_compute_achieved_target", tracking=True)

    achieved_target_percentage = fields.Float(
        string="Target Achieved (%)",
        compute="_compute_achieved_target_percentage",
        
    )

    sales_target_to_be_achieved = fields.Float(
        string="Target Yet to be Achieved",
        compute="_compute_target_difference"
    )

    excess_target_achieved = fields.Float(
        string="Excess Target Achieved",
        compute="_compute_target_difference"
    )

# *************************************** display record name as **************************************
    @api.depends('salesperson')
    def _compute_display_sales_target_akt_name(self):
        for record in self:
            if record.salesperson:
                record.display_sales_target_akt_name = f"{record.salesperson.name} Target" 


# ************************** computing acheived target % in sale target akt ***************************************************************
    @api.depends("your_target", "achieved_target")
    def _compute_achieved_target_percentage(self):
        for record in self:
            if record.your_target > 0:
                record.achieved_target_percentage  = (record.achieved_target / record.your_target) * 100
            else:
                record.achieved_target_percentage  = 0
   


    @api.depends('salesperson', 'month', 'year')
    def _compute_achieved_target(self):
        for record in self:
            total = 0.0  # Default value

            if record.salesperson and record.month and record.year:
                opportunities = self.env['crm.lead'].search([
                    ('user_id', '=', record.salesperson.id),
                    ('stage_id.is_won', '=', True),  # Filter only Closed Won opportunities
                ])

                # Filter opportunities where date_closed month and year match the selected month & year
                filtered_opportunities = opportunities.filtered(lambda opp:
                    opp.date_closed and
                    opp.date_closed.strftime('%m') == record.month and
                    opp.date_closed.strftime('%Y') == record.year
                )

                # Sum expected revenue of matched opportunities
                total = sum(filtered_opportunities.mapped('expected_revenue'))

            record.achieved_target = total

              # 🔄 Update Sales Goals Custom
            sales_goal_custom = self.env['sales.goals.custom'].search([
                ('salesperson', '=', record.salesperson.id),
                ('month', '=', record.month),
                ('year', '=', record.year),
                ('target_amount', '=', record.your_target)
            ], limit=1)

            if sales_goal_custom:
                sales_goal_custom.achieved_target_of_salesperson = total

            # 🔄 Update Sales Goals Team Members
            sales_goals_team_member = self.env['sales.goals.team.members'].search([
                ('salesperson', '=', record.salesperson.id),
                ('month', '=', record.month),
                ('year', '=', record.year),
                ('target_amount', '=', record.your_target)
            ])

            if sales_goals_team_member:
                sales_goals_team_member.write({'achieved_target': total})

    # @api.depends('salesperson', 'month', 'year')
    # def _compute_achieved_target(self):
    #     for record in self:
    #         total = 0.0  # Default

    #         if record.salesperson and record.month and record.year:
    #             sale_orders = self.env['sale.order'].search([
    #                 ('user_id', '=', record.salesperson.id),
    #                 ('state', 'in', ['sale', 'done']),
    #             ])

    #             # Match month and year with current record
    #             filtered_orders = sale_orders.filtered(lambda so:
    #                 so.date_order and
    #                 so.date_order.strftime('%m') == record.month and
    #                 so.date_order.strftime('%Y') == record.year
    #             )

    #             # Sum total of filtered orders
    #             total = sum(filtered_orders.mapped('amount_total'))

    #         record.achieved_target = total

    #          # 🔄 Update Sales Goals Custom
    #         sales_goal_custom = self.env['sales.goals.custom'].search([
    #             ('salesperson', '=', record.salesperson.id),
    #             ('month', '=', record.month),
    #             ('year', '=', record.year),
    #             ('target_amount', '=', record.your_target)
    #         ], limit=1)

    #         if sales_goal_custom:
    #             sales_goal_custom.achieved_target_of_salesperson = total

    #         # 🔄 Update Sales Goals Team Members
    #         sales_goals_team_member = self.env['sales.goals.team.members'].search([
    #             ('salesperson', '=', record.salesperson.id),
    #             ('month', '=', record.month),
    #             ('year', '=', record.year),
    #             ('target_amount', '=', record.your_target)
    #         ])

    #         if sales_goals_team_member:
    #             sales_goals_team_member.write({'achieved_target': total})


    @api.depends("your_target", "achieved_target")
    def _compute_target_difference(self):
        for record in self:
            if record.your_target :
                if record.achieved_target < record.your_target:
                    record.sales_target_to_be_achieved = record.your_target - record.achieved_target
                    record.excess_target_achieved = 0.0
                elif record.achieved_target > record.your_target:
                    record.sales_target_to_be_achieved = 0.0
                    record.excess_target_achieved = record.achieved_target - record.your_target
                else:
                    record.sales_target_to_be_achieved = 0.0
                    record.excess_target_achieved = 0.0
            else:
                record.sales_target_to_be_achieved = 0.0
                record.excess_target_achieved = 0.0



# *********** updating achieved target of salesperson in sale goal custom & sale goal team members in sale goals team ******************************


    # def write(self, vals):
    #     """Ensure updates in Sales Target are reflected in both Sales Goals Custom and Sales Goals Team."""
    #     res = super(SalesTargetAkt, self).write(vals)

    #     if 'achieved_target' in vals:
    #         for record in self:
    #             # Update Sales Goals Custom
    #             sales_goal_custom = self.env['sales.goals.custom'].search([
    #                 ('salesperson', '=', record.salesperson.id),
    #                 ('month', '=', record.month),
    #                 ('year', '=', record.year),
    #                 ('target_amount','=',record.your_target)
    #             ], limit=1)

    #             if sales_goal_custom:
    #                 sales_goal_custom.write({'achieved_target_of_salesperson': vals['achieved_target']})

    #             # Update Sales Goals Team (Tree View)
    #             sales_goals_team_member = self.env['sales.goals.team.members'].search([
    #                 ('salesperson', '=', record.salesperson.id),
    #                 ('month', '=', record.month),
    #                 ('year', '=', record.year),
    #                 ('target_amount','=',record.your_target)
    #             ])
                
    #             if sales_goals_team_member:
    #                 sales_goals_team_member.write({'achieved_target': vals['achieved_target']})

    #     return res

# *************************************************************************************************************************
# *****************************************************************************************************************************
# ************************************************************************************************************************************



# ***************************************** sales team goals***************************************************************
class SalesGoalsTeam(models.Model):
    _name = 'sales.goals.team'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Sales Goals Team '
    _rec_name = 'display_sales_goals_team_name'



    company_id_in_sales_goals_team = fields.Many2one(
        'res.company', string="Company", required=True, default=lambda self: self.env.company
    )

    display_sales_goals_team_name = fields.Char(string="Name", compute="_compute_display_sales_team_name", store=True)
    sales_goals_team_name = fields.Char(string='Sales Team Name')
    Manger_for_sales_team= fields.Many2one('res.partner',string="Sales Team Manager")
    month = fields.Selection([
        ('01', 'January'), ('02', 'February'), ('03', 'March'),
        ('04', 'April'), ('05', 'May'), ('06', 'June'),
        ('07', 'July'), ('08', 'August'), ('09', 'September'),
        ('10', 'October'), ('11', 'November'), ('12', 'December')
    ], string="Month", required=True)
    year = fields.Selection(
        [(str(year), str(year)) for year in range(2018, 2060)],
        string="Year", default=str(fields.Date.today().year))
   
    team_target_amount = fields.Float(string="Team Target Amount", required=True,tracking=True)
    team_achieved_target_display = fields.Float(string="Team Achieved Target",compute="_compute_team_achieved_target")
    team_target_achieved_percentage = fields.Float(
        string="Team Achieved  Target (%)",
        compute="_compute_team_target_achieved_percentage",
        store=True
    )
    sales_team_members_ids = fields.One2many(
        'sales.goals.team.members', 'sales_goals_team_id', string="Sales Team Members",tracking=True)

    # ********************************* removed but exist**************************************************
    sales_team_name = fields.Many2many('res.users',string="Sales Team")
    sales_team_members = fields.Many2many('res.partner', string="Sales Team Members",domain="[('company_id', '=', company_id_in_sales_goals_team)]")

    # ***************************************************************************************************


# *************************************** display record name as **************************************

    @api.depends('sales_goals_team_name')
    def _compute_display_sales_team_name(self):
        for record in self:
            if record.sales_goals_team_name:
                record.display_sales_goals_team_name = f"{record.sales_goals_team_name} Team Goal"   
# *********************** team achieved target compute*****************************************************

    @api.depends('sales_team_members_ids.achieved_target')
    def _compute_team_achieved_target(self):
        """Calculate the total achieved target by summing all team members' achieved targets."""
        for record in self:
            total_achieved = sum(record.sales_team_members_ids.mapped('achieved_target'))
            record.team_achieved_target_display = total_achieved

# *********************** team achieved target in % compute*****************************************************
    @api.depends('team_target_amount', 'team_achieved_target_display')
    def _compute_team_target_achieved_percentage(self):
        """Calculate the percentage of the achieved target against the total team target."""
        for record in self:
            print("############TTTTTTTTTTTTTTTT",record.team_target_amount)
            if record.team_target_amount > 0:
                record.team_target_achieved_percentage = (record.team_achieved_target_display / record.team_target_amount) * 100
                print("###############################",record.team_target_achieved_percentage)
            else:
                record.team_target_achieved_percentage = 0

# ************* giving restriction to month changes in sales goals team*************************************

    def write(self, vals):
        for record in self:
            if 'month' in vals and record.sales_team_members_ids:
                raise UserError(_("You cannot change the month because there are sales team members assigned. Please delete them first if you want to modify the month."))

        return super(SalesGoalsTeam, self).write(vals)



# ************************** adding sales members in sales team members******************************

    def action_open_add_members_wizard(self):
        """Open the wizard to add a new sales team member."""
        return {
            'name': 'Add Sales Team Members',
            'type': 'ir.actions.act_window',
            'res_model': 'sales.goals.team.members.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_sales_goals_team_id': self.id}
        }

# ********************************************************************************************************************
# *********************************************************************************************************************
# ***************************************************************************************************************************


 # ********************************************************************************************************

class SalesGoalsTeamMembers(models.Model):
    _name = 'sales.goals.team.members'
    _inherit = ['mail.thread', 'mail.activity.mixin']


    _description = 'Sales Goals Team Members'

    company_id_in_sales_goals_team = fields.Many2one(
        'res.company', string="Company", required=True, default=lambda self: self.env.company
    )

    sales_goals_team_id = fields.Many2one('sales.goals.team', string="Sales Team", required=True,tracking=True)
    sales_goals_team_name = fields.Char(string='Sales Team Name')
    salesperson = fields.Many2one('res.users', string="Salesperson", required=True,domain="[('company_ids', 'in', [company_id_in_sales_goals_team])]")
    Manger_for_salesperson= fields.Many2one('res.partner',string="Manager")
    achieved_target = fields.Float(string="Achieved Target",readonly="1")
    month = fields.Selection([
        ('01', 'January'), ('02', 'February'), ('03', 'March'),
        ('04', 'April'), ('05', 'May'), ('06', 'June'),
        ('07', 'July'), ('08', 'August'), ('09', 'September'),
        ('10', 'October'), ('11', 'November'), ('12', 'December')
    ], string="Month", compute="_compute_month_year", store=True,readonly="1")
    year = fields.Selection(
        [(str(year), str(year)) for year in range(2018, 2060)],
        string="Year", compute="_compute_month_year",store=True,readonly="1")
    target_amount =  fields.Float(string="Salesperson Target", store=True, required=True,tracking=True)



    @api.depends('sales_goals_team_id')
    def _compute_month_year(self):
        """Compute month and year from related Sales Goals Team"""
        for record in self:
            if record.sales_goals_team_id:
                record.month = record.sales_goals_team_id.month
                record.year = record.sales_goals_team_id.year
            else:
                record.month = False
                record.year = False

    def write(self, vals):
        for record in self:
            if 'target_amount' in vals:
                old_value = record.target_amount
                new_value = vals['target_amount']
                if old_value != new_value:
                    message = (
                        f"**Target Amount Updated** for {record.salesperson.name} "
                        f"({record.month}/{record.year}): **{old_value} → {new_value}**"
                    )
                    record.sales_goals_team_id.message_post(body=message, subtype_xmlid="mail.mt_note")  
                    # Logs as a Note in the Sales Team Chatter
        return super(SalesGoalsTeamMembers, self).write(vals)

    @api.model
    def create(self, vals):
        """Ensure month and year are taken from Sales Goals Team before creating."""

        salesperson_id = vals.get('salesperson')
        month = vals.get('month')
        year = vals.get('year')

        sales_goals_team_id = vals.get('sales_goals_team_id')

        if not sales_goals_team_id:
            raise ValidationError(_("Sales Goals Team is required."))

        sales_team = self.env['sales.goals.team'].browse(sales_goals_team_id)

        if not sales_team.exists():
            raise ValidationError(_("The selected Sales Goals Team does not exist."))

        # Set month and year directly from the related Sales Goals Team
        vals.update({
            'month': sales_team.month,
            'year': sales_team.year,
            'sales_goals_team_name': sales_team.sales_goals_team_name
        })

        record = super(SalesGoalsTeamMembers, self).create(vals)

        # Check if a Sales Goals Custom record already exists
        existing_custom = self.env['sales.goals.custom'].search([
            ('salesperson', '=', record.salesperson.id),
            ('month', '=', record.month),
            ('year', '=', record.year)
        ], limit=1)

        if existing_custom:
            print("YEEEEEEEEEEEEEEEEEEWWWWWWWWWWWWWWWWWWWSSSSSSSSSSSS#################")
            salesperson_name = self.env['res.users'].browse(salesperson_id).name
            month_name = dict(self._fields['month'].selection).get(month, month)
            raise UserError(f"A sales goal for {salesperson_name} is already created for Month {sales_team.month} {sales_team.year}.")


        if not existing_custom:
            # Only create a `sales.goals.custom` record if it doesn't already exist
            self.env['sales.goals.custom'].create({
                'sales_goals_team_name': record.sales_goals_team_name,
                'salesperson': record.salesperson.id,
                'month': record.month,
                'year': record.year,
                'sales_goals_team_name':record.sales_goals_team_name,
                'target_amount': record.target_amount,
                'company_id_in_sales_goals': self.env.company.id,
            })

        return record


    def write(self, vals):
        """Update the corresponding sales goals custom record when a team member is updated."""
        res = super(SalesGoalsTeamMembers, self).write(vals)
        
        for record in self:
            sales_goals_custom = self.env['sales.goals.custom'].search([
                ('salesperson', '=', record.salesperson.id),
                ('month', '=', record.month),
                ('year', '=', record.year)
                
            ], limit=1)
            
            if sales_goals_custom:
                update_vals = {
                    'sales_goals_team_name': record.sales_goals_team_id.sales_goals_team_name if record.sales_goals_team_id else False,
                    'Manger_for_salesperson': record.Manger_for_salesperson.id if record.Manger_for_salesperson else False,
                    'target_amount': record.target_amount,
                    'company_id_in_sales_goals': record.sales_goals_team_id.company_id_in_sales_goals_team.id,
                }
                sales_goals_custom.write(update_vals)
        
        return res


    def unlink(self):
        """Delete the linked sales goals custom record when a team member is removed."""
        for record in self:
            self.env['sales.goals.custom'].search([
                ('salesperson', '=', record.salesperson.id),
                ('month', '=', record.sales_goals_team_id.month),
                ('year', '=', record.sales_goals_team_id.year),
                ('target_amount','=', record.target_amount)
             
            ]).unlink()
        return super(SalesGoalsTeamMembers, self).unlink()





    #     salesperson_id = vals.get('salesperson')
    #     month = vals.get('month')
    #     year = vals.get('year')

    #     # if not salesperson_id or not month or not year:
    #     #     raise UserError("Salesperson, Month, and Year are required to create a sales goal record.")

    #     # # Check for existing records in `sales.goals.team.members`
    #     # existing_member = self.env['sales.goals.team.members'].search([
    #     #     ('salesperson', '=', salesperson_id),
    #     #     ('month', '=', month),
    #     #     ('year', '=', year)
    #     # ], limit=1)

    #     # # Check for existing records in `sales.goals.custom`
    #     # existing_custom = self.env['sales.goals.custom'].search([
    #     #     ('salesperson', '=', salesperson_id),
    #     #     ('month', '=', month),
    #     #     ('year', '=', year)
    #     # ], limit=1)

    #     # # # Raise error if a duplicate exists
    #     # # if existing_member or existing_custom:
    #     # #     salesperson_name = self.env['res.users'].browse(salesperson_id).name
    #     # #     month_name = dict(self._fields['month'].selection).get(month, month)
    #     # #     raise UserError(f"A sales goal for {salesperson_name} already exists for {month_name} {year}. Please check the Sales Goals menu.")

    #     # # Create the record
    #     record = super(SalesGoalsTeamMembers, self).create(vals)

    #     # Create linked record in `sales.goals.custom`
    #     self.env['sales.goals.custom'].create({
    #         'salesperson': record.salesperson.id,
    #         'month': record.month,
    #         'year': record.year,
    #         'sales_goals_team_name': record.sales_goals_team_id.sales_goals_team_name if record.sales_goals_team_id else False,
    #         'Manger_for_salesperson': record.Manger_for_salesperson.id if record.Manger_for_salesperson else False,
    #         'achieved_target_of_salesperson': record.achieved_target,
    #         'target_amount': record.target_amount,
    #         'company_id_in_sales_goals': record.sales_goals_team_id.company_id_in_sales_goals_team.id if record.sales_goals_team_id else False,
    #     })

    #     return record

    # @api.model
    # def create(self, vals):
    #     """Ensure month and year are set before creating a record and prevent duplicates in both tables."""

    #     if 'sales_goals_team_id' in vals:
    #         sales_team = self.env['sales.goals.team'].browse(vals['sales_goals_team_id'])
    #         vals['month'] = sales_team.month
    #         vals['year'] = sales_team.year
    #         vals['sales_goals_team_name'] = sales_team.sales_goals_team_name

    #     salesperson_id = vals.get('salesperson')
    #     month = vals.get('month')
    #     year = vals.get('year')

    #     # Check if record already exists in `sales.goals.team.members`
    #     existing_member = self.env['sales.goals.team.members'].search([
    #         ('salesperson', '=', salesperson_id),
    #         ('month', '=', month),
    #         ('year', '=', year)
    #     ], limit=1)

    #     # Check if record already exists in `sales.goals.custom`
    #     existing_custom = self.env['sales.goals.custom'].search([
    #         ('salesperson', '=', salesperson_id),
    #         ('month', '=', month),
    #         ('year', '=', year)
    #     ], limit=1)
    #     print("$$$$#########@@@@@@@@@@@@@@@@@111111111111",existing_custom,existing_member)
    #     if existing_member or existing_custom:
    #         salesperson_name = self.env['res.users'].browse(salesperson_id).name
    #         month_name = dict(self._fields['month'].selection).get(month, month)
    #         print("$$$$#########@@@@@@@@@@@@@@@@@22222222222",salesperson_name,month_name)
            
    #         # raise UserError(f"A sales goal for {salesperson_name} is already created for {month_name} {year}. Please Check Sales goals menu.")

    #     record = super(SalesGoalsTeamMembers, self).create(vals)

    #     # Create linked record in `sales.goals.custom`
    #     self.env['sales.goals.custom'].create({
    #         'salesperson': record.salesperson.id,
    #         'month': record.month,
    #         'year': record.year,
    #         'sales_goals_team_name': record.sales_goals_team_id.sales_goals_team_name if record.sales_goals_team_id else False,
    #         'Manger_for_salesperson': record.Manger_for_salesperson.id if record.Manger_for_salesperson else False,
    #         'achieved_target_of_salesperson': record.achieved_target,
    #         'target_amount': record.target_amount,
    #         'company_id_in_sales_goals': record.sales_goals_team_id.company_id_in_sales_goals_team.id,
    #     })

    #     return record


    
# ******************************************************************************************************************
# *******************************************************************************************************************
# ***********************************************************************************************************************


                             # dont want this code for reference only and presented in UI xml code but we make it as invisble
# **************************************************wizard for sales team***********************************************


class SalesGoalsTeamMembersWizard(models.TransientModel):
    _name = 'sales.goals.team.members.wizard'
    _description = 'Add Sales Team Members'

    salesperson = fields.Many2one('res.users', string="Salesperson", required=True)
    month = fields.Selection([
        ('01', 'January'), ('02', 'February'), ('03', 'March'),
        ('04', 'April'), ('05', 'May'), ('06', 'June'),
        ('07', 'July'), ('08', 'August'), ('09', 'September'),
        ('10', 'October'), ('11', 'November'), ('12', 'December')
    ], string="Month", required=True, default=lambda self: str(fields.Date.today().month).zfill(2))

    year = fields.Selection(
        [(str(year), str(year)) for year in range(2018, 2040)],
        string="Year", required=True, default=str(fields.Date.today().year))
    Manger_for_salesperson= fields.Many2one('res.partner',string="Manager")
    achieved_target = fields.Float(string="Achieved Target", compute="_compute_achieved_target", store=True)
    salesperson_target_amount =fields.Float(string="Salesperson Target",required=True)
    sales_goals_team_id = fields.Many2one('sales.goals.team', string="Sales Team",required=True)

# ************************************ computing achieved target taken from sale target akt to sale goals team wizard*******************
    @api.depends('salesperson', 'month', 'year')
    def _compute_achieved_target(self):
        for record in self:
            achieved_amount = 0.0
            if record.salesperson and record.month and record.year:
                sales_target = self.env['sales.target.akt'].search([
                    ('salesperson', '=', record.salesperson.id),
                    ('month', '=', record.month),
                    ('year', '=', record.year)
                ], limit=1)

                achieved_amount = sales_target.achieved_target if sales_target else 0.0
            record.achieved_target = achieved_amount

# ************************* adding menbers in tree view*******************************************************
    def action_add_members(self):
        """Adds the selected salesperson to the sales team with their achieved target."""
        self.ensure_one()
        if self.sales_goals_team_id:
            self.env['sales.goals.team.members'].create({
                'sales_goals_team_id': self.sales_goals_team_id.id,
                'salesperson': self.salesperson.id,
                'Manger_for_salesperson': self.Manger_for_salesperson.id if self.Manger_for_salesperson else False,
                'month': self.month,
                'year': self.year,
                'target_amount': self.salesperson_target_amount,
                'achieved_target': self.achieved_target,
            })

        

            self.env['sales.goals.custom'].create({
                'salesperson': self.salesperson.id,
                'month': self.month,
                'year': self.year,
                'Manger_for_salesperson': self.Manger_for_salesperson.id if self.Manger_for_salesperson else False,
                'achieved_target_of_salesperson': self.achieved_target,
                'target_amount': self.salesperson_target_amount,  # Pass the target amount
                'company_id_in_sales_goals': self.env.company.id,  # Set company
            })
        return {'type': 'ir.actions.act_window_close'}

# ************* in wizard year,month will automatically come from own sale team record********************************
    @api.model
    def default_get(self, fields_list):
        """Fetch default month and year from the latest Sales Goals Team."""
        defaults = super(SalesGoalsTeamMembersWizard, self).default_get(fields_list)

        sales_goals_team = self.env['sales.goals.team'].search([], order="id desc", limit=1)
        if sales_goals_team:
            defaults['month'] = sales_goals_team.month
            defaults['year'] = sales_goals_team.year

        return defaults




# ******************************************** need to replace this***************************************************

# class Partner(models.Model):
#     _inherit = "res.partner"

#     sales_target_line_ids = fields.One2many(
#         "sales.goals.custom",  # Model where goals are stored
#         "salesperson_name",          # The Many2One field in `sales.goals.custom`
#         string="Sales Targets",
        
#     )

#     month = fields.Selection([
#         ('01', 'January'), ('02', 'February'), ('03', 'March'),
#         ('04', 'April'), ('05', 'May'), ('06', 'June'),
#         ('07', 'July'), ('08', 'August'), ('09', 'September'),
#         ('10', 'October'), ('11', 'November'), ('12', 'December')
#     ], string="Month")

#     year = fields.Selection(
#         [(str(year), str(year)) for year in range(2018, 2040)],
#         string="Year", default=str(fields.Date.today().year))

#     achieved_target = fields.Float(string="Achieved Target", default=0.0)

#     # Field to show the target
#     your_target = fields.Float(string="Your Target", compute="_compute_your_target", store=True)



#     @api.onchange('achieved_target')
#     def _update_sales_goals(self):
#         for record in self:
#             match = re.search(r'_(\d+)', str(record.id))  # Extract salesperson ID
#             if match:
#                 extracted_value = int(match.group(1))
#                 print("Extracted Salesperson ID:", extracted_value)

#                 # Search for matching sales goal record with same salesperson, month, and year
#                 sales_goal = self.env['sales.goals.custom'].search([
#                     ('salesperson_name', '=', extracted_value),
#                     ('month', '=', record.month),
#                     ('year', '=', record.year),
#                 ], limit=1)

#                 if sales_goal:
#                     print(f"Updating achieved_target_of_salesperson to {record.achieved_target}")
#                     sales_goal.write({'achieved_target_of_salesperson': record.achieved_target})
                    

#                 else:
#                     print("No matching sales goal found for this salesperson with the same month and year.")


