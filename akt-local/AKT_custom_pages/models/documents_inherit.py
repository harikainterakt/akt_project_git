from odoo import models, api, _
import json
import string
import psycopg2
import logging
from odoo.exceptions import AccessError



_logger = logging.getLogger(__name__)


class Document(models.Model):
    _inherit = "documents.document"

   # Restrict search results so only the owner or followers can see the document."""

    @api.model
    def _search(self, domain, offset=0, limit=None, order=None, count=False):
        """Restrict search results so only the owner or followers can see the document."""
        user = self.env.user
        if not user.has_group('documents.group_documents_manager'):  # Allow admins to see all
            domain = ['|', ('create_uid', '=', user.id), ('message_partner_ids', 'in', [user.partner_id.id])] + domain
        return super()._search(domain, offset, limit, order, count)



    #Logs when a follower edits the document (only if actual changes are made)."""

    # def write(self, vals):
    #     """Logs when a follower edits the document (only if actual changes are made)."""
    #     for record in self:
    #         if 'raw' in vals:
    #             try:
    #                 old_data = json.loads(record.raw) if record.raw else []
    #                 new_data = json.loads(vals['raw']) if vals['raw'] else []

    #                 if old_data != new_data:
    #                     _logger.info("Detected changes in 'raw' field, logging edit event.")
    #                     record.sudo().message_post(
    #                         body=f"<b>{self.env.user.name}</b> has <span style='color:blue;'>edited</span> this document.",
    #                         message_type='comment',
    #                         subtype_xmlid="mail.mt_comment"
    #                     )
    #             except json.JSONDecodeError:
    #                 _logger.error(f"JSON decoding failed for record ID {record.id} in staging.")
    #                 _logger.error(f"Raw data: {record.raw} | New data: {vals['raw']}")
        
    #     return super().write(vals)


    # def read(self, fields=None, load='_classic_read'):
    #     """ Logs when a follower views the document """
    #     result = super().read(fields, load)

    #     current_user = self.env.user
    #     for record in self:
    #         if current_user != record.create_uid:  # Avoid logging when the admin (creator) opens it
    #             record.message_post(
    #                 body=f"{current_user.name} has viewed this document.",
    #                 message_type='comment',
    #                 subtype_xmlid="mail.mt_comment"
    #             )

    #     return result

    # @api.model
    # def log_document_view(self):
    #     """Logs when a user actually opens the form view of a document."""
    #     current_user = self.env.user

    #     for record in self:
    #         if current_user != record.create_uid:  # Avoid logging admin's views
    #             last_view = self.env['mail.message'].search([
    #                 ('res_id', '=', record.id),
    #                 ('model', '=', self._name),
    #                 ('body', 'ilike', f"{current_user.name} has viewed this document")
    #             ], limit=1, order="id desc")

    #             if not last_view:
    #                 record.message_post(
    #                     body=f"<b>{current_user.name}</b> has <span style='color:green;'>viewed</span> this document.",
    #                     message_type='comment',
    #                     subtype_xmlid="mail.mt_comment"
    #                 )




  # def write(self, vals):
    #     """Logs when a follower edits the document (only if actual changes are made)."""
    #     for record in self:
    #         if 'raw' in vals:  # Check if spreadsheet data is updated
    #             old_data = json.loads(record.raw) if record.raw else []
    #             new_data = json.loads(vals['raw']) if vals['raw'] else []

    #             if old_data != new_data:  # Log only if content changes
    #                 record.message_post(
    #                     body=f"<b>{self.env.user.name}</b> has <span style='color:blue;'>edited</span> this document.",
    #                     message_type='comment',
    #                     subtype_xmlid="mail.mt_comment"
    #                 )

    #     return super().write(vals)  # Call parent method at the end

    # def read(self, fields=None, load='_classic_read'):
    #     """Logs when a follower views the document, but skips if they have edited it before."""
    #     result = super().read(fields, load)
    #     current_user = self.env.user

    #     for record in self:
    #         if current_user != record.create_uid and 'raw' not in fields:  # Ensure it's only a view
    #             last_edit = self.env['mail.message'].search([
    #                 ('res_id', '=', record.id),
    #                 ('model', '=', self._name),
    #                 ('author_id', '=', current_user.id),
    #                 ('body', 'ilike', "has edited this document")
    #             ], limit=1)

    #             if last_edit:  
    #                 continue  # If the user has edited before, skip "viewed" message

    #             last_view = self.env['mail.message'].search([
    #                 ('res_id', '=', record.id),
    #                 ('model', '=', self._name),
    #                 ('author_id', '=', current_user.id),
    #                 ('body', 'ilike', "has viewed this document")
    #             ], limit=1)

    #             if not last_view:  # Log "viewed" only if it's their first time seeing it
    #                 record.message_post(
    #                     body=f"<b>{current_user.name}</b> has <span style='color:green;'>viewed</span> this document.",
    #                     message_type='comment',
    #                     subtype_xmlid="mail.mt_comment"
    #                 )

    #     return result

  

   # def write(self, vals):
    #     res = super().write(vals)  # Call parent method correctly
    #     if 'raw' in vals:  # 'raw' stores spreadsheet data
    #         for record in self:
    #             record.message_post(
    #                 body=f"Spreadsheet edited by {self.env.user.name}",
    #                 message_type='comment',
    #                 subtype_xmlid="mail.mt_comment"
    #             )
    #     return res



    # def check_access_rule(self, operation):
    #     """Block access if the user is neither the owner nor a follower."""
    #     user = self.env.user
    #     for record in self:
    #         if user.id != record.create_uid.id or user.partner_id not in record.message_partner_ids:
    #             raise AccessError(_("You are not the owner or a follower of this document. Access denied."))
    #     return super().check_access_rule(operation)


    # def read(self, fields=None, load='_classic_read'):
    #     """Restrict document reading unless the user is an owner or a follower."""
    #     user = self.env.user
    #     for record in self:
    #         if record.create_uid.id != user.id or user.partner_id not in record.message_partner_ids:
    #             raise AccessError(_("You are not allowed to open this document."))
    #     return super().read(fields=fields, load=load)
