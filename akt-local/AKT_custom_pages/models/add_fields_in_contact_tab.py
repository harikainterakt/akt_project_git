from odoo import models, fields,api,_

# ****************************************(harika) creating Topic of interest menu in contacts/configuraion module ************************************************

class TopicOfInterest(models.Model):
    _name = 'topic.of.interest'
    _description = 'Topic of Interest'

    name = fields.Char(string='Topic Name', required=True)


# *********************************** adding software as one detailed_type in product.template model*************************
class ProductTemplate(models.Model):
    _inherit = 'product.template'

    # Extending the detailed_type selection field to add "software"
    detailed_type = fields.Selection(
        selection_add=[('software', 'Software')],
        ondelete={'software': 'set default'}
    )

    type = fields.Selection(
        selection_add=[('software', 'Software')],
        ondelete={'software': 'set default'},
        default='product'  # Set a default for the type field
    )

    def _compute_type(self):
        type_mapping = {
            'consu': 'consu',
            'service': 'service',
            'software': 'software',
            'product': 'product',
        }
        for record in self:
            record.type = type_mapping.get(record.detailed_type, 'product')


# ************************Adding fields topic_of_interest,service_interest,software_interest in contacts************************

class Partner(models.Model):
    _inherit = 'res.partner'

    topic_of_interest_wf = fields.Many2one('topic.of.interest', string='Topic of Interest WF')
    industry_names = fields.Many2one('res.partner.industry',string='Industry')
    vat = fields.Char(string='GSTIN NO')

    service_interest = fields.Many2many(
        'product.product',
        'res_partner_service_interest_rel',  # Unique table name
        'partner_id', 'product_id',
        string='Service Interest',
        domain=[('detailed_type', '=', 'service')]
    )

    software_interest = fields.Many2many(
        'product.product',
        'res_partner_software_interest_rel',  # Another unique table name
        'partner_id', 'product_id',
        string='Software Interest',
        domain=[('detailed_type', '=', 'software')]
    )

    lead_source = fields.Many2one('utm.medium', string="Lead Source")
    # service_interest = fields.Many2many('product.product',string='Service Interest',domain=[('detailed_type', '=', 'service')])
    # software_interest = fields.Many2many('product.product',string='Software Interest')


# ************************Adding fields topic_of_interest,service_interest,software_interest in Leads tab************************

class Crm(models.Model):
    _inherit = 'crm.lead'

    topic_of_interest_wf_lead = fields.Many2one('topic.of.interest', string='Topic of Interest WF',compute='_compute_topic_interest',store=True,)
   

    service_interest_lead = fields.Many2many(
        'product.product',
        'res_partner_service_interest_lead_rel',  # Unique table name
        'partner_id', 'product_id',
        string='Service Interest',
        compute='_compute_service_interest',
        store=True,
        domain=[('detailed_type', '=', 'service')]
    )

    software_interest_lead = fields.Many2many(
        'product.product',
        'res_partner_software_interest_lead_rel',  # Another unique table name
        'partner_id', 'product_id',
        string='Software Interest',

        compute='_compute_software_interest',
        store=True,
        domain=[('detailed_type', '=', 'software')]
    )

    lead_source_lead = fields.Many2one('utm.medium', string="Lead Source",compute="_compute_lead_source",store=True)

    @api.depends('partner_id')
    def _compute_lead_source(self):
        for record in self:
            if record.partner_id:
                record.lead_source_lead = record.partner_id.lead_source
            else:
                record.lead_source_lead = False


    @api.depends('partner_id')
    def _compute_topic_interest(self):
        for record in self:
            if record.partner_id:
                record.topic_of_interest_wf_lead = record.partner_id.topic_of_interest_wf
            else:
                record.topic_of_interest_wf_lead = False


    @api.depends('partner_id')
    def _compute_service_interest(self):
        for record in self:
            if record.partner_id:
                record.service_interest_lead = record.partner_id.service_interest
            else:
                record.service_interest_lead = False



    @api.depends('partner_id')
    def _compute_software_interest(self):
        for record in self:
            if record.partner_id:
                record.software_interest_lead = record.partner_id.software_interest
            else:
                record.software_interest_lead = False
