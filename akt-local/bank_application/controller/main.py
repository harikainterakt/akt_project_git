from odoo import http
from odoo.http import request
from odoo.exceptions import ValidationError
import base64
import re
from odoo.http import request, Controller, route, content_disposition

import logging

_logger = logging.getLogger(__name__)

class WebsiteBankApplication(http.Controller):

    @http.route('/bank-application-form', type='http', auth="public", website=True)
    def kyc_application_form(self, **kw):
        return request.render("bank_application.bank_application_template", {})

    @http.route('/bank-application-form/submit', type='http', auth="public", website=True, csrf=False)
    def kyc_application_submit(self, **post):
        field_errors = {}
        form_data = post.copy()

  

        try:
            interest_rate_str = post.get('interest_rate', '').replace('%', '').strip()
            interest_rate = float(interest_rate_str) if interest_rate_str else 0.0
        except (ValueError, TypeError):
            interest_rate = 0.0
            field_errors['interest_rate'] = "Interest Rate must be a valid percentage."

        # 📷 Live Photo file handling (base64 from webcam)
        data_url = post.get('live_photo')
        live_photo_binary = None
        live_photo_filename = "live_photo.png"

        if data_url and "base64," in data_url:
            try:
                header, encoded = data_url.split(",", 1)
                file_ext = re.search(r"data:image/(\w+);base64", header).group(1)
                live_photo_binary = base64.b64decode(encoded)
                live_photo_filename = f"live_photo.{file_ext}"
            except Exception as e:
                field_errors['live_photo'] = "Invalid photo format."

        # # 📎 ID proof file handling
        id_proof_file = request.httprequest.files.get('id_proof')
        id_proof_binary = None
        if id_proof_file:
            try:
                id_proof_binary = base64.b64encode(id_proof_file.read())
            except Exception:
                field_errors['id_proof'] = "Failed to read ID proof file."

        # 🚫 Return early if validation failed
        if field_errors:
            print("yes field errors exists")
            

        # ✅ Create the record
      
        request.env['bank.application.form'].sudo().create({
            'first_name': post.get('first_name'),
            'flat_no': post.get('flat_no'),
            'street1': post.get('street1'),
            'street2': post.get('street2'),
            'state': post.get('state'),
            'city': post.get('city'),
            'district': post.get('district'),
            'pin': post.get('pin'),
            'country': post.get('country'),
            'tel_no': post.get('tel_no'),
            'mobile_no': post.get('mobile_no'),
            'email': post.get('email'),
            'pan_number': post.get('pan_number'),
            'aadhaar_number': post.get('aadhaar_number'),
            'residence_type': post.get('residence_type'),
            'education': post.get('education'),
            'account_mode': post.get('account_mode'),
            'deposit_type': post.get('deposit_type'),
            'deposit_date': post.get('deposit_date'),
            'amount': post.get('amount'),
            'interest_rate': interest_rate,
            'period_number': post.get('period_number'),
            'period_unit': post.get('period_unit'),
            'nominee_name': post.get('nominee_name'),
            'nominee_relation': post.get('nominee_relation'),
            'id_proof': id_proof_binary,
            'live_photo': live_photo_binary,
            'live_photo_filename': live_photo_filename,
        })
       

        return request.render("bank_application.kyc_thank_you", {})





class BankApplicationDownloadController(http.Controller):

    @route('/download/live-photo/<int:rec_id>', type='http', auth='user')
    def download_live_photo(self, rec_id, **kwargs):
        rec = request.env['bank.application.form'].sudo().browse(rec_id)
        if not rec or not rec.live_photo:
            return request.not_found()

        # Default to PNG if no filename is given
        filename = rec.live_photo_filename or "live_photo.png"

        # Get extension from filename
        file_ext = filename.split('.')[-1].lower()

        # Set correct content type
        content_type = {
            'jpg': 'image/jpeg',
            'jpeg': 'image/jpeg',
            'png': 'image/png',
            'gif': 'image/gif'
        }.get(file_ext, 'application/octet-stream')  # fallback to binary

        headers = [
            ('Content-Type', content_type),
            ('Content-Disposition', content_disposition(filename))
        ]
        return request.make_response(rec.live_photo, headers)


   