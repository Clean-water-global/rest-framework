# Copyright 2026 ForgeFlow S.L. (https://www.forgeflow.com)
# License LGPL-3.0 or later (http://www.gnu.org/licenses/LGPL).
from unittest.mock import MagicMock, patch

from werkzeug.exceptions import Forbidden

from odoo.http import router
from odoo.tests.common import TransactionCase


class TestDatabaseSelection(TransactionCase):
    """Odoo 20 resolves the database before dispatch, via session or X-Odoo-Database."""

    def _select_db(self, db=None, header=None, allowed=("mydb",)):
        request = MagicMock()
        request.httprequest.headers = {"X-Odoo-Database": header} if header else {}
        request.httprequest.environ = {"HTTP_HOST": "example.com"}
        request.httprequest.cookies = {}
        session = MagicMock(db=db)
        with (
            patch.object(router, "session_store") as store,
            patch.object(router, "db_filter", side_effect=lambda names, host: set(names) & set(allowed)),
        ):
            store.return_value.get.return_value = session
            router._set_session_and_dbname(request)
        return request

    def test_existing_db(self):
        self.assertEqual(self._select_db(db="mydb").db, "mydb")

    def test_stateless_db_header(self):
        request = self._select_db(header="mydb")
        self.assertEqual(request.db, "mydb")
        self.assertFalse(request.session.can_save)

    def test_conflicting_session(self):
        with self.assertRaises(Forbidden):
            self._select_db(db="mydb", header="other")

    def test_db_rejected_by_filter(self):
        self.assertIsNone(self._select_db(header="forbidden").db)
