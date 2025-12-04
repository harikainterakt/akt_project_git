from odoo import models, fields,api,_
from datetime import date, timedelta
from odoo.exceptions import UserError, ValidationError
from dateutil.relativedelta import relativedelta


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    #  adding the license fields and connecting with the sales order_inherit .py and contact_inheit.py
   
    duration = fields.Integer (string='License Duration(yrs)', required=True, default=0)
    license_number = fields.Char(string='License No')
    license_start_date = fields.Date(string='License Start date')

    license_expiration_date = fields.Date(string='License Expiration date')
    # no_of_licenses = fields.Integer(string='No.of Licenses', required=True, default=0)
    # partner_id = fields.Many2one('res.partner', related='order_id.partner_id', string='Customer')
    
    partner_id = fields.Many2one('crm.lead', related='order_id.partner_id', string='Customer')



    # *****************(harika)adding subtotal column before discount***************************

    product_uom_qty = fields.Float(
        string="No.of Licenses",
        compute='_compute_product_uom_qty',
        digits='Product Unit of Measure', default=1.0,
        store=True, readonly=False, required=True, precompute=True)
    subtotal_without_discount = fields.Float(string="Subtotal w/o Discount",compute='_compute_subtotal_without_discount')

    # *****************************(harika) for auto renewal *************************************************************
    
    is_renewal = fields.Selection(
        selection=[('yes', 'Yes'), ('no', 'No')],
        string='Is Renewal',
        default='yes',
        # help="Indicates if this sale order is a renewal for a future order."
    )

 # *************************(harika) Onchange method to automatically calculate expiration date based on start date and duration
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
        
    # @api.onchange('license_start_date', 'license_expiration_date')
    # def _compute_duration(self):
    #     for record in self:
    #         if record.license_start_date and record.license_expiration_date:
    #             try:
    #                 delta = relativedelta(record.license_expiration_date, record.license_start_date)
    #                 record.duration = delta.years
    #             except Exception:
    #                 raise UserError("An error occurred while calculating the duration.")


    
    @api.constrains('license_start_date', 'license_expiration_date')
    def _check_license_dates(self):
        for record in self:
            if record.license_start_date and record.license_expiration_date:
                if record.license_expiration_date <= record.license_start_date:
                    raise ValidationError("The license expiration date must be later than the license start date.")

    
    @api.depends('product_uom_qty', 'price_unit')
    def _compute_subtotal_without_discount(self):
        for record in self:
            record.subtotal_without_discount = record.product_uom_qty * record.price_unit

# *****************************************************************************************************************************    

    # product_desc = fields.Char(string='Product Description', related='product_id.description')

#  overriding the create invoice like when the duration is passed in the salesorder it is passed in the account.move.line
 
    def _prepare_invoice_line(self, **optional_values):
        invoice_line_vals = super(SaleOrderLine, self)._prepare_invoice_line(**optional_values)
        
        # Add custom fields to the invoice lines
        invoice_line_vals.update({
            'duration': self.duration,
            'license_number': self.license_number,
            'license_start_date': self.license_start_date,
            'license_expiration_date': self.license_expiration_date,
            # 'no_of_licenses': self.no_of_licenses,
        })
        return invoice_line_vals
