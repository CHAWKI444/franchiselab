# -*- coding: utf-8 -*-
from odoo import models, fields, api
import logging

_logger = logging.getLogger(__name__)


class TashafiChatbotSession(models.Model):
    """Tracks individual chatbot conversations."""
    _name = 'tashafi.chatbot.session'
    _description = 'Tashafi Chatbot Session'
    _order = 'create_date desc'

    name = fields.Char(string='Session ID', required=True, readonly=True)
    visitor_name = fields.Char(string='Visitor Name')
    visitor_email = fields.Char(string='Visitor Email')
    language = fields.Selection([
        ('en', 'English'),
        ('ar', 'Arabic'),
    ], string='Language', default='en')
    message_ids = fields.One2many('tashafi.chatbot.message', 'session_id', string='Chat Messages')
    state = fields.Selection([
        ('active', 'Active'),
        ('escalated', 'Escalated'),
        ('closed', 'Closed'),
    ], string='State', default='active')
    escalation_type = fields.Selection([
        ('booking', 'Booking'),
        ('contact', 'Contact Form'),
        ('livechat', 'Live Chat'),
    ], string='Escalation Type')
    lead_id = fields.Many2one('crm.lead', string='CRM Lead', readonly=True)
    message_count = fields.Integer(string='Message Count', compute='_compute_message_count')
    rating = fields.Selection([
        ('1', '⭐'), ('2', '⭐⭐'), ('3', '⭐⭐⭐'),
        ('4', '⭐⭐⭐⭐'), ('5', '⭐⭐⭐⭐⭐'),
    ], string='Rating')

    @api.depends('message_ids')
    def _compute_message_count(self):
        for session in self:
            session.message_count = len(session.message_ids)

    @api.model
    def _tashafi_drop_public_acl(self):
        """Remove legacy public ACLs that let visitors read every conversation."""
        self.env['ir.model.access'].sudo().search([
            ('name', 'in', [
                'tashafi.knowledge.base.public',
                'tashafi.chatbot.session.public',
                'tashafi.chatbot.message.public',
            ]),
        ]).unlink()

    def action_create_lead(self):
        """Create CRM lead from chatbot session."""
        self.ensure_one()
        conversation = '\n'.join([
            f"{'Visitor' if m.is_user else 'Bot'}: {m.content}"
            for m in self.message_ids.sorted('create_date')
        ])
        lead = self.env['crm.lead'].create({
            'name': f'Chatbot: {self.visitor_name or self.name}',
            'contact_name': self.visitor_name or '',
            'email_from': self.visitor_email or '',
            'description': f"Chatbot conversation:\n\n{conversation}",
            'type': 'opportunity',
        })
        self.lead_id = lead.id
        self.state = 'escalated'
        return lead


class TashafiChatbotMessage(models.Model):
    """Individual messages within a chatbot session."""
    _name = 'tashafi.chatbot.message'
    _description = 'Tashafi Chatbot Message'
    _order = 'create_date asc'

    session_id = fields.Many2one('tashafi.chatbot.session', string='Session',
                                  required=True, ondelete='cascade')
    content = fields.Text(string='Content', required=True)
    is_user = fields.Boolean(string='From Visitor', default=False)
    language = fields.Selection([
        ('en', 'English'),
        ('ar', 'Arabic'),
    ], string='Language', default='en')
    knowledge_doc_ids = fields.Many2many(
        'tashafi.knowledge.base', string='Sources Used',
        help='Knowledge base documents used to generate this response.'
    )
    confidence_score = fields.Float(string='Confidence', digits=(3, 2))


class TashafiChatbotConfig(models.Model):
    """Configuration for the AI chatbot."""
    _name = 'tashafi.chatbot.config'
    _description = 'Tashafi Chatbot Configuration'

    name = fields.Char(string='Config Name', default='Default', required=True)
    is_active = fields.Boolean(string='Active', default=True)

    # AI Provider Settings
    ai_provider = fields.Selection([
        ('openai', 'OpenAI (GPT)'),
        ('anthropic', 'Anthropic (Claude)'),
        ('mistral', 'Mistral AI'),
        ('local', 'Local / Custom'),
    ], string='AI Provider', default='mistral')
    api_key = fields.Char(string='API Key', groups='base.group_system')
    model_name = fields.Char(string='Model', default='mistral-small-latest')
    max_tokens = fields.Integer(string='Max Response Tokens', default=500)
    temperature = fields.Float(string='Temperature', default=0.3, digits=(2, 1))

    # Behaviour
    welcome_message_en = fields.Text(
        string='Welcome Message (EN)',
        default="Hello! 👋 I'm the Tashafi assistant. How can I help you today?"
    )
    welcome_message_ar = fields.Text(
        string='Welcome Message (AR)',
        default="مرحباً! 👋 أنا مساعد تشافي. كيف يمكنني مساعدتك اليوم؟"
    )
    fallback_message_en = fields.Text(
        string='Fallback Message (EN)',
        default="I'm not sure I can help with that. Would you like to:\n"
                "• Book a consultation\n• Chat with our team\n• Submit a contact form"
    )
    fallback_message_ar = fields.Text(
        string='Fallback Message (AR)',
        default="لست متأكداً من إمكانية المساعدة في هذا الأمر. هل ترغب في:\n"
                "• حجز استشارة\n• التحدث مع فريقنا\n• إرسال نموذج اتصال"
    )
    confidence_threshold = fields.Float(
        string='Confidence Threshold', default=0.5, digits=(2, 1),
        help='Below this threshold, escalation options are shown.'
    )
    auto_create_lead = fields.Boolean(
        string='Auto-Create Lead on Escalation', default=True
    )
