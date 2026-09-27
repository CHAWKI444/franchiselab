# -*- coding: utf-8 -*-
from odoo.tests import TransactionCase, tagged

from odoo.addons.tashafi_chatbot.controllers.chatbot_api import TashafiChatbotAPI


@tagged('post_install', '-at_install')
class TestChatbotLanguage(TransactionCase):

    def test_detects_arabic(self):
        api = TashafiChatbotAPI()
        self.assertEqual(api._detect_language('مرحبا كيف حالك اليوم'), 'ar')

    def test_detects_english(self):
        api = TashafiChatbotAPI()
        self.assertEqual(api._detect_language('Hello, how are you today'), 'en')

    def test_empty_defaults_to_english(self):
        api = TashafiChatbotAPI()
        self.assertEqual(api._detect_language('12345'), 'en')
