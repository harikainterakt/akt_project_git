from odoo import api, fields, models,_


class ResCompany(models.Model):
    _inherit = 'res.company'

    # -------Adding the Company description-----------
    
    description = fields.Text(string="Description")




    
