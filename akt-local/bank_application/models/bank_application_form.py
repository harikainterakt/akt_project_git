from odoo import models, fields, api
from odoo.exceptions import ValidationError

class BankApplicationForm(models.Model):
    _name = 'bank.application.form'
    _description = 'Bank Application Form'

    _rec_name = 'first_name' 

    # Contact Details
    first_name = fields.Char(string="Full Name", )
    address = fields.Text(string="Address")
    flat_no = fields.Char(string="Flat No")
    street1 = fields.Char(string="Street 1")
    street2 = fields.Char(string="Street 2")
    state = fields.Char(string="State")
    city = fields.Char(string="City")
    district = fields.Char(string="District")
    pin = fields.Char(string="Pin")
    country = fields.Char(string="Country")
    tel_no = fields.Char(string="Telephone")
    mobile_no = fields.Char(string="Mobile Number")
    email = fields.Char(string="Email Address")

    # Personal Information
    residence_type = fields.Selection([
        ('rented', 'Rented'),
        ('self', 'Self-Owned'),
        ('family', 'Family Owned'),
        ('company', 'Company Provided')
    ], string="Your Residence")

    education = fields.Selection([
        ('doctor', 'Doctor'),
        ('architect', 'Architect'),
        ('engineer', 'Engineer')
    ], string="Education")

    pan_number = fields.Char("PAN Number", )
    aadhaar_number = fields.Char("Aadhaar Number", )


    # Account Operation
    account_mode = fields.Selection([
        ('single', 'Single'),
        ('jointly', 'Jointly'),
        ('either', 'Either Or Survivor'),
        ('anyone', 'Anyone Or Survivor'),
        ('former', 'Former Or Survivor'),
        ('other', 'Other')
    ], string="Mode of Operation")

    # Deposit Info
    deposit_type = fields.Selection([
        ('savings', 'Savings Deposit'),
        ('current', 'Current Deposit'),
        ('fixed', 'Fixed Deposit')
    ], string="Nature of Deposit")

    deposit_date = fields.Date(string="Date")
    amount = fields.Float(string="Amount")
    interest_rate = fields.Float(string="Rate of Interest", readonly=True)
    period_number = fields.Integer(string="Period")
    period_unit = fields.Selection([
        ('months', 'Months'),
        ('years', 'Years')
    ], string="Period Unit")

    # Nominee Details
    nominee_name = fields.Char(string="Nominee Name")
    nominee_relation = fields.Char(string="Relation with Nominee")

    # Uploads
    id_proof = fields.Binary(string="Upload ID Proof")
    id_proof_filename = fields.Char("File Name")
    live_photo = fields.Binary("Live Photo")
    live_photo_filename = fields.Char("File Name")


    @api.constrains('pan_number')
    def _check_pan_number(self):
        for rec in self:
            if rec.pan_number and len(rec.pan_number) != 10:
                raise ValidationError("Invalid PAN Number.")

    @api.constrains('aadhaar_number')
    def _check_aadhaar_number(self):
        for rec in self:
            if rec.aadhaar_number and len(rec.aadhaar_number) != 12:
                raise ValidationError("Invalid Aadhaar Number.")

    @api.onchange('deposit_type')
    def _onchange_deposit_type(self):
        # Example interest rates (you should fetch from another model ideally)
        rates = {'savings': 4.0, 'current': 0.5, 'fixed': 6.5}
        self.interest_rate = rates.get(self.deposit_type, 0.0)

    @api.constrains('email')
    def _check_email_format(self):
        for record in self:
            if record.email and not any(c.isupper() for c in record.email) or '@' not in record.email:
                raise ValidationError("Email must contain at least one uppercase letter and a special character like '@'.")

    @api.constrains('period_number', 'period_unit')
    def _check_period(self):
        for rec in self:
            if rec.period_unit == 'months' and rec.period_number < 6:
                raise ValidationError("Minimum period should be 6 months.")
