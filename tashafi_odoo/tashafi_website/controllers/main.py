# -*- coding: utf-8 -*-
import re

from odoo import http, _
from odoo.http import request

_EMAIL_RE = re.compile(
    r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
    r"(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)+$"
)


class TashafiWebsite(http.Controller):
    """Main website controller for Tashafi pages."""

    @http.route('/', type='http', auth='public', website=True, sitemap=True)
    def index(self, **kwargs):
        return request.render('tashafi_website.page_home', {})

    @http.route('/about', type='http', auth='public', website=True, sitemap=True)
    def about(self, **kwargs):
        team_members = request.env['tashafi.team.member'].sudo().search(
            [('is_published', '=', True)], order='sequence'
        )
        return request.render('tashafi_website.page_about', {
            'team_members': team_members,
        })

    @http.route('/services', type='http', auth='public', website=True, sitemap=True)
    def services(self, **kwargs):
        services = request.env['tashafi.service'].sudo().search(
            [('is_published', '=', True)], order='sequence'
        )
        return request.render('tashafi_website.page_services', {
            'services': services,
        })

    @http.route('/approach', type='http', auth='public', website=True, sitemap=True)
    def approach(self, **kwargs):
        return request.render('tashafi_website.page_approach', {})

    @http.route('/insights', type='http', auth='public', website=True, sitemap=True)
    def insights(self, **kwargs):
        blogs = request.env['blog.post'].sudo().search(
            [('website_published', '=', True)], order='published_date desc', limit=12
        )
        return request.render('tashafi_website.page_insights', {
            'blog_posts': blogs,
        })

    @http.route(
        ['/book-consultation', '/book_consultation'],
        type='http',
        auth='public',
        website=True,
        sitemap=True,
    )
    def book_consultation(self, **kwargs):
        return request.render(
            'tashafi_website.page_booking',
            self._get_booking_page_values(),
        )

    def _get_booking_page_values(self):
        """Hook for tashafi_booking: Google Calendar URL and extras."""
        return {
            'google_booking_url': None,
        }

    @http.route('/privacy', type='http', auth='public', website=True, sitemap=True)
    def privacy(self, **kwargs):
        return request.render('tashafi_website.page_privacy', {})

    @http.route('/terms', type='http', auth='public', website=True, sitemap=True)
    def terms(self, **kwargs):
        return request.render('tashafi_website.page_terms', {})

    @http.route('/contact', type='http', auth='public', website=True, sitemap=True)
    def contact(self, **kwargs):
        return request.render('tashafi_website.page_contact', {
            'contact_error': None,
            'contact_values': {},
        })

    @http.route('/contact/submit', type='http', auth='public', website=True, methods=['POST'], csrf=True)
    def contact_submit(self, **kwargs):
        """Handle contact form submission and create CRM lead."""
        form = {
            'name': (kwargs.get('name') or '').strip(),
            'email': (kwargs.get('email') or '').strip(),
            'phone': (kwargs.get('phone') or '').strip(),
            'subject': (kwargs.get('subject') or '').strip(),
            'message': (kwargs.get('message') or '').strip()[:5000],
        }
        # Honeypot: bots fill this, humans do not. Pretend success.
        if (kwargs.get('company_url') or '').strip():
            return request.render('tashafi_website.page_contact_success', {})

        error = None
        if not form['name'] or not form['subject'] or not form['message']:
            error = _('Please complete the required fields.')
        elif not _EMAIL_RE.match(form['email']):
            error = _('Please enter a valid email address.')

        if error:
            return request.render('tashafi_website.page_contact', {
                'contact_error': error,
                'contact_values': form,
            })

        source = request.env.ref('utm.utm_source_website', raise_if_not_found=False)
        request.env['crm.lead'].sudo().create({
            'name': form['subject'] or 'Website Contact',
            'contact_name': form['name'],
            'email_from': form['email'],
            'phone': form['phone'],
            'description': form['message'],
            'type': 'opportunity',
            'source_id': source.id if source else False,
        })
        return request.render('tashafi_website.page_contact_success', {})
