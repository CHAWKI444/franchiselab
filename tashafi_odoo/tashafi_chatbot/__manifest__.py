# -*- coding: utf-8 -*-
{
    'name': 'Tashafi AI Chatbot',
    'version': '17.0.1.1.0',
    'category': 'Website',
    'summary': 'AI-powered bilingual chatbot with knowledge base and CRM integration',
    'description': """
        Tashafi AI Chatbot
        ===================
        - AI chatbot powered by internal knowledge base
        - Bilingual support (EN/AR) with auto language detection
        - Escalation to: Booking / Contact Form / Live Chat
        - All conversations stored in Odoo CRM
        - Configurable AI provider (OpenAI, Anthropic, etc.)
    """,
    'author': 'Tashafi',
    'website': 'https://www.tashafi.com',
    'license': 'LGPL-3',
    'depends': [
        'website',
        'crm',
        'mail',
        'tashafi_website',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/remove_public_access.xml',
        'data/chatbot_data.xml',
        'views/chatbot_views.xml',
        'views/chatbot_templates.xml',
        'data/align_knowledge.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'tashafi_chatbot/static/src/scss/chatbot.scss',
            'tashafi_chatbot/static/src/js/chatbot.js',
        ],
    },
    'installable': True,
    'auto_install': False,
}
