{
    'name': 'AKT Module',
    'version': '16.0.2.0.0',
    'summary': 'Custoizations of AKT ',
    'description': """Custoizations of AKT""",
    'license': 'LGPL-3',
    'depends': [
        'base', 'contacts','mail','crm','account','hr','sale','purchase'],
    'data': [
        'security/ir.model.access.csv',
        'views/contact_inherit_views.xml',
        'views/crm_inherit_views.xml',
        'views/purchase_order_line.xml',
        'views/sale_order_inherit_views.xml',
        'report/new_purchase_order_report.xml',


        ],

    'assets': {
        'web.assets_backend': [
            'custom_code_akt/static/src/js/attachment_preview.js',
            'custom_code_akt/static/src/js/crm_won_drag_restrict.js',
            'custom_code_akt/static/src/xml/attachment_preview.xml',
            'custom_code_akt/static/src/xml/bell_icon.xml', 
            'custom_code_akt/static/src/css/purchase_header_styling.css',
            'custom_code_akt/static/src/css/sale_license_styling.css',

        ],
    },




    'installable': True,
    'application': True,
    'auto_install': False,
}
