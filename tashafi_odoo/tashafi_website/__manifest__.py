# -*- coding: utf-8 -*-
{
    'name': 'Tashafi Website',
    'version': '17.0.1.1.0',
    'category': 'Website',
    'summary': 'Premium bilingual website theme for Tashafi (EN/AR)',
    'description': """
        Tashafi Website Theme & Pages
        ==============================
        - Premium responsive design (mobile-first)
        - Bilingual support (English + Arabic RTL)
        - 6 core pages: Home, About, Services, Approach, Insights, Contact
        - SEO optimized (meta tags, sitemap, structured data)
        - Google Analytics integration
        - CRM integration via contact forms
    """,
    'author': 'Tashafi',
    'website': 'https://www.tashafi.com',
    'license': 'LGPL-3',
    'depends': [
        'website',
        'website_blog',
        'website_crm',
        'website_livechat',
        'auth_signup',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/menu_data.xml',
        'data/seo_data.xml',
        'data/auth_portal_config.xml',
        'views/layout.xml',
        'views/auth_templates.xml',
        'views/auth_nav.xml',
        'views/snippets/custom_snippets.xml',
        'views/pages/home.xml',
        'views/pages/about.xml',
        'views/pages/services.xml',
        'views/pages/approach.xml',
        'views/pages/insights.xml',
        'views/pages/contact.xml',
        'views/pages/booking.xml',
        'views/pages/legal.xml',
        'views/backend_views.xml',
        'data/align_public_copy.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'tashafi_website/static/src/scss/variables.scss',
            'tashafi_website/static/src/scss/auth.scss',
            'tashafi_website/static/src/scss/style.scss',
            'tashafi_website/static/src/scss/rtl.scss',
            'tashafi_website/static/src/scss/animations.scss',
            'tashafi_website/static/src/js/main.js',
        ],
    },
    'images': ['static/description/banner.png'],
    'installable': True,
    'application': True,
    'auto_install': False,
}
