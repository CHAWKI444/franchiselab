# -*- coding: utf-8 -*-
{
    'name': 'Tashafi Booking',
    'version': '17.0.1.1.0',
    'category': 'Website',
    'summary': 'Customised appointment booking for Tashafi with Google Calendar sync',
    'description': """
        Tashafi Appointment Booking
        ============================
        - Public booking form on /book-consultation (Community calendar, no Enterprise appointment)
        - Optional Google Calendar link
        - CRM lead and confirmation email
        - EN/AR confirmation email
    """,
    'author': 'Tashafi',
    'website': 'https://www.tashafi.com',
    'license': 'LGPL-3',
    'depends': [
        'crm',
        'calendar',
        'mail',
        'tashafi_website',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/booking_config.xml',
        'data/appointment_data.xml',
        'data/mail_template.xml',
        'views/appointment_views.xml',
        'views/booking_templates.xml',
        'data/align_types.xml',
    ],
    'assets': {
        'web.assets_frontend': [
            'tashafi_booking/static/src/css/booking.css',
            'tashafi_booking/static/src/js/booking.js',
        ],
    },
    'installable': True,
    'auto_install': False,
}
