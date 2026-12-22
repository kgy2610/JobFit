# core/test_access.py
from unittest import mock

from django.http import HttpResponse
from django.test import RequestFactory, SimpleTestCase, override_settings

from core.access import require_access


@override_settings(ACCESS_PASSWORD="secret")
class AccessCheckTests(SimpleTestCase):
    def test_missing_password_is_forbidden(self):
        self.assertEqual(self.client.post("/access/check").status_code, 403)

    def test_correct_password_passes(self):
        res = self.client.post("/access/check", {"access_password": "secret"})
        self.assertEqual(res.status_code, 200)

    def test_get_is_not_allowed(self):
        self.assertEqual(self.client.get("/access/check").status_code, 405)

    @override_settings(ACCESS_PASSWORD="")
    def test_unset_password_rejects_everything(self):
        res = self.client.post("/access/check", {"access_password": ""})
        self.assertEqual(res.status_code, 403)


@override_settings(ACCESS_PASSWORD="secret")
class RequireAccessTests(SimpleTestCase):
    def setUp(self):
        self.inner = mock.Mock(return_value=HttpResponse("ok"))
        self.view = require_access(self.inner)

    def test_wrong_password_does_not_call_inner_view(self):
        request = RequestFactory().post("/x", {"access_password": "wrong"})
        self.assertEqual(self.view(request).status_code, 403)
        self.inner.assert_not_called()

    def test_correct_password_calls_inner_view(self):
        request = RequestFactory().post("/x", {"access_password": "secret"})
        self.assertEqual(self.view(request).status_code, 200)
        self.inner.assert_called_once()
