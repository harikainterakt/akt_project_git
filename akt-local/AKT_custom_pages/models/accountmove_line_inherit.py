from odoo import models, fields,api,_
from datetime import date, timedelta

# ************************************** (harika) commission calculation in Account Module **********************************

class AccountMove(models.Model):
    _inherit = 'account.move'


    commission_percentage = fields.Float(string='Commission (%)')
    commission_amount = fields.Monetary(string='Commission Amount', currency_field='currency_id')

    total_commission = fields.Monetary(
        string='Total Commission',
        compute='_compute_total_commission',
        store=True,
        currency_field='currency_id',
        help="Total commission for all lines in this journal entry."
    )

    @api.depends('line_ids.commission_amount')
    def _compute_total_commission(self):
        for move in self:
            move.total_commission = sum(move.line_ids.mapped('commission_amount'))


    

# ***********************************************commission *************************************




class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

# Adding the duration field in the account.move.line

    duration = fields.Integer (string='License Duration(yrs)', required=True, default=0)
    license_number = fields.Char(string='License No')
    license_start_date = fields.Date(string='License Start date')
    license_expiration_date = fields.Date(string='License Expiration date')
    # no_of_licenses = fields.Integer(string='No.of Licenses', required=True, default=0)

    subtotal_without_commission = fields.Float(string="Subtotal w/o commission",compute='_compute_subtotal_without_comsn')


    
    # ****************************************(harika) commission account move line ***********************************

    commission_percentage = fields.Float(
        string='Commission (%)',
        default=0.0,
        help="Commission percentage to apply on this line."
    )
    commission_amount = fields.Monetary(
        string='Commission Amount', compute='_compute_commission_amount',  currency_field='currency_id',store=True, readonly=True)




    @api.depends('quantity', 'price_unit')
    def _compute_subtotal_without_comsn(self):
        for record in self:
            record.subtotal_without_commission = record.quantity * record.price_unit





    @api.depends('price_unit', 'quantity', 'commission_percentage')
    def _compute_commission_amount(self):
        """Compute the commission amount based on the percentage."""
        for line in self:
            line.commission_amount = (
                line.price_unit * line.quantity* line.commission_percentage / 100
            )

# **************************************************************************************************************************



