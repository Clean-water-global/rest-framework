# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl).
from odoo import models


class AuthJwtValidator(models.Model):
    _inherit = "auth.jwt.validator"

    def _fastapi_partner_authenticated(self, partner, lang, response):
        """Hook for endpoint-specific language negotiation after authentication."""
