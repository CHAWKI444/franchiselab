# -*- coding: utf-8 -*-
{
    'name': 'Tashafi Live Chat',
    'version': '17.0.1.1.0',
    'category': 'Website',
    'summary': 'Customised live chat for Tashafi with CRM integration and tawk.to fallback',
    'description': """
        Tashafi Live Chat
        ==================
        - Extends Odoo Live Chat with Tashafi branding
        - Auto-creates CRM leads from chat conversations
        - Optional tawk.to integration as fallback
        - Customised operator routing
    """,
    'author': 'Tashafi',
    'website': 'https://www.tashafi.com',
    'license': 'LGPL-3',
    'depends': [
        'im_livechat',
        'website_livechat',
        'crm',
        'tashafi_website',
    ],
    'data': [
        'data/livechat_data.xml',
        'views/livechat_templates.xml',
    ],
    'installable': True,
    'auto_install': False,
}
