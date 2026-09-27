# -*- coding: utf-8 -*-
import re

from odoo import models, fields
from odoo.tools import html2plaintext

_TAWK_ID_RE = re.compile(r'^[A-Za-z0-9]+$')


class TashafiLivechatChannel(models.Model):
    """Extend Odoo livechat channel with CRM lead creation."""
    _inherit = 'im_livechat.channel'

    auto_create_lead = fields.Boolean(
        string='Auto-Create CRM Lead', default=True,
        help='Automatically create a CRM lead when a live chat session ends.'
    )
    default_language = fields.Selection([
        ('en', 'English'),
        ('ar', 'Arabic'),
    ], string='Default Language', default='en')
    tawk_to_enabled = fields.Boolean(
        string='Use tawk.to Instead', default=False,
        help='Enable tawk.to widget instead of Odoo native livechat.'
    )
    tawk_to_property_id = fields.Char(
        string='tawk.to Property ID',
        help='Your tawk.to property ID (found in tawk.to dashboard).'
    )
    tawk_to_widget_id = fields.Char(
        string='tawk.to Widget ID',
        help='Your tawk.to widget ID.'
    )
    def get_tawk_embed_url(self):
        """Return the tawk.to embed URL, or False when ids are missing or unsafe."""
        self.ensure_one()
        property_id = (self.tawk_to_property_id or '').strip()
        widget_id = (self.tawk_to_widget_id or '').strip()
        if not _TAWK_ID_RE.match(property_id) or not _TAWK_ID_RE.match(widget_id):
            return False
        return 'https://embed.tawk.to/%s/%s' % (property_id, widget_id)


class TashafiDiscussChannel(models.Model):
    """Create a CRM lead when a live chat session closes."""
    _inherit = 'discuss.channel'

    tashafi_lead_id = fields.Many2one('crm.lead', string='CRM Lead', readonly=True)

    def _close_livechat_session(self, **kwargs):
        to_convert = self.filtered(
            lambda channel: channel.channel_type == 'livechat'
            and channel.livechat_active
            and channel.message_ids
        )
        res = super()._close_livechat_session(**kwargs)
        for channel in to_convert:
            channel._tashafi_create_lead_from_chat()
        return res

    def _tashafi_create_lead_from_chat(self):
        """Create one CRM lead from the last visitor comments. Idempotent."""
        self.ensure_one()
        if self.tashafi_lead_id or self.channel_type != 'livechat':
            return self.tashafi_lead_id
        livechat = self.livechat_channel_id
        if not livechat or not livechat.auto_create_lead:
            return False

        operator = self.livechat_operator_id
        visitors = (self.channel_member_ids.partner_id - operator)[:1]
        visitor_name = self.anonymous_name or (visitors.name if visitors else '')
        visitor_email = visitors.email if visitors else ''

        messages_text = []
        for message in self.message_ids.sorted('date'):
            if message.message_type != 'comment' or not message.body:
                continue
            author = message.author_id.name if message.author_id else (visitor_name or 'Visitor')
            messages_text.append('%s: %s' % (author, html2plaintext(message.body)))

        if not messages_text:
            return False

        lead = self.env['crm.lead'].sudo().create({
            'name': 'Live Chat: %s' % (visitor_name or self.name),
            'contact_name': visitor_name or '',
            'email_from': visitor_email or '',
            'partner_id': visitors.id if visitors else False,
            'description': 'Live chat conversation:\n\n%s' % '\n'.join(messages_text[-20:]),
            'type': 'opportunity',
        })
        self.tashafi_lead_id = lead.id
        return lead
