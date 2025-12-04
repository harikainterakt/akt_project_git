{
    'name':"AKT Health customization",
    'license': 'LGPL-3',
    'depends':['base','contacts','base_vat','product','utm','crm','sale','documents'],
    'data':['security/ir.model.access.csv',

            'views/topic_of_interest_menu.xml',
            'views/add_fields_in_contact_tab.xml',
            'views/add_fields_in_lead_tab.xml',
            'views/account_inherit_views.xml',
            'views/account_payment_register_inherit.xml',
            'views/sale_order_line_inherit_views.xml',
            'views/product_template_inherit.xml',
            'views/saleperson_details_order_inherit.xml',
            'views/res_company_inherit.xml',
	    'views/invite_wizard_inherit.xml',
            'views/sales_goals_custom_views.xml',
            # 'views/documents_view_inherit.xml',
	    'views/company_logo.xml',

            'report/invoice_report_modified.xml',
            'report/sale_order_report_customization.xml',
            'report/pro_forma_invoice_customization.xml',

          
    ],
    'assets': {
        'web.assets_backend': [
                'AKT_custom_pages/static/src/css/sale_header_styling.css',
                'AKT_custom_pages/static/src/css/account_header_styling.css',
                'AKT_custom_pages/static/src/css/sales_goals_percentage_style.css',

		'AKT_custom_pages/static/src/img/AKT_report_logo.png', 
                'AKT_custom_pages/static/src/img/AKT_user_login_logo.png',               
        ],
    },

}
