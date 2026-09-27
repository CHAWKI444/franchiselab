# -*- coding: utf-8 -*-
from odoo import models, fields, api


class TashafiService(models.Model):
    """Services offered by Tashafi, displayed on the website."""
    _name = 'tashafi.service'
    _description = 'Tashafi Service'
    _order = 'sequence, id'

    name = fields.Char(string='Service Name', required=True, translate=True)
    subtitle = fields.Char(string='Subtitle', translate=True)
    description = fields.Html(string='Description', translate=True, sanitize=True)
    icon = fields.Char(string='Icon Class', help='Font Awesome icon class, e.g. fa-heartbeat')
    image = fields.Binary(string='Image', attachment=True)
    sequence = fields.Integer(string='Sequence', default=10)
    is_published = fields.Boolean(string='Published', default=True)
    color = fields.Char(string='Accent Color', default='#0ea5e9',
                        help='HEX color for this service card accent')

    @api.model
    def _align_clinic_public_copy(self):
        """Rewrite the original consulting seed so the live site matches the clinic pages.

        noupdate records are not refreshed from XML, so this runs on module update.
        """
        services = {
            'tashafi_website.service_strategy': {
                'name': 'General Medicine & Emergency',
                'subtitle': 'Primary care, plus urgent care',
                'description': '<p>Daytime primary care. Emergency and ambulance support stay available 24/7.</p>',
                'icon': 'fa-stethoscope',
                'color': '#0f766e',
            },
            'tashafi_website.service_health': {
                'name': "Women's & Children's Health",
                'subtitle': 'Gynecology, obstetrics, and pediatrics',
                'description': '<p>Pregnancy care, women\'s health, and dedicated pediatric visits.</p>',
                'icon': 'fa-child',
                'color': '#0ea5e9',
            },
            'tashafi_website.service_digital': {
                'name': 'Specialty Clinics',
                'subtitle': 'Heart, surgery, and internal medicine',
                'description': '<p>Cardiology, surgery, neurology, and the other specialties listed on the Services page.</p>',
                'icon': 'fa-heartbeat',
                'color': '#0369a1',
            },
            'tashafi_website.service_training': {
                'name': 'Diagnostics & Pharmacy',
                'subtitle': 'Imaging, laboratory, and medication',
                'description': '<p>Radiology, laboratory analysis, and an in-house pharmacy in the same complex.</p>',
                'icon': 'fa-flask',
                'color': '#d4a853',
            },
        }
        for xmlid, vals in services.items():
            record = self.env.ref(xmlid, raise_if_not_found=False)
            if record:
                record.write(vals)
        menu = self.env.ref('tashafi_website.menu_approach', raise_if_not_found=False)
        if menu and menu.name in ('Approach', 'Our Approach'):
            menu.name = 'Your visit'


class TashafiTeamMember(models.Model):
    """Team members displayed on the About page."""
    _name = 'tashafi.team.member'
    _description = 'Tashafi Team Member'
    _order = 'sequence, id'

    name = fields.Char(string='Full Name', required=True, translate=True)
    job_title = fields.Char(string='Job Title', translate=True)
    bio = fields.Text(string='Biography', translate=True)
    photo = fields.Binary(string='Photo', attachment=True)
    linkedin = fields.Char(string='LinkedIn URL')
    email = fields.Char(string='Email', groups='base.group_user')
    sequence = fields.Integer(string='Sequence', default=10)
    is_published = fields.Boolean(string='Published', default=True)


class TashafiTestimonial(models.Model):
    """Client testimonials displayed on the website."""
    _name = 'tashafi.testimonial'
    _description = 'Tashafi Testimonial'
    _order = 'sequence, id'

    author_name = fields.Char(string='Author Name', required=True, translate=True)
    author_title = fields.Char(string='Author Title', translate=True)
    author_company = fields.Char(string='Company', translate=True)
    author_photo = fields.Binary(string='Author Photo', attachment=True)
    content = fields.Text(string='Testimonial', required=True, translate=True)
    rating = fields.Selection([
        ('1', '1 Star'), ('2', '2 Stars'), ('3', '3 Stars'),
        ('4', '4 Stars'), ('5', '5 Stars'),
    ], string='Rating', default='5')
    sequence = fields.Integer(string='Sequence', default=10)
    is_published = fields.Boolean(string='Published', default=True)
