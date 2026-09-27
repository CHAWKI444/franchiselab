# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request


class TashafiBooking(http.Controller):
    """Legacy /booking URL. The canonical page is /book-consultation."""

    @http.route(['/booking'], type='http', auth='public', website=True, sitemap=False)
    def booking_index(self, **kwargs):
        return request.redirect('/book-consultation', code=301)
