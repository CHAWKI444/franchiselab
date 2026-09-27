# -*- coding: utf-8 -*-
"""Community booking: appointment types, requests, calendar events, CRM leads.

Does not depend on the Enterprise ``appointment`` module.
"""
from datetime import timedelta

from odoo import api, fields, models, Command, _
from odoo.exceptions import ValidationError


class TashafiAppointmentType(models.Model):
    _name = 'tashafi.appointment.type'
    _description = 'Tashafi Appointment Type'
    _order = 'sequence, id'

    name = fields.Char(string='Name', required=True, translate=True)
    description = fields.Text(string='Description', translate=True)
    duration = fields.Float(
        string='Duration (hours)', default=0.5, required=True,
        help='Length of the appointment in hours. 0.5 = 30 minutes.',
    )
    consultation_type = fields.Selection([
        ('discovery', 'General consultation'),
        ('strategy', 'Specialist visit'),
        ('follow_up', 'Follow-up visit'),
        ('workshop', 'Other visit'),
    ], string='Consultation Type', default='discovery', required=True)
    service_id = fields.Many2one(
        'tashafi.service', string='Related Service',
        help='Optional link to a service shown on the website.',
    )
    auto_create_lead = fields.Boolean(
        string='Auto-Create CRM Lead', default=True,
    )
    price_label = fields.Char(string='Price Label', translate=True, default='Free')
    sequence = fields.Integer(string='Sequence', default=10)
    is_published = fields.Boolean(string='Published', default=True)

    @api.depends('duration')
    def _compute_duration_label(self):
        for rec in self:
            minutes = int(round((rec.duration or 0) * 60))
            if minutes <= 0:
                rec.duration_label = ''
            elif minutes < 60:
                rec.duration_label = _('%s min') % minutes
            elif minutes % 60 == 0:
                hours = minutes // 60
                rec.duration_label = _('%s h') % hours if hours != 1 else _('1 hour')
            else:
                rec.duration_label = _('%sh %smin') % (minutes // 60, minutes % 60)

    duration_label = fields.Char(
        string='Duration', compute='_compute_duration_label',
    )

    @api.model
    def _align_clinic_types(self):
        """Replace consulting appointment labels that were loaded with noupdate."""
        types = {
            'tashafi_booking.type_discovery': {
                'name': 'General consultation',
                'description': '30-minute clinic visit for a new concern.',
                'duration': 0.5,
                'price_label': 'Clinic visit',
            },
            'tashafi_booking.type_strategy': {
                'name': 'Specialist visit',
                'description': '30-minute visit. Write the specialty in the notes.',
                'duration': 0.5,
                'price_label': 'Clinic visit',
            },
            'tashafi_booking.type_followup': {
                'name': 'Follow-up visit',
                'description': '30-minute visit after an earlier appointment.',
                'duration': 0.5,
                'price_label': 'Follow-up',
            },
        }
        for xmlid, vals in types.items():
            record = self.env.ref(xmlid, raise_if_not_found=False)
            if record:
                record.write(vals)


class TashafiAppointment(models.Model):
    _name = 'tashafi.appointment'
    _description = 'Tashafi Appointment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'start desc, id desc'

    name = fields.Char(string='Subject', required=True, tracking=True)
    partner_name = fields.Char(string='Visitor Name', required=True)
    email = fields.Char(string='Email', required=True)
    phone = fields.Char(string='Phone')
    notes = fields.Text(string='Notes')
    lang = fields.Selection([
        ('en', 'English'),
        ('ar', 'Arabic'),
    ], string='Language', default='en')
    appointment_type_id = fields.Many2one(
        'tashafi.appointment.type', string='Type', required=True, ondelete='restrict',
    )
    start = fields.Datetime(string='Start', required=True, tracking=True)
    duration = fields.Float(string='Duration (hours)', required=True, default=0.5)
    state = fields.Selection([
        ('requested', 'Requested'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='requested', required=True, tracking=True)
    partner_id = fields.Many2one('res.partner', string='Contact', readonly=True)
    lead_id = fields.Many2one('crm.lead', string='CRM Lead', readonly=True)
    calendar_event_id = fields.Many2one('calendar.event', string='Calendar Event', readonly=True)

    @api.constrains('start')
    def _check_start_not_past(self):
        grace = fields.Datetime.now() - timedelta(minutes=5)
        for appt in self:
            if appt.start and appt.start < grace and appt.state != 'cancelled':
                raise ValidationError(_('Please choose a future date and time.'))

    def action_confirm(self):
        """Create the calendar event, optional CRM lead, and queue a confirmation email."""
        for appt in self:
            if appt.state == 'cancelled':
                continue
            if appt.state == 'confirmed' and appt.calendar_event_id:
                continue
            appt._confirm_one()
        return True

    def action_cancel(self):
        self.write({'state': 'cancelled'})
        return True

    def _confirm_one(self):
        self.ensure_one()
        partner = self._get_or_create_partner()
        organizer = self._organizer_user()
        stop = self.start + timedelta(hours=self.duration or 0.5)
        event = self.env['calendar.event'].sudo().with_context(dont_notify=True).create({
            'name': self.name,
            'start': self.start,
            'stop': stop,
            'duration': self.duration or 0.5,
            'description': self.notes or '',
            'user_id': organizer.id,
            'partner_ids': [Command.link(partner.id), Command.link(organizer.partner_id.id)],
        })
        lead = self.env['crm.lead']
        if self.appointment_type_id.auto_create_lead:
            source = self.env.ref('utm.utm_source_website', raise_if_not_found=False)
            lead = self.env['crm.lead'].sudo().create({
                'name': self.name,
                'contact_name': self.partner_name,
                'email_from': self.email,
                'phone': self.phone or '',
                'partner_id': partner.id,
                'description': _(
                    'Appointment requested on the website.\nType: %(type)s\nStart: %(start)s\nNotes: %(notes)s',
                    type=self.appointment_type_id.name,
                    start=self.start,
                    notes=self.notes or '-',
                ),
                'type': 'opportunity',
                'source_id': source.id if source else False,
            })
        self.write({
            'state': 'confirmed',
            'partner_id': partner.id,
            'calendar_event_id': event.id,
            'lead_id': lead.id if lead else False,
        })
        template = self.env.ref(
            'tashafi_booking.mail_template_appointment_requested',
            raise_if_not_found=False,
        )
        if template and self.email:
            template.sudo().send_mail(self.id, force_send=False)

    def _get_or_create_partner(self):
        self.ensure_one()
        email = (self.email or '').strip()
        partner = self.env['res.partner'].sudo().search([('email', '=ilike', email)], limit=1)
        if partner:
            if self.phone and not partner.phone:
                partner.phone = self.phone
            return partner
        return self.env['res.partner'].sudo().create({
            'name': self.partner_name,
            'email': email,
            'phone': self.phone or False,
        })

    def _organizer_user(self):
        """Internal user who owns the calendar event."""
        user = self.env['res.users'].sudo().search([
            ('share', '=', False),
            ('active', '=', True),
        ], limit=1)
        return user or self.env.ref('base.user_admin')
