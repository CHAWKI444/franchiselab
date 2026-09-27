# -*- coding: utf-8 -*-
import uuid
import logging
import re
from datetime import timedelta

from odoo import fields, http
from odoo.http import request

_logger = logging.getLogger(__name__)


class TashafiChatbotAPI(http.Controller):
    """REST API endpoints for the AI chatbot widget."""

    @http.route('/chatbot/init', type='json', auth='public', website=True)
    def chatbot_init(self, **kwargs):
        """Initialize a new chatbot session."""
        config = request.env['tashafi.chatbot.config'].sudo().search(
            [('is_active', '=', True)], limit=1
        )
        if not config:
            return {'error': 'Chatbot not configured'}

        session_id = str(uuid.uuid4())
        session = request.env['tashafi.chatbot.session'].sudo().create({
            'name': session_id,
        })

        # Detect language from browser
        lang = kwargs.get('lang', 'en')
        if lang.startswith('ar'):
            lang = 'ar'
        else:
            lang = 'en'

        session.language = lang
        welcome = config.welcome_message_ar if lang == 'ar' else config.welcome_message_en

        # Store welcome message
        request.env['tashafi.chatbot.message'].sudo().create({
            'session_id': session.id,
            'content': welcome,
            'is_user': False,
            'language': lang,
        })

        return {
            'session_id': session_id,
            'welcome_message': welcome,
            'language': lang,
        }

    @http.route('/chatbot/message', type='json', auth='public', website=True)
    def chatbot_message(self, session_id, message, **kwargs):
        """Process a user message and return AI response."""
        session = request.env['tashafi.chatbot.session'].sudo().search(
            [('name', '=', session_id)], limit=1
        )
        if not session:
            return {'error': 'Session not found or closed'}
        # Legacy: rating used to set state=closed; reopen so the same browser session keeps working.
        if session.state == 'closed':
            session.state = 'active'
        elif session.state not in ('active', 'escalated'):
            return {'error': 'Session not found or closed'}

        message = (message or '').strip()
        if not message:
            return {'error': 'Empty message'}
        if len(message) > 2000:
            return {'error': 'Message is too long'}

        recent_since = fields.Datetime.now() - timedelta(seconds=60)
        recent_count = request.env['tashafi.chatbot.message'].sudo().search_count([
            ('session_id', '=', session.id),
            ('is_user', '=', True),
            ('create_date', '>=', recent_since),
        ])
        if recent_count >= 12:
            return {'error': 'Too many messages. Please wait a moment.'}

        config = request.env['tashafi.chatbot.config'].sudo().search(
            [('is_active', '=', True)], limit=1
        )
        if not config:
            return {'error': 'Chatbot not configured'}

        # Detect language
        lang = self._detect_language(message)
        session.language = lang

        # Store user message
        request.env['tashafi.chatbot.message'].sudo().create({
            'session_id': session.id,
            'content': message,
            'is_user': True,
            'language': lang,
        })

        # Search knowledge base
        kb = request.env['tashafi.knowledge.base']
        relevant_docs = kb.get_relevant_content(message, lang=lang, limit=3)

        # Generate response
        response_data = self._generate_response(message, relevant_docs, config, lang)

        # Store bot response
        msg_vals = {
            'session_id': session.id,
            'content': response_data['response'],
            'is_user': False,
            'language': lang,
            'confidence_score': response_data.get('confidence', 0),
        }
        if relevant_docs:
            msg_vals['knowledge_doc_ids'] = [(6, 0, [doc.id for doc, _ in relevant_docs])]
        request.env['tashafi.chatbot.message'].sudo().create(msg_vals)

        # Check for escalation
        result = {
            'response': response_data['response'],
            'language': lang,
            'confidence': response_data.get('confidence', 0),
        }

        if response_data.get('confidence', 0) < config.confidence_threshold:
            result['escalation_options'] = self._get_escalation_options(lang)

        return result

    @http.route('/chatbot/history', type='json', auth='public', website=True)
    def chatbot_history(self, session_id, **kwargs):
        """Return stored messages for an existing session."""
        session = request.env['tashafi.chatbot.session'].sudo().search(
            [('name', '=', session_id)], limit=1
        )
        if not session:
            return {'error': 'Session not found'}

        messages = []
        for msg in session.message_ids.sorted('create_date'):
            messages.append({
                'content': msg.content or '',
                'is_user': bool(msg.is_user),
                'language': msg.language or session.language or 'en',
            })

        return {
            'session_id': session.name,
            'language': session.language or 'en',
            'messages': messages,
            'state': session.state,
        }

    @http.route('/chatbot/escalate', type='json', auth='public', website=True)
    def chatbot_escalate(self, session_id, escalation_type, **kwargs):
        """Handle escalation from chatbot to booking/contact/livechat."""
        session = request.env['tashafi.chatbot.session'].sudo().search(
            [('name', '=', session_id)], limit=1
        )
        if not session:
            return {'error': 'Session not found'}

        session.escalation_type = escalation_type
        session.state = 'escalated'

        config = request.env['tashafi.chatbot.config'].sudo().search(
            [('is_active', '=', True)], limit=1
        )

        # Auto-create lead
        if config and config.auto_create_lead:
            session.visitor_name = kwargs.get('name', '')
            session.visitor_email = kwargs.get('email', '')
            session.action_create_lead()

        redirect_urls = {
            'booking': '/book-consultation',
            'contact': '/contact',
            'livechat': '#livechat',
        }

        return {
            'redirect': redirect_urls.get(escalation_type, '/contact'),
            'message': 'Thank you! Redirecting you now...' if session.language == 'en'
                       else 'شكراً لك! جاري تحويلك الآن...',
        }

    @http.route('/chatbot/rate', type='json', auth='public', website=True)
    def chatbot_rate(self, session_id, rating, **kwargs):
        """Allow visitor to rate the chatbot conversation."""
        session = request.env['tashafi.chatbot.session'].sudo().search(
            [('name', '=', session_id)], limit=1
        )
        if session:
            session.rating = str(min(max(int(rating), 1), 5))
            # Do not set state=closed here: it blocked further messages while the same
            # session id stayed in the browser localStorage.
            return {'success': True}
        return {'error': 'Session not found'}

    def _detect_language(self, text):
        """Simple Arabic vs English detection based on character ranges."""
        arabic_pattern = re.compile(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]')
        arabic_chars = len(arabic_pattern.findall(text))
        total_alpha = len(re.findall(r'[a-zA-Z]', text)) + arabic_chars
        if total_alpha == 0:
            return 'en'
        return 'ar' if arabic_chars / total_alpha > 0.3 else 'en'

    def _generate_response(self, message, relevant_docs, config, lang):
        """
        Generate AI response using knowledge base.
        Falls back to KB-only responses if no AI API is configured.
        """
        if relevant_docs:
            # Build response from knowledge base
            context_parts = []
            for doc, content in relevant_docs:
                context_parts.append(content)

            if config.api_key and config.ai_provider in ('openai', 'anthropic', 'mistral'):
                return self._call_ai_api(message, context_parts, config, lang)

            # Fallback: return first relevant KB content
            return {
                'response': context_parts[0][:800] if context_parts else '',
                'confidence': 0.7,
            }

        # No relevant docs found
        fallback = config.fallback_message_ar if lang == 'ar' else config.fallback_message_en
        return {
            'response': fallback,
            'confidence': 0.1,
        }

    def _call_ai_api(self, message, context_parts, config, lang):
        """
        Call external AI API for response generation.
        Requires API key to be configured.
        """
        try:
            import requests as req

            context = '\n\n---\n\n'.join(context_parts)
            lang_instruction = (
                'Respond in Arabic.' if lang == 'ar'
                else 'Respond in English.'
            )

            system_prompt = (
                f"You are Tashafi's helpful assistant. "
                f"Answer based ONLY on the provided context. "
                f"If the context doesn't contain the answer, say so politely and offer "
                f"to connect the user with a human. {lang_instruction}\n\n"
                f"Context:\n{context}"
            )

            if config.ai_provider == 'openai':
                headers = {
                    'Authorization': f'Bearer {config.api_key}',
                    'Content-Type': 'application/json',
                }
                payload = {
                    'model': config.model_name or 'gpt-4o-mini',
                    'messages': [
                        {'role': 'system', 'content': system_prompt},
                        {'role': 'user', 'content': message},
                    ],
                    'max_tokens': config.max_tokens or 500,
                    'temperature': config.temperature or 0.3,
                }
                resp = req.post(
                    'https://api.openai.com/v1/chat/completions',
                    headers=headers,
                    json=payload,
                    timeout=30,
                )
                resp.raise_for_status()
                data = resp.json()
                ai_response = data['choices'][0]['message']['content']
                return {'response': ai_response, 'confidence': 0.85}

            elif config.ai_provider == 'anthropic':
                headers = {
                    'x-api-key': config.api_key,
                    'Content-Type': 'application/json',
                    'anthropic-version': '2023-06-01',
                }
                payload = {
                    'model': config.model_name or 'claude-3-haiku-20240307',
                    'system': system_prompt,
                    'messages': [{'role': 'user', 'content': message}],
                    'max_tokens': config.max_tokens or 500,
                }
                resp = req.post(
                    'https://api.anthropic.com/v1/messages',
                    headers=headers,
                    json=payload,
                    timeout=30,
                )
                resp.raise_for_status()
                data = resp.json()
                ai_response = data['content'][0]['text']
                return {'response': ai_response, 'confidence': 0.85}

            elif config.ai_provider == 'mistral':
                headers = {
                    'Authorization': f'Bearer {config.api_key}',
                    'Content-Type': 'application/json',
                }
                payload = {
                    'model': config.model_name or 'mistral-small-latest',
                    'messages': [
                        {'role': 'system', 'content': system_prompt},
                        {'role': 'user', 'content': message},
                    ],
                    'max_tokens': config.max_tokens or 500,
                    'temperature': config.temperature or 0.3,
                }
                resp = req.post(
                    'https://api.mistral.ai/v1/chat/completions',
                    headers=headers,
                    json=payload,
                    timeout=30,
                )
                resp.raise_for_status()
                data = resp.json()
                ai_response = data['choices'][0]['message']['content']
                return {'response': ai_response, 'confidence': 0.85}

        except Exception as e:
            _logger.error('AI API error: %s', str(e))

        # Fallback to KB content
        return {
            'response': context_parts[0][:800] if context_parts else '',
            'confidence': 0.5,
        }


    def _get_escalation_options(self, lang):
        """Return escalation options in the appropriate language."""
        if lang == 'ar':
            return [
                {'type': 'booking', 'label': '📅 حجز استشارة', 'icon': 'fa-calendar'},
                {'type': 'contact', 'label': '📝 نموذج اتصال', 'icon': 'fa-envelope'},
                {'type': 'livechat', 'label': '💬 محادثة مباشرة', 'icon': 'fa-comments'},
            ]
        return [
            {'type': 'booking', 'label': '📅 Book a Consultation', 'icon': 'fa-calendar'},
            {'type': 'contact', 'label': '📝 Contact Form', 'icon': 'fa-envelope'},
            {'type': 'livechat', 'label': '💬 Live Chat', 'icon': 'fa-comments'},
        ]
