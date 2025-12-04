from odoo import models, _
import logging
from odoo.exceptions import AccessError
from odoo import _

_logger = logging.getLogger(__name__)

class IrRuleCustom(models.Model):
    _inherit = "ir.rule"

    def _make_access_error(self, operation, records):
        _logger.info('Access Denied by record rules for operation: %s on record ids: %r, uid: %s, model: %s', operation, records.ids[:6], self._uid, records._name)
        self = self.with_context(self.env.user.context_get())

        model = records._name
        description = self.env['ir.model']._get(model).name or model
        msg_heads = {
            'read':   _("Due to security restrictions, you are not allowed to access '%(document_kind)s' (%(document_model)s) records.", document_kind=description, document_model=model),
            'write':  _("Due to security restrictions, you are not allowed to modify '%(document_kind)s' (%(document_model)s) records.", document_kind=description, document_model=model),
            'create': _("Due to security restrictions, you are not allowed to create '%(document_kind)s' (%(document_model)s) records.", document_kind=description, document_model=model),
            'unlink': _("Due to security restrictions, you are not allowed to delete '%(document_kind)s' (%(document_model)s) records.", document_kind=description, document_model=model)
        }
        
        # Custom NOTE message
        note_message = _("NOTE: Please check your company where you are entering.")
        
        # Combine NOTE message and security restriction message
        operation_error = _("%(note)s\n\n%(security_msg)s") % {
            'note': note_message,
            'security_msg': msg_heads[operation]
        }

        resolution_info = _("Contact your administrator to request access if necessary.")

        raise AccessError("%s\n\n%s" % (operation_error, resolution_info))
