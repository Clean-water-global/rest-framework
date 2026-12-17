# License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl).
from unittest.mock import Mock, patch

from odoo.tests import TransactionCase

from .. import dependencies


class TestJwtLanguage(TransactionCase):
    def setUp(self):
        super().setUp()
        self.user = self.env.ref("base.user_admin")
        self.validator = Mock(cookie_enabled=False)
        self.validator._get_and_check_uid.return_value = self.user.id
        self.validator._get_and_check_partner_id.return_value = self.user.partner_id.id
        self.startPatcher(
            patch.object(
                dependencies, "_get_auth_jwt_validator", return_value=self.validator
            )
        )
        self.startPatcher(
            patch.object(
                dependencies,
                "_get_jwt_payload_and_validator",
                return_value=({}, self.validator),
            )
        )

    def test_partner_hook_receives_negotiated_language(self):
        hook = self.validator._fastapi_partner_authenticated
        auth = dependencies.AuthJwtPartner()
        for header, expected in (
            ("xx-YY,en-US;q=0.8", "en_US"),
            ("en_US", "en_US"),
            ("xx-YY", None),
            (None, None),
        ):
            with self.subTest(header=header):
                response = Mock()
                partner = auth(Mock(), response, "token", None, self.env, header)
                hook.assert_called_with(partner, expected, response)

    def test_public_and_authenticated_environment_languages(self):
        auth = dependencies.AuthJwtOdooEnv(allow_unauthenticated=True)
        for token, uid in (
            (None, self.env.ref("base.public_user").id),
            ("token", self.user.id),
        ):
            with self.subTest(uid=uid):
                env = auth(Mock(), Mock(), token, None, self.env, "en-US,en;q=0.9")
                self.assertEqual(env.uid, uid)
                self.assertEqual(env.lang, "en_US")
                env = auth(Mock(), Mock(), token, None, self.env, "xx-YY")
                self.assertNotIn("lang", env.context)
