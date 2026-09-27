# -*- coding: utf-8 -*-
from datetime import timedelta

from odoo import fields
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestTashafiAppointment(TransactionCase):

    def _create_type(self, auto_lead=True):
        return self.env['tashafi.appointment.type'].create({
            'name': 'Test Call',
            'duration': 0.5,
            'auto_create_lead': auto_lead,
        })

    def test_confirm_creates_event_partner_and_lead(self):
        atype = self._create_type(auto_lead=True)
        start = fields.Datetime.now() + timedelta(days=2)
        appointment = self.env['tashafi.appointment'].create({
            'name': 'Test Call – Visitor',
            'partner_name': 'Visitor',
            'email': 'visitor-phase1@example.com',
            'phone': '+966500000001',
            'appointment_type_id': atype.id,
            'start': start,
            'duration': 0.5,
        })
        appointment.action_confirm()

        self.assertEqual(appointment.state, 'confirmed')
        self.assertTrue(appointment.calendar_event_id)
        self.assertTrue(appointment.partner_id)
        self.assertEqual(appointment.partner_id.email, 'visitor-phase1@example.com')
        self.assertTrue(appointment.lead_id)
        self.assertEqual(appointment.lead_id.email_from, 'visitor-phase1@example.com')

        event_id = appointment.calendar_event_id.id
        lead_id = appointment.lead_id.id
        appointment.action_confirm()
        self.assertEqual(appointment.calendar_event_id.id, event_id)
        self.assertEqual(appointment.lead_id.id, lead_id)

    def test_confirm_skips_lead_when_disabled(self):
        atype = self._create_type(auto_lead=False)
        appointment = self.env['tashafi.appointment'].create({
            'name': 'Follow-up – Visitor',
            'partner_name': 'Visitor',
            'email': 'visitor-nolead@example.com',
            'appointment_type_id': atype.id,
            'start': fields.Datetime.now() + timedelta(days=3),
            'duration': 0.5,
        })
        appointment.action_confirm()
        self.assertEqual(appointment.state, 'confirmed')
        self.assertTrue(appointment.calendar_event_id)
        self.assertFalse(appointment.lead_id)
