# core/test_index.py
import re

from django.test import Client, SimpleTestCase, override_settings


class IndexPageTests(SimpleTestCase):
    def test_has_password_form(self):
        html = self.client.get("/").content.decode()
        self.assertIn('name="access_password"', html)
        self.assertIn('type="password"', html)

    @override_settings(ACCESS_PASSWORD="secret")
    def test_page_form_flow_works_with_csrf_checks(self):
        client = Client(enforce_csrf_checks=True)
        html = client.get("/").content.decode()
        token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', html).group(1)

        no_token = client.post("/access/check", {"access_password": "secret"})
        self.assertEqual(no_token.status_code, 403)

        ok = client.post(
            "/access/check",
            {"access_password": "secret", "csrfmiddlewaretoken": token},
        )
        self.assertEqual(ok.status_code, 200)

        wrong = client.post(
            "/access/check",
            {"access_password": "wrong", "csrfmiddlewaretoken": token},
        )
        self.assertEqual(wrong.status_code, 403)
