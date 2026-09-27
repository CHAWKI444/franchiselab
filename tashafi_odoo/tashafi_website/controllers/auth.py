# -*- coding: utf-8 -*-
"""Website login and signup using Odoo session + res.users (auth_signup)."""
import logging
import re

from odoo import http, _
from odoo.exceptions import AccessDenied, UserError
from odoo.http import request

from odoo.addons.auth_signup.models.res_partner import SignupError
from odoo.addons.web.controllers.home import Home
from odoo.addons.web.controllers.utils import ensure_db

_logger = logging.getLogger(__name__)

_EMAIL_RE = re.compile(
    r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
    r"(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)+$"
)


def _sanitize_redirect(url, default="/"):
    """Block open redirects; only same-site relative paths are allowed."""
    if not url:
        return default
    url = (url or "").strip()
    if len(url) > 2048:
        return default
    if "://" in url or url.startswith("//"):
        return default
    if not url.startswith("/"):
        return default
    return url


def _signup_enabled():
    return request.env["res.users"]._get_signup_invitation_scope() == "b2c"


def _login_redirect(uid, redirect=None):
    return Home()._login_redirect(uid, redirect=redirect)


class TashafiWebsiteAuth(http.Controller):

    @http.route("/login", type="http", auth="public", website=True, sitemap=True)
    def tashafi_login(self, redirect=None, **kw):
        ensure_db()
        safe_redir = _sanitize_redirect(redirect or request.params.get("redirect"))
        if request.httprequest.method == "GET" and request.session.uid:
            return request.redirect(safe_redir)

        values = {
            "login": kw.get("login") or request.params.get("login") or "",
            "redirect": safe_redir,
            "error": None,
        }

        if request.httprequest.method == "POST":
            login = (request.params.get("login") or "").strip()
            password = request.params.get("password") or ""

            values["login"] = login

            if not login or not password:
                values["error"] = _("Please enter your email and password.")
            elif not _EMAIL_RE.match(login):
                values["error"] = _("Please enter a valid email address.")
            else:
                try:
                    uid = request.session.authenticate(request.db, login, password)
                    return request.redirect(
                        _login_redirect(uid, redirect=values["redirect"])
                    )
                except AccessDenied as e:
                    if e.args == AccessDenied().args:
                        values["error"] = _("Wrong login or password.")
                    else:
                        values["error"] = e.args[0] if e.args else str(e)

        response = request.render("tashafi_website.page_login", values)
        response.headers["Cache-Control"] = "no-cache"
        return response

    @http.route("/signup", type="http", auth="public", website=True, sitemap=True)
    def tashafi_signup(self, redirect=None, **kw):
        ensure_db()
        signup_allowed = _signup_enabled()

        safe_redir = _sanitize_redirect(redirect or request.params.get("redirect"))
        if request.httprequest.method == "GET" and request.session.uid:
            return request.redirect(safe_redir)

        values = {
            "name": kw.get("name") or request.params.get("name") or "",
            "login": kw.get("login") or request.params.get("login") or "",
            "redirect": safe_redir,
            "error": None,
            "signup_allowed": signup_allowed,
        }

        if request.httprequest.method == "POST":
            if not signup_allowed:
                values["error"] = _(
                    "New account registration is disabled on this website. "
                    "Please contact us or ask an administrator to enable "
                    "public sign up (Settings: Customer Account / B2C)."
                )
            else:
                name = (request.params.get("name") or "").strip()
                login = (request.params.get("login") or "").strip()
                password = request.params.get("password") or ""
                confirm = request.params.get("confirm_password") or ""

                values.update(name=name, login=login)

                if not name:
                    values["error"] = _("Please enter your name.")
                elif not login:
                    values["error"] = _("Please enter your email.")
                elif not _EMAIL_RE.match(login):
                    values["error"] = _("Please enter a valid email address.")
                elif len(password) < 6:
                    values["error"] = _("Password must be at least 6 characters.")
                elif password != confirm:
                    values["error"] = _(
                        "Passwords do not match; please retype them."
                    )
                else:
                    try:
                        if not request.env["ir.http"]._verify_request_recaptcha_token(
                            "signup"
                        ):
                            raise UserError(
                                _(
                                    "Suspicious activity detected by Google "
                                    "reCaptcha."
                                )
                            )

                        user_vals = {
                            "login": login,
                            "name": name,
                            "password": password,
                        }
                        supported = [
                            code
                            for code, _ in request.env["res.lang"].get_installed()
                        ]
                        lang = request.context.get("lang", "")
                        if lang in supported:
                            user_vals["lang"] = lang

                        signup_login, signup_password = (
                            request.env["res.users"].sudo().signup(user_vals, None)
                        )
                        request.env.cr.commit()

                        uid = request.session.authenticate(
                            request.db, signup_login, signup_password
                        )
                        if not uid:
                            raise SignupError(
                                _("Authentication failed after signup.")
                            )

                        template = request.env.ref(
                            "auth_signup.mail_template_user_signup_account_created",
                            raise_if_not_found=False,
                        )
                        if template:
                            user_rec = (
                                request.env["res.users"]
                                .sudo()
                                .search([("login", "=", signup_login)], limit=1)
                            )
                            if user_rec:
                                template.sudo().send_mail(
                                    user_rec.id, force_send=True
                                )

                        return request.redirect(
                            _login_redirect(uid, redirect=values["redirect"])
                        )
                    except UserError as e:
                        values["error"] = e.args[0]
                    except SignupError as e:
                        if request.env["res.users"].sudo().search(
                            [("login", "=", login)], limit=1
                        ):
                            values["error"] = _(
                                "Another user is already registered using this "
                                "email address."
                            )
                        else:
                            _logger.warning("Signup error: %s", e)
                            values["error"] = _("Could not create a new account.")
                    except Exception:
                        _logger.exception("Unexpected signup error")
                        values["error"] = _(
                            "Could not create your account. Please try again "
                            "later."
                        )

        response = request.render("tashafi_website.page_signup", values)
        response.headers["Cache-Control"] = "no-cache"
        return response

    @http.route("/logout", type="http", auth="public", website=True)
    def tashafi_logout(self, redirect="/", **kw):
        """Optional friendly URL; delegates to Odoo session logout."""
        if request.session.uid:
            request.session.logout(keep_db=True)
        return request.redirect(_sanitize_redirect(redirect, default="/"))
