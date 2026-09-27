# -*- coding: utf-8 -*-
from odoo.tests import TransactionCase, tagged
from odoo.tools import html2plaintext


@tagged('post_install', '-at_install')
class TestTashafiLivechat(TransactionCase):

    def test_tawk_url_rejects_unsafe_ids(self):
        channel = self.env['im_livechat.channel'].create({
            'name': 'Tawk test',
            'tawk_to_enabled': True,
            'tawk_to_property_id': 'abc123',
            'tawk_to_widget_id': 'wid1',
        })
        self.assertEqual(
            channel.get_tawk_embed_url(),
            'https://embed.tawk.to/abc123/wid1',
        )
        channel.tawk_to_property_id = 'bad id'
        self.assertFalse(channel.get_tawk_embed_url())
        channel.tawk_to_property_id = ''
        self.assertFalse(channel.get_tawk_embed_url())

    def test_close_creates_one_lead(self):
        operator = self.env.user.partner_id
        livechat = self.env['im_livechat.channel'].create({
            'name': 'Tashafi test support',
            'auto_create_lead': True,
        })
        channel = self.env['discuss.channel'].with_context(mail_create_nosubscribe=True).create({
            'name': 'Visitor chat',
            'channel_type': 'livechat',
            'livechat_operator_id': operator.id,
            'livechat_channel_id': livechat.id,
            'anonymous_name': 'Sara',
        })
        channel.message_post(
            body='<p>I need an appointment</p>',
            message_type='comment',
            subtype_xmlid='mail.mt_comment',
        )
        lead = channel._tashafi_create_lead_from_chat()
        self.assertTrue(lead)
        self.assertIn('Sara', lead.name)
        plain = html2plaintext(lead.description)
        self.assertIn('I need an appointment', plain)
        self.assertNotIn('<p>', plain)
        self.assertEqual(channel._tashafi_create_lead_from_chat(), lead)

        livechat.auto_create_lead = False
        other = self.env['discuss.channel'].with_context(mail_create_nosubscribe=True).create({
            'name': 'No lead chat',
            'channel_type': 'livechat',
            'livechat_operator_id': operator.id,
            'livechat_channel_id': livechat.id,
        })
        other.message_post(body='Hello', message_type='comment', subtype_xmlid='mail.mt_comment')
        self.assertFalse(other._tashafi_create_lead_from_chat())
