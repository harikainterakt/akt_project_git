{
    'name': 'Activity Reminder',
    'version': '1.0',
    'summary': 'Reminds employees about their scheduled activities by sending an email.',
    'category': 'Productivity',
    'author': 'Your Name',
    'depends': ['mail'],
    'data': [
        'data/reminder_cron.xml',
        'views/mail_activity_views.xml',
    ],
    'installable': True,
    'application': False,
}
