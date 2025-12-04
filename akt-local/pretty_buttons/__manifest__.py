{
    'name': "Pretty Buttons",
    'version': "1.0",
    'summary': "Replacing the cloud buttons to Save and Cancel buton with stylings",
    'license': "OPL-1",
    'currency': 'EUR',
    'description': """ Allows you to change the appearance of the “Save” and “Cancel” system buttons, which will make your interface more user-friendly""",
    'depends': ['web','base'],
    'images': ['static/description/thumbnail.png'],

    'assets': {
        'web.assets_backend': [
            'pretty_buttons/static/src/views/form/form_status_indicator/form_status_indicator.xml',
            'pretty_buttons/static/src/js/sucessful_message.js',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
}
