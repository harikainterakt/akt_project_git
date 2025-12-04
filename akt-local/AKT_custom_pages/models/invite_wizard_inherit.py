from odoo import models, fields, api

class MailWizardInvite(models.TransientModel):
    _inherit = "mail.wizard.invite"

    team_ids = fields.Many2many(
        'crm.team',
        string="Sales Teams",
        help="Select Sales Teams to invite their members as followers."
    )

    @api.onchange('team_ids')
    def _onchange_team_ids(self):
        """Automatically add members of selected teams as recipients"""
        if self.team_ids:
            team_members = self.team_ids.mapped('member_ids')
            self.partner_ids = [(4, member.partner_id.id) for member in team_members if member.partner_id]
