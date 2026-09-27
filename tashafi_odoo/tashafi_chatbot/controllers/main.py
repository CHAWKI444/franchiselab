# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request

class TashafiChatbot(http.Controller):

    @http.route('/chatbot', type='http', auth='public', website=True)
    def chatbot_page(self, **kwargs):
        return request.render('tashafi_chatbot.chatbot_page')
