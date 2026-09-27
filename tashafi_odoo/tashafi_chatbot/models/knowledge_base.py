# -*- coding: utf-8 -*-
from odoo import models, fields, api
import json
import logging

_logger = logging.getLogger(__name__)


class TashafiKnowledgeBase(models.Model):
    """Knowledge base documents for AI chatbot training."""
    _name = 'tashafi.knowledge.base'
    _description = 'Tashafi Chatbot Knowledge Base'
    _order = 'sequence, id'

    name = fields.Char(string='Document Title', required=True, translate=True)
    category = fields.Selection([
        ('services', 'Services'),
        ('faq', 'FAQ'),
        ('policies', 'Policies'),
        ('about', 'About Company'),
        ('process', 'Process & Methodology'),
        ('contact', 'Contact Information'),
    ], string='Category', required=True, default='faq')
    content_en = fields.Text(string='Content (English)', required=True)
    content_ar = fields.Text(string='Content (Arabic)')
    keywords = fields.Char(string='Keywords', help='Comma-separated keywords for matching')
    sequence = fields.Integer(string='Sequence', default=10)
    is_active = fields.Boolean(string='Active', default=True)
    last_reviewed = fields.Date(string='Last Reviewed')
    reviewed_by = fields.Many2one('res.users', string='Reviewed By')

    @api.model
    def _align_clinic_knowledge(self):
        """Replace consulting answers that were loaded with noupdate."""
        articles = {
            'tashafi_chatbot.kb_about': {
                'keywords': 'about,tashafi,who,abha,clinic,hospital',
                'content_en': (
                    'Tashafi is a medical complex on King Fahd Road in Abha, Saudi Arabia. '
                    'It has offered medical care for thirteen years. Patients book clinic visits '
                    'Saturday to Thursday, 9:00 to 16:00. Friday clinics are closed. '
                    'Emergency and ambulance care are available 24/7 on 92014580.'
                ),
                'content_ar': (
                    'تشافي مجمع طبي على طريق الملك فهد في أبها. يقدم الرعاية منذ ثلاث عشرة سنة. '
                    'مواعيد العيادات من السبت إلى الخميس، من 9:00 إلى 16:00. العيادات مغلقة يوم الجمعة. '
                    'الطوارئ والإسعاف متاحان على مدار الساعة على الرقم 92014580.'
                ),
            },
            'tashafi_chatbot.kb_services': {
                'keywords': 'services,clinic,specialty,cardiology,pediatrics,emergency,dental,laboratory',
                'content_en': (
                    'Tashafi lists these clinics and departments: general medicine and emergency, '
                    'surgery, gynecology and obstetrics, pediatrics, cardiology, neurology, psychiatry, '
                    'endocrinology, pulmonology, gastroenterology, urology, dentistry, radiology, '
                    'laboratory, and pharmacy. The full list is on the Services page.'
                ),
                'content_ar': (
                    'تشمل عيادات تشافي: الطب العام والطوارئ، الجراحة، النساء والولادة، الأطفال، القلب، '
                    'الأعصاب، الطب النفسي، الغدد، الصدر، الجهاز الهضمي، المسالك، الأسنان، الأشعة، المختبر، '
                    'والصيدلية. القائمة الكاملة في صفحة الخدمات.'
                ),
            },
            'tashafi_chatbot.kb_booking': {
                'keywords': 'book,appointment,schedule,visit,consultation,emergency',
                'content_en': (
                    'Book a clinic visit at /book-consultation. Choose a general consultation, '
                    'a specialist visit (write the specialty in the notes), or a follow-up. '
                    'The request is confirmed only when the clinic replies. Clinic hours are '
                    'Saturday to Thursday, 9:00 to 16:00. For an emergency call 92014580. '
                    'Do not use the booking form for emergencies.'
                ),
                'content_ar': (
                    'احجز زيارة عيادة من صفحة /book-consultation. اختر استشارة عامة أو زيارة تخصص '
                    '(اكتب التخصص في الملاحظات) أو متابعة. يُؤكد الموعد فقط عندما ترد العيادة. '
                    'ساعات العيادات من السبت إلى الخميس، 9:00 إلى 16:00. للطوارئ اتصل على 92014580. '
                    'لا تستخدم نموذج الحجز للطوارئ.'
                ),
            },
            'tashafi_chatbot.kb_contact': {
                'keywords': 'contact,email,phone,address,abha,hours,whatsapp',
                'content_en': (
                    'Tashafi Medical Complex is on King Fahd Road, Abha, Saudi Arabia. '
                    'Email info@tashafi.com.sa. Phone and WhatsApp: 92014580. '
                    'Clinic appointments: Saturday to Thursday, 9:00 to 16:00. Friday clinics are closed. '
                    'Emergency and ambulance: 24/7 on the same phone number.'
                ),
                'content_ar': (
                    'مجمع تشافي الطبي على طريق الملك فهد في أبها. البريد info@tashafi.com.sa. '
                    'الهاتف وواتساب: 92014580. مواعيد العيادات من السبت إلى الخميس، 9:00 إلى 16:00. '
                    'العيادات مغلقة يوم الجمعة. الطوارئ والإسعاف على مدار الساعة على نفس الرقم.'
                ),
            },
        }
        for xmlid, vals in articles.items():
            record = self.env.ref(xmlid, raise_if_not_found=False)
            if record:
                record.write(vals)

    def get_relevant_content(self, query, lang='en', limit=3):
        """Search knowledge base for relevant content matching query."""
        domain = [('is_active', '=', True)]
        results = self.sudo().search(domain, order='sequence')

        scored = []
        query_lower = query.lower()
        query_words = set(query_lower.split())

        for doc in results:
            score = 0
            # Keyword matching
            if doc.keywords:
                doc_keywords = [k.strip().lower() for k in doc.keywords.split(',')]
                for keyword in doc_keywords:
                    if keyword in query_lower:
                        score += 10
                    for word in query_words:
                        if word in keyword or keyword in word:
                            score += 3

            # Content matching
            content = doc.content_en if lang == 'en' else (doc.content_ar or doc.content_en)
            content_lower = content.lower() if content else ''
            for word in query_words:
                if len(word) > 2 and word in content_lower:
                    score += 1

            # Title matching
            if doc.name and any(w in doc.name.lower() for w in query_words):
                score += 5

            if score > 0:
                scored.append((score, doc, content))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [(doc, content) for _, doc, content in scored[:limit]]
