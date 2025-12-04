from odoo import fields, models
from datetime import timedelta

class MailActivity(models.Model):
    _inherit = 'mail.activity'

    reminder_due_date = fields.Datetime(string='Reminder Due Date', help='When the reminder should be sent.')
    reminder_sent = fields.Boolean(string='Reminder Sent', default=False, help='Indicates if the reminder email was sent.')

    def activity_reminder_cron(self):
        """Cron job to check for activities with reminder due dates."""
        now = fields.Datetime.now()
        reminder_window_start = now - timedelta(minutes=1)
        reminder_window_end = now + timedelta(minutes=1)
        
        # Fetch activities whose reminder is due within the current minute and haven't been sent yet
        activities = self.env['mail.activity'].search([
            ('reminder_due_date', '>=', reminder_window_start),
            ('reminder_due_date', '<=', reminder_window_end),
            ('reminder_sent', '=', False),  # Only consider unsent reminders
            ('user_id.email', '!=', False)  # Ensure the user has an email
        ])

        for activity in activities:
            # Send reminder email
            mail_values = {
                'subject': 'Reminder: Activity "{}" is due.'.format(activity.summary),
                'body_html': ('Dear {},<br/><br/>This is a reminder that the activity "{}" is scheduled '
                              'to be completed by {}. Please take the necessary action.<br/><br/>'
                              'Thanks,<br/>Your Company').format(activity.user_id.name,
                                                                  activity.summary,
                                                                  activity.date_deadline),
                'email_from': self.env.user.email,
                'email_to': activity.user_id.email,
            }
            self.env['mail.mail'].create(mail_values).send()

            # Mark the activity as reminded
            activity.reminder_sent = True
