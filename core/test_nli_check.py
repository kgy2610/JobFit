# core/test_nli_check.py
from unittest import mock

from django.test import SimpleTestCase, override_settings


@override_settings(ACCESS_PASSWORD="secret")
@mock.patch("core.nli.entail_prob", return_value=0.9)
@mock.patch("core.nli.load")
class NliCheckTests(SimpleTestCase):
    def setUp(self):
        patcher = mock.patch("core.nli.is_loaded", return_value=False)
        patcher.start()
        self.addCleanup(patcher.stop)

    def post(self, password="secret"):
        return self.client.post("/nli/check", {"access_password": password})

    def test_wrong_password_does_not_load_model(self, load, entail_prob):
        self.assertEqual(self.post("wrong").status_code, 403)
        self.assertEqual(self.post("").status_code, 403)
        load.assert_not_called()

    def test_returns_measurements(self, load, entail_prob):
        data = self.post().json()
        self.assertEqual(data["score"], 0.9)
        for key in ("cold", "load_seconds", "infer_ms", "peak_memory_mb"):
            self.assertIn(key, data)

    def test_load_failure_is_skipped_with_notice(self, load, entail_prob):
        load.side_effect = OSError("disk full")
        res = self.post()
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.json()["skipped"])
        self.assertIn("message", res.json())
        entail_prob.assert_not_called()
