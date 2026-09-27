# -*- coding: utf-8 -*-
"""Booking form on /book-consultation (Community calendar, no Enterprise appointment)."""
import re
from datetime import datetime

import pytz

from odoo import http, _
from odoo.exceptions import ValidationError
from odoo.http import request

from odoo.addons.tashafi_booking.defaults import DEFAULT_GOOGLE_BOOKING_URL
from odoo.addons.tashafi_website.controllers.main import TashafiWebsite

_EMAIL_RE = re.compile(
    r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
    r"(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)+$"
)
_CLINIC_TZ = 'Asia/Riyadh'


class TashafiBookingWebsite(TashafiWebsite):
    """Inject booking types and accept the public appointment form."""

    def _get_booking_page_values(self):
        vals = super()._get_booking_page_values()
        url = (
            request.env['ir.config_parameter']
            .sudo()
            .get_param('tashafi_booking.google_calendar_embed_url', '')
            .strip()
        )
        vals['google_booking_url'] = url or DEFAULT_GOOGLE_BOOKING_URL
        vals['appointment_types'] = request.env['tashafi.appointment.type'].sudo().search([
            ('is_published', '=', True),
        ])
        vals.setdefault('booking_error', None)
        vals.setdefault('booking_values', {})
        return vals

    def _visitor_lang(self):
        lang = request.context.get('lang') or ''
        return 'ar' if lang.startswith('ar') else 'en'

    def _parse_start(self, date_str, time_str):
        naive = datetime.strptime(f'{date_str} {time_str}', '%Y-%m-%d %H:%M')
        tzname = request.context.get('tz') or _CLINIC_TZ
        try:
            local = pytz.timezone(tzname)
        except pytz.UnknownTimeZoneError:
            local = pytz.timezone(_CLINIC_TZ)
        return local.localize(naive).astimezone(pytz.UTC).replace(tzinfo=None)

    @http.route(
        '/book-consultation/submit',
        type='http', auth='public', website=True, methods=['POST'], csrf=True,
    )
    def book_submit(self, **post):
        values = self._get_booking_page_values()
        form = {
            'partner_name': (post.get('partner_name') or '').strip(),
            'email': (post.get('email') or '').strip(),
            'phone': (post.get('phone') or '').strip(),
            'date': (post.get('date') or '').strip(),
            'time': (post.get('time') or '').strip(),
            'notes': (post.get('notes') or '').strip()[:4000],
            'appointment_type_id': (post.get('appointment_type_id') or '').strip(),
        }
        values['booking_values'] = form

        # Honeypot: pretend success and do not store anything.
        if (post.get('company_url') or '').strip():
            return request.redirect('/book-consultation/thanks')

        error = None
        atype = request.env['tashafi.appointment.type']
        try:
            atype = request.env['tashafi.appointment.type'].sudo().browse(int(form['appointment_type_id']))
        except (TypeError, ValueError):
            atype = request.env['tashafi.appointment.type']

        if not form['partner_name']:
            error = _('Please enter your name.')
        elif not _EMAIL_RE.match(form['email']):
            error = _('Please enter a valid email address.')
        elif not atype.exists() or not atype.is_published:
            error = _('Please choose a consultation type.')
        elif not form['date'] or not form['time']:
            error = _('Please choose a date and a time.')
        else:
            try:
                start = self._parse_start(form['date'], form['time'][:5])
            except (ValueError, pytz.UnknownTimeZoneError):
                error = _('Please choose a valid date and time.')
                start = None

            if not error:
                try:
                    appointment = request.env['tashafi.appointment'].sudo().create({
                        'name': '%s – %s' % (atype.name, form['partner_name']),
                        'partner_name': form['partner_name'],
                        'email': form['email'],
                        'phone': form['phone'],
                        'notes': form['notes'],
                        'lang': self._visitor_lang(),
                        'appointment_type_id': atype.id,
                        'start': start,
                        'duration': atype.duration or 0.5,
                    })
                    appointment.action_confirm()
                except ValidationError as err:
                    error = err.args[0] if err.args else _('Could not book this slot.')
                else:
                    return request.redirect('/book-consultation/thanks')

        values['booking_error'] = error
        return request.render('tashafi_website.page_booking', values)

    @http.route(
        '/book-consultation/thanks',
        type='http', auth='public', website=True, sitemap=False,
    )
    def book_thanks(self, **kwargs):
        return request.render('tashafi_booking.page_booking_thanks', {})
